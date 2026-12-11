"""
FishCare - Stage 3: Image preprocessing and feature extraction
==============================================================

Traditional machine learning cannot look at a picture directly. It needs every
image turned into a row of NUMBERS (a "feature vector"). This program does that.

Input : data/clean_manifest_final.csv     (made by Stage 2e)
Output: data/features/features_v1.npz     the numbers (3 feature groups)
        data/features/features_meta.csv   which row belongs to which image/class/group
        data/features/feature_names.json  what every number means
        reports/stage3_features_<time>.txt

Preprocessing (same for every image)
------------------------------------
* open the picture, convert to RGB
* shrink it to 128 x 128 pixels. Using one small size for ALL images also
  reduces the difference between the datasets (tiny archive photos vs big
  MatsyaDx photos), so the model is less able to "recognise the dataset".

Three groups of features (kept separate so Stage 4/5 can compare them)
----------------------------------------------------------------------
COLOR   (47 numbers)  colour histograms (hue, saturation, brightness), average
                      and spread of the colours, and three "spot cues": the share
                      of very bright/whitish, very dark, and strongly red pixels.
TEXTURE (40 numbers)  LBP histograms (tiny local patterns, 2 scales) and GLCM
                      statistics (contrast, homogeneity, ...). These describe
                      how rough/smooth/spotty the surface is.
HOG     (1764 numbers) Histogram of Oriented Gradients: describes edges and shapes.

Extra numbers per image, kept ONLY for diagnosis (not used as features):
mean brightness and sharpness. They help us check for dataset bias later.

Needs:  python -m pip install scikit-image
Run:    stage3_extract_features.py            (uses several CPU cores)
        stage3_extract_features.py --workers 1    (if you get multiprocessing problems)
"""

import argparse
import csv
import json
import os
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    from PIL import Image
    from scipy.ndimage import laplace
    from skimage.color import rgb2gray, rgb2hsv
    from skimage.feature import graycomatrix, graycoprops, hog, local_binary_pattern
except ImportError:
    print("This stage needs scikit-image. Install it with:")
    print("    python -m pip install scikit-image")
    sys.exit(1)

IMG_SIZE = 128
GLCM_PROPS = ["contrast", "dissimilarity", "homogeneity", "energy", "correlation", "ASM"]

COLOR_NAMES = (
    [f"hue_hist_{i}" for i in range(16)] + [f"sat_hist_{i}" for i in range(8)] +
    [f"val_hist_{i}" for i in range(8)] +
    [f"rgb_{stat}_{ch}" for stat in ("mean", "std") for ch in "RGB"] +
    [f"hsv_{stat}_{ch}" for stat in ("mean", "std") for ch in "HSV"] +
    ["share_white_pixels", "share_dark_pixels", "share_red_pixels"]
)
TEXTURE_NAMES = (
    [f"lbp_r1_{i}" for i in range(10)] + [f"lbp_r2_{i}" for i in range(18)] +
    [f"glcm_{p}_d{d}" for p in GLCM_PROPS for d in (1, 2)]
)


