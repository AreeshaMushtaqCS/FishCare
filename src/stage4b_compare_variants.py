"""
FishCare - Stage 4b (part 2): Which feature variant is least dependent on picture style?
========================================================================================

Input : data/features/features_v1.npz  (Stage 3)   data/features/features_v2.npz  (part 1)
        data/splits/split_v1.csv                    (Stage 4)
Output: reports/stage4b_robustness_<time>.txt

THE TEST SET IS NOT USED HERE. Everything is measured on the TRAINING part only.

Two scores for every variant (same fast model for all of them):

 1. CV macro-F1  - the normal cross-validation score (grouped, photo-weighted) on all
                   11 classes. It tells us whether a variant still recognises diseases
                   at all.
 2. DATASET-TO-DATASET score - for the classes two datasets share (Gill, Red, Healthy in
                   archive5 and MatsyaDx): train on one dataset, test on the other, both
                   directions, using training-part images only. It tells us whether the
                   variant works on pictures from a different source.

Variants:
  v1 = Stage 3 features        v2 = style-normalised features (part 1)
  'all'                  all colour + texture + HOG numbers
  'no brightness-type colour'  drops colour numbers that mostly measure brightness
                         (value histogram, RGB means/spreads, brightness mean/spread,
                         share of white and of dark pixels)
  'texture + HOG only'   no colour at all

DECISION RULE (fixed BEFORE seeing the numbers, so we cannot fool ourselves):
  A variant replaces 'v1 all' only if
     its dataset-to-dataset score is at least 0.05 higher, AND
     its CV macro-F1 is not more than 0.05 lower.
  Among such variants the highest dataset-to-dataset score wins.
  If none qualifies, we keep v1 and state the limitation honestly.

Run: stage4b_compare_variants.py     (about 25-35 minutes)
"""

import argparse
import csv
import json
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import f1_score
    from sklearn.pipeline import Pipeline
except ImportError:
    print("This stage needs scikit-learn (python -m pip install scikit-learn).")
    sys.exit(1)

from stage4_train_models import cross_validate, photo_weights, preprocessor, training_weights

MIN_PER_SOURCE = 50
MIN_GAIN = 0.05
MAX_CV_LOSS = 0.05
STYLE_PREFIXES = ("val_hist_", "rgb_", "hsv_mean_V", "hsv_std_V", "share_white_pixels", "share_dark_pixels")

VARIANTS = [
    ("v1  all features", "v1", "all"),
    ("v1  without brightness-type colour", "v1", "no_brightness"),
    ("v1  texture + HOG only (no colour)", "v1", "no_colour"),
    ("v2  all features", "v2", "all"),
    ("v2  without brightness-type colour", "v2", "no_brightness"),
    ("v2  texture + HOG only (no colour)", "v2", "no_colour"),
]


def fast_gb():
    return HistGradientBoostingClassifier(max_iter=120, learning_rate=0.12, max_leaf_nodes=31,
                                          early_stopping=False, random_state=0)


