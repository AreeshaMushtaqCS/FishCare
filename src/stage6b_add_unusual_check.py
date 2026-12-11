"""
FishCare - Stage 6b: "Does this picture look like the pictures FishCare knows?"
================================================================================

Problem found when testing the app: a picture of a chair was called "Healthy" with 85 %
confidence. The model must choose one of its 11 classes, so it always answers. The
percentage only compares the 11 classes with each other; it says nothing about whether
the picture is a fish.

What this program builds
------------------------
A simple "unusual picture" detector, no new data needed:
  1. Every training picture is turned into the model's own 187 numbers (after scaling and PCA).
  2. We measure how far a picture is from the CENTRE of all training pictures, taking the
     typical spread into account (Mahalanobis distance, with a regularised covariance estimate).
  3. To know what a NORMAL distance looks like for a picture the detector has never seen, every
     distance used as reference is measured on pictures that were left out when the detector was
     fitted (cross-fitting by photo group). Measuring on the pictures the detector was fitted on
     would make normal pictures look too close, and the app would flag almost everything.
  4. A picture farther away than 99 % of these reference pictures is called UNUSUAL.

Honest limits:
  * 'Unusual' does not mean 'not a fish'. It means 'unlike what FishCare was trained on'. A fish
    photographed with another camera or background can also be flagged. That is useful: the
    model is unreliable there.
  * A non-fish picture that happens to look like a typical training picture will NOT be flagged.
  * About 1 % of normal pictures will be flagged by mistake (we measure this below).

Output: models/fishcare_ood.joblib          (used automatically by fishcare_predict.py)
        models/fishcare_final_info.json     (gets an 'unusual_check' entry)
        reports/stage6b_unusual_check_<time>.txt

Run: stage6b_add_unusual_check.py        (about 1 minute)
"""

import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    import joblib
    from PIL import Image
    from sklearn.covariance import LedoitWolf
except ImportError:
    print("This stage needs scikit-learn and pillow.")
    sys.exit(1)

from fishcare_predict import features_from_rgb
from stage4_train_models import photo_weights

PERCENTILE = 99.0


def distances(lw, Z):
    return np.sqrt(lw.mahalanobis(Z))


def crossfit(Z, folds):
    """Distance of every picture to a detector that was fitted WITHOUT its fold."""
    dist = np.zeros(len(Z))
    for f in sorted(set(folds)):
        held = folds == f
        dist[held] = distances(LedoitWolf().fit(Z[~held]), Z[held])
    return dist