# --------------------------------------------------------------------------
def extract_one(path):
    """Returns (color, texture, hog, mean_gray, sharpness) or None if the image fails."""
    try:
        with Image.open(path) as im:
            im.draft("RGB", (IMG_SIZE * 2, IMG_SIZE * 2))      # fast decoding of big JPEGs
            rgb_img = im.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
        rgb = np.asarray(rgb_img)

        # ---- colour ---------------------------------------------------------
        hsv = rgb2hsv(rgb)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        n = h.size
        color = np.concatenate([
            np.histogram(h, bins=16, range=(0, 1))[0] / n,
            np.histogram(s, bins=8, range=(0, 1))[0] / n,
            np.histogram(v, bins=8, range=(0, 1))[0] / n,
            (rgb / 255.0).mean(axis=(0, 1)), (rgb / 255.0).std(axis=(0, 1)),
            hsv.mean(axis=(0, 1)), hsv.std(axis=(0, 1)),
            [((v > 0.85) & (s < 0.2)).mean(),
             (v < 0.2).mean(),
             (((h < 0.04) | (h > 0.96)) & (s > 0.5) & (v > 0.3)).mean()],
        ]).astype(np.float32)

        # ---- texture --------------------------------------------------------
        gray = rgb2gray(rgb)
        g8 = (gray * 255).astype(np.uint8)
        lbp1 = local_binary_pattern(g8, 8, 1, "uniform")
        lbp2 = local_binary_pattern(g8, 16, 2, "uniform")
        glcm = graycomatrix((g8 // 8).astype(np.uint8), distances=[1, 2],
                            angles=[0, np.pi / 4, np.pi / 2, 3 * np.pi / 4],
                            levels=32, symmetric=True, normed=True)
        glcm_vals = []
        for p in GLCM_PROPS:
            glcm_vals.extend(graycoprops(glcm, p).mean(axis=1))      # one value per distance
        texture = np.concatenate([
            np.histogram(lbp1, bins=10, range=(0, 10))[0] / lbp1.size,
            np.histogram(lbp2, bins=18, range=(0, 18))[0] / lbp2.size,
            glcm_vals,
        ]).astype(np.float32)

        # ---- shape / edges ---------------------------------------------------
        hog_vec = hog(gray, orientations=9, pixels_per_cell=(16, 16),
                      cells_per_block=(2, 2), block_norm="L2-Hys").astype(np.float32)

        return color, texture, hog_vec, float(gray.mean()), float(laplace(gray).var())
    except Exception:  # noqa: BLE001 - a broken image must not stop the whole run
        return None


# --------------------------------------------------------------------------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    parser = argparse.ArgumentParser(description="FishCare Stage 3 - feature extraction")
    parser.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 2) - 1)))
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    manifest_path = project_root / "data" / "clean_manifest_final.csv"
    out_dir = project_root / "data" / "features"
    reports_dir = project_root / "reports"
    if not manifest_path.exists():
        print(f"ERROR: {manifest_path} not found. Run Stage 2e first.")
        sys.exit(1)
    if (out_dir / "features_v1.npz").exists():
        print(f"STOPPED: {out_dir / 'features_v1.npz'} already exists.")
        print("Rename or delete it yourself if you want to extract the features again.")
        sys.exit(1)

    with open(manifest_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    rows.sort(key=lambda r: r["image_id"])
    paths = [str(project_root / r["clean_path"]) for r in rows]

    out = []
    def log(text=""):
        print(text)
        out.append(text)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 3 - FEATURE EXTRACTION")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}")
    log(f"Images     : {len(rows)}   Workers: {args.workers}   Picture size: {IMG_SIZE}x{IMG_SIZE}")

    # ---- extract ---------------------------------------------------------------
    t0 = time.time()
    results = []
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for i, res in enumerate(pool.map(extract_one, paths, chunksize=16), start=1):
                results.append(res)
                if i % 500 == 0:
                    print(f"  {i}/{len(paths)}")
    else:
        for i, p in enumerate(paths, start=1):
            results.append(extract_one(p))
            if i % 500 == 0:
                print(f"  {i}/{len(paths)}")
    seconds = time.time() - t0

    good = [(r, res) for r, res in zip(rows, results) if res is not None]
    failed = [r for r, res in zip(rows, results) if res is None]
    kept_rows = [r for r, _ in good]
    X_color = np.stack([res[0] for _, res in good])
    X_texture = np.stack([res[1] for _, res in good])
    X_hog = np.stack([res[2] for _, res in good])
    mean_gray = np.array([res[3] for _, res in good])
    sharp = np.array([res[4] for _, res in good])

    assert X_color.shape[1] == len(COLOR_NAMES) and X_texture.shape[1] == len(TEXTURE_NAMES)
    bad_numbers = int((~np.isfinite(X_color)).sum() + (~np.isfinite(X_texture)).sum() + (~np.isfinite(X_hog)).sum())

    # ---- save --------------------------------------------------------------------
    out_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_dir / "features_v1.npz",
        X_color=X_color, X_texture=X_texture, X_hog=X_hog,
        image_id=np.array([r["image_id"] for r in kept_rows]),
        fishcare_class=np.array([r["fishcare_class"] for r in kept_rows]),
        group_id=np.array([r["group_id"] for r in kept_rows]),
        source=np.array([r["source"] for r in kept_rows]),
    )
    with open(out_dir / "features_meta.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "image_id", "fishcare_class", "group_id", "source", "clean_path",
                    "mean_brightness", "sharpness"])
        for k, r in enumerate(kept_rows):
            w.writerow([k, r["image_id"], r["fishcare_class"], r["group_id"], r["source"],
                        r["clean_path"], f"{mean_gray[k]:.4f}", f"{sharp[k]:.6f}"])
    (out_dir / "feature_names.json").write_text(json.dumps({
        "color": COLOR_NAMES, "texture": TEXTURE_NAMES,
        "hog": f"{X_hog.shape[1]} values: HOG 9 orientations, 16x16 pixel cells, 2x2 blocks, {IMG_SIZE}x{IMG_SIZE} picture",
        "image_size": IMG_SIZE,
    }, indent=2), encoding="utf-8")

    # ---- report ------------------------------------------------------------------
    log("")
    log("-" * 78)
    log("1. RESULT")
    log("-" * 78)
    log(f"Images processed successfully : {len(kept_rows)}")
    log(f"Images that failed            : {len(failed)}")
    for r in failed[:10]:
        log(f"    {r['clean_path']}")
    log(f"Time taken                    : {seconds / 60:.1f} minutes")
    log(f"Feature shapes                : color {X_color.shape}, texture {X_texture.shape}, hog {X_hog.shape}")
    log(f"Missing/infinite numbers      : {bad_numbers}")

    log("")
    log("-" * 78)
    log("2. IMAGES PER CLASS (rows in the feature file)")
    log("-" * 78)
    counts = Counter(r["fishcare_class"] for r in kept_rows)
    gcounts = defaultdict(set)
    for r in kept_rows:
        gcounts[r["fishcare_class"]].add(r["group_id"])
    for c in sorted(counts, key=str.lower):
        log(f"  {counts[c]:>5} images  {len(gcounts[c]):>4} groups   {c}")

    log("")
    log("-" * 78)
    log("3. DIAGNOSIS: DO THE DATASETS LOOK DIFFERENT? (not features, just a check)")
    log("-" * 78)
    log("If one dataset is much brighter or sharper than the others, a model could learn")
    log("'which dataset' instead of 'which disease'. We will test for this in Stage 5.")
    log("")
    log(f"{'dataset':<28}{'images':>7}{'brightness':>12}{'sharpness':>12}")
    for src in sorted({r["source"] for r in kept_rows}):
        idx = [k for k, r in enumerate(kept_rows) if r["source"] == src]
        log(f"{src:<28}{len(idx):>7}{mean_gray[idx].mean():>12.3f}{sharp[idx].mean():>12.5f}")

    log("")
    log("-" * 78)
    log("4. FILES WRITTEN")
    log("-" * 78)
    log(f"  {out_dir / 'features_v1.npz'}")
    log(f"  {out_dir / 'features_meta.csv'}")
    log(f"  {out_dir / 'feature_names.json'}")

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"stage3_features_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out), encoding="utf-8")
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()