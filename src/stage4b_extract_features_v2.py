"""
FishCare - Stage 4b (part 1): Extract STYLE-NORMALISED features ("v2")
=====================================================================

Why
---
Stage 5 showed that the model works inside one dataset but not across datasets.
The datasets differ in brightness, contrast and sharpness (picture "style"). Here
we make every picture look more alike BEFORE measuring it:

  1. shrink to 128 x 128 (as in Stage 3)
  2. CONTRAST: stretch the brightness range so the darkest 1 % and brightest 1 %
     of pixels reach 0 and 1 (the same stretch for R, G and B, so colours keep their
     relationship)
  3. BRIGHTNESS: a gamma correction so every picture has the same average brightness (0.5)
  4. SHARPNESS: a light blur, so sharp and blurry pictures look equally smooth
  5. then exactly the same colour / texture / HOG measurements as Stage 3

Output (the Stage 3 files are NOT touched):
    data/features/features_v2.npz, features_meta_v2.csv
    reports/stage4b_features_v2_<time>.txt

Needs: scikit-image (already installed).
Run:   stage4b_extract_features_v2.py          (about 5-8 minutes)
       stage4b_extract_features_v2.py --workers 1     (if multiprocessing gives problems)
"""

import argparse
import csv
import os
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    from PIL import Image
    from scipy.ndimage import laplace
    from skimage.color import rgb2gray, rgb2hsv
    from skimage.feature import graycomatrix, graycoprops, hog, local_binary_pattern
    from skimage.filters import gaussian
except ImportError:
    print("This stage needs scikit-image: python -m pip install scikit-image")
    sys.exit(1)

from stage3_extract_features import COLOR_NAMES, GLCM_PROPS, IMG_SIZE, TEXTURE_NAMES

BLUR_SIGMA = 1.0


def normalise(rgb_uint8):
    """Same contrast, same average brightness, same smoothness for every picture."""
    x = rgb_uint8.astype(np.float32) / 255.0
    lum = 0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2]
    lo, hi = np.percentile(lum, (1, 99))
    if hi - lo < 0.05:                      # almost flat picture: do not blow it up
        hi = lo + 0.05
    x = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    lum = 0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2]
    mean = float(np.clip(lum.mean(), 0.05, 0.95))
    gamma = float(np.clip(np.log(0.5) / np.log(mean), 0.4, 2.5))
    x = np.power(x, gamma)
    x = gaussian(x, sigma=BLUR_SIGMA, channel_axis=-1)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


def features_from_rgb(rgb):
    """Identical to the measurements in Stage 3."""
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

    gray = rgb2gray(rgb)
    g8 = (gray * 255).astype(np.uint8)
    lbp1 = local_binary_pattern(g8, 8, 1, "uniform")
    lbp2 = local_binary_pattern(g8, 16, 2, "uniform")
    glcm = graycomatrix((g8 // 8).astype(np.uint8), distances=[1, 2],
                        angles=[0, np.pi / 4, np.pi / 2, 3 * np.pi / 4],
                        levels=32, symmetric=True, normed=True)
    vals = []
    for p in GLCM_PROPS:
        vals.extend(graycoprops(glcm, p).mean(axis=1))
    texture = np.concatenate([
        np.histogram(lbp1, bins=10, range=(0, 10))[0] / lbp1.size,
        np.histogram(lbp2, bins=18, range=(0, 18))[0] / lbp2.size,
        vals,
    ]).astype(np.float32)

    hog_vec = hog(gray, orientations=9, pixels_per_cell=(16, 16),
                  cells_per_block=(2, 2), block_norm="L2-Hys").astype(np.float32)
    return color, texture, hog_vec, float(gray.mean()), float(laplace(gray).var())


def extract_one(path):
    try:
        with Image.open(path) as im:
            im.draft("RGB", (IMG_SIZE * 2, IMG_SIZE * 2))
            rgb = np.asarray(im.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS))
        return features_from_rgb(normalise(rgb))
    except Exception:  # noqa: BLE001
        return None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    parser = argparse.ArgumentParser(description="FishCare Stage 4b - style-normalised features")
    parser.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 2) - 1)))
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    manifest_path = root / "data" / "clean_manifest_final.csv"
    out_dir = root / "data" / "features"
    if not manifest_path.exists():
        print(f"ERROR: {manifest_path} not found.")
        sys.exit(1)
    if (out_dir / "features_v2.npz").exists():
        print("STOPPED: features_v2.npz already exists. Rename or delete it to extract again.")
        sys.exit(1)

    with open(manifest_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    rows.sort(key=lambda r: r["image_id"])        # same order as Stage 3
    paths = [str(root / r["clean_path"]) for r in rows]

    out = []
    def log(t=""):
        print(t)
        out.append(t)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 4b - STYLE-NORMALISED FEATURES (v2)")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}   Images: {len(rows)}   Workers: {args.workers}")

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

    good = [(r, x) for r, x in zip(rows, results) if x is not None]
    failed = [r for r, x in zip(rows, results) if x is None]
    kept = [r for r, _ in good]
    X_color = np.stack([x[0] for _, x in good])
    X_texture = np.stack([x[1] for _, x in good])
    X_hog = np.stack([x[2] for _, x in good])
    mean_gray = np.array([x[3] for _, x in good])
    sharp = np.array([x[4] for _, x in good])
    assert X_color.shape[1] == len(COLOR_NAMES) and X_texture.shape[1] == len(TEXTURE_NAMES)

    out_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_dir / "features_v2.npz", X_color=X_color, X_texture=X_texture, X_hog=X_hog,
        image_id=np.array([r["image_id"] for r in kept]),
        fishcare_class=np.array([r["fishcare_class"] for r in kept]),
        group_id=np.array([r["group_id"] for r in kept]),
        source=np.array([r["source"] for r in kept]))
    with open(out_dir / "features_meta_v2.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "image_id", "fishcare_class", "group_id", "source", "clean_path",
                    "mean_brightness_after", "sharpness_after"])
        for k, r in enumerate(kept):
            w.writerow([k, r["image_id"], r["fishcare_class"], r["group_id"], r["source"],
                        r["clean_path"], f"{mean_gray[k]:.4f}", f"{sharp[k]:.6f}"])

    log("")
    log(f"Processed successfully : {len(kept)}   Failed: {len(failed)}   "
        f"Time: {(time.time() - t0) / 60:.1f} minutes")
    log(f"Missing/infinite numbers: {int((~np.isfinite(X_color)).sum() + (~np.isfinite(X_texture)).sum() + (~np.isfinite(X_hog)).sum())}")
    for r in failed[:10]:
        log(f"   failed: {r['clean_path']}")
    log("")
    log("Did the pictures become more alike? (measured AFTER normalisation)")
    log(f"{'dataset':<28}{'images':>7}{'brightness':>12}{'sharpness':>12}")
    for s in sorted({r["source"] for r in kept}):
        idx = [k for k, r in enumerate(kept) if r["source"] == s]
        log(f"{s:<28}{len(idx):>7}{mean_gray[idx].mean():>12.3f}{sharp[idx].mean():>12.5f}")
    log("(Stage 3, before normalisation, brightness was 0.55 / 0.60 / 0.42 and sharpness")
    log(" 0.011 / 0.020 / 0.019 for archive5 / MatsyaDx / YOLO.)")

    rep = root / "reports"
    rep.mkdir(parents=True, exist_ok=True)
    path = rep / f"stage4b_features_v2_{started:%Y%m%d_%H%M%S}.txt"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"\nReport saved to: {path}")


if __name__ == "__main__":
    main()