def one_per_group(groups):
    """Index of the first picture of every group (so big groups do not dominate)."""
    seen, keep = set(), []
    for i, gg in enumerate(groups):
        if gg not in seen:
            seen.add(gg)
            keep.append(i)
    return np.array(keep)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    root = Path(__file__).resolve().parent.parent
    models_dir = root / "models"
    fdir = root / "data" / "features"
    final_path = models_dir / "fishcare_final.joblib"
    for p in (final_path, models_dir / "fishcare_final_info.json", fdir / "features_v1.npz",
              root / "data" / "splits" / "split_v1.csv"):
        if not p.exists():
            print(f"ERROR: {p} not found. Run Stage 6a first.")
            sys.exit(1)
    if (models_dir / "fishcare_ood.joblib").exists():
        print("STOPPED: models/fishcare_ood.joblib already exists. Rename or delete it to run again.")
        sys.exit(1)

    out = []
    def log(t=""):
        print(t)
        out.append(t)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 6b - UNUSUAL-PICTURE CHECK")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    d = np.load(fdir / "features_v1.npz")
    X = np.hstack([d["X_color"], d["X_texture"], d["X_hog"]]).astype(np.float32)
    g, ids = d["group_id"], d["image_id"]
    with open(root / "data" / "splits" / "split_v1.csv", newline="", encoding="utf-8-sig") as fh:
        table = {r["image_id"]: r for r in csv.DictReader(fh)}
    is_test = np.array([table[i]["split"] == "test" for i in ids])
    fold = np.array([int(table[i]["cv_fold"]) for i in ids])
    fold = np.where(is_test, 5, fold)             # the test groups act as a sixth fold
    size_of = Counter(g)

    final = joblib.load(final_path)
    prep = final.named_steps["prep"]
    Z = prep.transform(X)
    log(f"Numbers per picture after the model's own preprocessing: {Z.shape[1]}")

    # ---- 1. how often are NORMAL new pictures flagged? ----------------------------
    log("")
    log("-" * 78)
    log("1. FALSE ALARMS: how many normal pictures get flagged?")
    log("-" * 78)
    tr = ~is_test
    ref_idx = one_per_group(g[tr])
    inner = crossfit(Z[tr], fold[tr])                       # reference distances from TRAIN only
    thr_tr = float(np.percentile(inner[ref_idx], PERCENTILE))
    lw_tr = LedoitWolf().fit(Z[tr])
    d_te = distances(lw_tr, Z[is_test])
    w = photo_weights(g[is_test], size_of)
    flagged = d_te > thr_tr
    log(f"Reference distances and threshold come from the TRAIN part only (cross-fitted, one picture per photo).")
    log(f"Test pictures flagged as unusual: {flagged.sum()} of {len(d_te)} images "
        f"({flagged.mean() * 100:.1f}%), photo-weighted {w[flagged].sum() / w.sum() * 100:.1f}%")
    log("These are normal, never-seen pictures from the same datasets, so this is the false-alarm rate")
    log(f"(the design target is {100 - PERCENTILE:.0f} %). Pictures from NEW sources will be flagged more often.")

    # ---- 2. fit on all pictures and save -------------------------------------------
    all_cross = crossfit(Z, fold)
    ref_all = np.sort(all_cross[one_per_group(g)])
    threshold = float(np.percentile(ref_all, PERCENTILE))
    lw = LedoitWolf().fit(Z)
    dist_all = ref_all                                      # reference distribution used by the app
    joblib.dump({"lw": lw, "train_distances": ref_all, "threshold": threshold,
                 "percentile": PERCENTILE}, models_dir / "fishcare_ood.joblib")

    # ---- 3. artificial pictures that are clearly not fish --------------------------
    log("")
    log("-" * 78)
    log("2. ARTIFICIAL NON-FISH PICTURES (should be flagged)")
    log("-" * 78)
    rng = np.random.default_rng(0)
    probes = {
        "pure white": np.full((128, 128, 3), 255, np.uint8),
        "pure black": np.zeros((128, 128, 3), np.uint8),
        "pure blue": np.tile(np.array([20, 40, 220], np.uint8), (128, 128, 1)),
        "random noise": rng.integers(0, 256, (128, 128, 3)).astype(np.uint8),
        "black-white checkerboard": (np.indices((128, 128)).sum(axis=0) // 8 % 2 * 255).astype(np.uint8)[..., None].repeat(3, 2),
        "horizontal gradient": np.tile(np.linspace(0, 255, 128).astype(np.uint8)[None, :, None], (128, 1, 3)),
    }
    log(f"{'picture':<28}{'distance':>10}{'farther than':>16}{'flagged':>10}")
    for name, rgb in probes.items():
        z = prep.transform(features_from_rgb(rgb).reshape(1, -1))
        dist = float(distances(lw, z)[0])
        pct = np.searchsorted(dist_all, dist) / len(dist_all) * 100
        log(f"{name:<28}{dist:>10.1f}{pct:>15.1f}%{'YES' if dist > threshold else 'no':>10}")
    log(f"(threshold distance = {threshold:.1f})")

    info_path = models_dir / "fishcare_final_info.json"
    info = json.loads(info_path.read_text(encoding="utf-8"))
    info["unusual_check"] = {
        "method": "Mahalanobis distance (Ledoit-Wolf covariance) on the model's preprocessed features",
        "threshold_percentile": PERCENTILE,
        "false_alarm_rate_on_new_same_source_pictures": round(float(flagged.mean()), 3),
        "note": "'Unusual' means unlike the training pictures, not necessarily 'not a fish'.",
    }
    info_path.write_text(json.dumps(info, indent=2), encoding="utf-8")

    log("")
    log("Saved: models/fishcare_ood.joblib")
    log("Now test your own pictures, including the chair and the table:")
    log("    python src/fishcare_predict.py fish8.jpg")
    rep = root / "reports"
    rep.mkdir(parents=True, exist_ok=True)
    (rep / f"stage6b_unusual_check_{started:%Y%m%d_%H%M%S}.txt").write_text("\n".join(out), encoding="utf-8")
    print("\nReport saved in the reports folder.")


if __name__ == "__main__":
    main()