def select_columns(mode, color_names, n_color, n_texture, n_total):
    color_cols = list(range(n_color))
    if mode == "no_brightness":
        color_cols = [i for i, n in enumerate(color_names) if not n.startswith(STYLE_PREFIXES)]
    elif mode == "no_colour":
        color_cols = []
    texture_cols = list(range(n_color, n_color + n_texture))
    hog_cols = list(range(n_color + n_texture, n_total))
    return color_cols + texture_cols + hog_cols, len(color_cols) + len(texture_cols)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    parser = argparse.ArgumentParser(description="FishCare Stage 4b - compare feature variants")
    parser.add_argument("--min-per-source", type=int, default=MIN_PER_SOURCE,
                        help="a class needs this many training images in a dataset to be used in the dataset-to-dataset test")
    min_per_source = parser.parse_args().min_per_source

    root = Path(__file__).resolve().parent.parent
    fdir = root / "data" / "features"
    for p in (fdir / "features_v1.npz", fdir / "features_v2.npz", fdir / "feature_names.json",
              root / "data" / "splits" / "split_v1.csv"):
        if not p.exists():
            print(f"ERROR: {p} not found. Run the earlier stages / Stage 4b part 1 first.")
            sys.exit(1)

    out = []
    def log(t=""):
        print(t)
        out.append(t)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 4b - ROBUSTNESS COMPARISON (training part only)")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    names = json.loads((fdir / "feature_names.json").read_text(encoding="utf-8"))["color"]
    data = {"v1": np.load(fdir / "features_v1.npz"), "v2": np.load(fdir / "features_v2.npz")}
    assert list(data["v1"]["image_id"]) == list(data["v2"]["image_id"]), "v1 and v2 rows differ"
    ids = data["v1"]["image_id"]
    y, g, src = data["v1"]["fishcare_class"], data["v1"]["group_id"], data["v1"]["source"]
    with open(root / "data" / "splits" / "split_v1.csv", newline="", encoding="utf-8-sig") as fh:
        table = {r["image_id"]: r for r in csv.DictReader(fh)}
    is_test = np.array([table[i]["split"] == "test" for i in ids])
    fold = np.array([int(table[i]["cv_fold"]) for i in ids])
    tr = ~is_test
    size_of = Counter(g)
    yt, gt, st, ft = y[tr], g[tr], src[tr], fold[tr]

    # which two datasets share classes (training part)?
    by = Counter(zip(st, yt))
    sources = sorted(set(st))
    shared, pair = [], None
    for i, a in enumerate(sources):
        for b in sources[i + 1:]:
            common = [c for c in sorted(set(yt)) if by[(a, c)] >= min_per_source and by[(b, c)] >= min_per_source]
            if len(common) > len(shared):
                shared, pair = common, (a, b)
    if len(shared) < 2:
        print("No two datasets share enough classes for the dataset-to-dataset test.")
        sys.exit(1)
    log(f"Training images: {tr.sum()}   Dataset-to-dataset test: {pair[0]} <-> {pair[1]}")
    log(f"Shared classes ({len(shared)}): {', '.join(shared)}   chance level = {1 / len(shared):.2f}")
    log("")

    in_shared = np.isin(yt, shared)
    results = []
    for label, ver, mode in VARIANTS:
        t0 = time.time()
        print(f"Variant: {label} ...")
        d = data[ver]
        X = np.hstack([d["X_color"], d["X_texture"], d["X_hog"]]).astype(np.float32)[tr]
        cols, n_basic = select_columns(mode, names, d["X_color"].shape[1], d["X_texture"].shape[1], X.shape[1])
        Xv = X[:, cols]

        def build(nb=n_basic, nt=Xv.shape[1]):
            return Pipeline([("prep", preprocessor(nb, nt)), ("clf", fast_gb())])

        _oof, fs = cross_validate(build, True, Xv, yt, gt, ft, size_of)
        cv_f1 = float(fs[:, 0].mean())

        cross = []
        for a, b in [pair, pair[::-1]]:
            mtr = in_shared & (st == a)
            mte = in_shared & (st == b) & ~np.isin(gt, list(set(gt[mtr])))
            model = build()
            model.fit(Xv[mtr], yt[mtr], clf__sample_weight=training_weights(yt[mtr], gt[mtr], size_of))
            pr = model.predict(Xv[mte])
            cross.append(f1_score(yt[mte], pr, labels=sorted(set(yt[mte])), average="macro",
                                  sample_weight=photo_weights(gt[mte], size_of), zero_division=0))
        results.append({"label": label, "cv": cv_f1, "a2b": cross[0], "b2a": cross[1],
                        "cross": float(np.mean(cross)), "minutes": (time.time() - t0) / 60})

    log("-" * 78)
    log("RESULTS (macro-F1, photo-weighted, training part only)")
    log("-" * 78)
    log(f"{'variant':<40}{'CV':>7}{'A->B':>8}{'B->A':>8}{'A<->B':>8}{'min':>6}")
    for r in results:
        log(f"{r['label']:<40}{r['cv']:>7.3f}{r['a2b']:>8.3f}{r['b2a']:>8.3f}{r['cross']:>8.3f}{r['minutes']:>6.1f}")
    log(f"(A = {pair[0]}, B = {pair[1]}; 'A->B' means trained on A, tested on B.)")

    base = results[0]
    log("")
    log("-" * 78)
    log("DECISION (rule fixed in advance: dataset-to-dataset gain >= "
        f"{MIN_GAIN}, CV loss <= {MAX_CV_LOSS})")
    log("-" * 78)
    eligible = [r for r in results[1:]
                if r["cross"] - base["cross"] >= MIN_GAIN and base["cv"] - r["cv"] <= MAX_CV_LOSS]
    for r in results[1:]:
        log(f"  {r['label']:<40} gain {r['cross'] - base['cross']:+.3f}   CV change {r['cv'] - base['cv']:+.3f}"
            f"   {'qualifies' if r in eligible else 'does not qualify'}")
    log("")
    if eligible:
        win = max(eligible, key=lambda r: r["cross"])
        log(f"WINNER: {win['label']}")
        log("Next step: retrain the final models with this variant and run the test set once more.")
    else:
        win = None
        log("NO VARIANT QUALIFIES. We keep the Stage 3 features and state in the report that the")
        log("model does not transfer between datasets. That limitation is a result, not a failure.")

    rep = root / "reports"
    rep.mkdir(parents=True, exist_ok=True)
    (rep / f"stage4b_robustness_{started:%Y%m%d_%H%M%S}.txt").write_text("\n".join(out), encoding="utf-8")
    (root / "models").mkdir(parents=True, exist_ok=True)
    (root / "models" / "robustness_choice.json").write_text(json.dumps({
        "created": started.isoformat(), "pair": list(pair), "shared_classes": shared,
        "results": results, "winner": win["label"] if win else None,
        "rule": {"min_gain": MIN_GAIN, "max_cv_loss": MAX_CV_LOSS}}, indent=2), encoding="utf-8")
    print("\nReport saved in the reports folder.")


if __name__ == "__main__":
    main()