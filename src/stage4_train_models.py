"""
FishCare - Stage 4: Split the data, train and compare traditional ML models
===========================================================================

Input : data/features/features_v1.npz       (Stage 3)
        data/features/features_meta.csv
Output: data/splits/split_v1.csv            which image is train / test, and its CV fold
        models/candidates/<name>.joblib     every model, trained on the whole TRAIN set
        models/model_info.json              class names, settings, CV scores, best model
        reports/stage4_training_<time>.txt

The most important ideas in this program
----------------------------------------
1. SPLIT BY GROUP. All images of one photo (one 'group_id') go to the SAME side, so a
   test image is never a copy of a training image. About 20 % of the groups of every
   class become the TEST set. We do not touch the test set in this stage.

2. COMPARE MODELS WITH CROSS-VALIDATION on the training part only. The training part
   is cut into 5 folds (again by group). Each model is trained on 4 folds and judged
   on the 5th, five times. The test set stays untouched until Stage 5.

3. EVERY PHOTO COUNTS ONCE. A photo with 30 copies must not outweigh a photo with
   1 copy, and a big class must not outweigh a small one. So training uses weights
   (1 / copies-in-group, then balanced between classes), and scores are computed
   'photo-weighted' (a group of 30 copies counts like a group of 1).

4. TWO CHEATING BASELINES to keep us honest:
   * random guessing, and
   * a model that only sees brightness and sharpness of the picture. If THAT scores
     well, the datasets differ in picture style and a model can cheat by recognising
     the dataset instead of the disease.

Preprocessing inside every model (learned only from the training folds):
colour+texture numbers are standardised; the 1,764 HOG numbers are standardised and
squeezed to 100 numbers with PCA (keeps the main variation, makes training fast).

Needs:  python -m pip install scikit-learn
Run:    stage4_train_models.py      (about 10-25 minutes)
"""

import csv
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    import joblib
    import sklearn
    from sklearn.compose import ColumnTransformer
    from sklearn.decomposition import PCA
    from sklearn.dummy import DummyClassifier
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
except ImportError:
    print("This stage needs scikit-learn. Install it with:")
    print("    python -m pip install scikit-learn")
    sys.exit(1)

SEED = 42
N_FOLDS = 5
HOG_PCA_COMPONENTS = 100


# --------------------------------------------------------------------------
# Weights and scores
# --------------------------------------------------------------------------
def photo_weights(groups, size_of):
    """1 / (images in the group): every PHOTO counts once."""
    return np.array([1.0 / size_of[g] for g in groups])


def training_weights(y, groups, size_of):
    """Photo weights, then balanced so every class has the same total weight."""
    w = photo_weights(groups, size_of)
    totals = defaultdict(float)
    for label, wi in zip(y, w):
        totals[label] += wi
    w = np.array([wi / totals[label] for label, wi in zip(y, w)])
    return w * len(w) / w.sum()


def score(y_true, y_pred, w):
    return (f1_score(y_true, y_pred, average="macro", sample_weight=w, zero_division=0),
            accuracy_score(y_true, y_pred, sample_weight=w))


# --------------------------------------------------------------------------
# Models
# --------------------------------------------------------------------------
def preprocessor(n_basic, n_total):
    return ColumnTransformer([
        ("basic", StandardScaler(), list(range(0, n_basic))),
        ("hog", Pipeline([("scale", StandardScaler()),
                          ("pca", PCA(n_components=HOG_PCA_COMPONENTS, random_state=0))]),
         list(range(n_basic, n_total))),
    ])


def model_builders(n_basic, n_total):
    """name -> (function that builds a fresh pipeline, accepts sample weights?)"""
    def pipe(clf):
        return lambda: Pipeline([("prep", preprocessor(n_basic, n_total)), ("clf", clf())])
    return {
        "Logistic Regression": (pipe(lambda: LogisticRegression(max_iter=3000, C=1.0)), True),
        "SVM (RBF kernel)": (pipe(lambda: SVC(C=10.0, gamma="scale")), True),
        "k-Nearest Neighbours": (pipe(lambda: KNeighborsClassifier(n_neighbors=7, weights="distance")), False),
        "Random Forest": (pipe(lambda: RandomForestClassifier(
            n_estimators=300, min_samples_leaf=2, n_jobs=-1, random_state=0)), True),
        "Gradient Boosting": (pipe(lambda: HistGradientBoostingClassifier(
            max_iter=200, learning_rate=0.08, max_leaf_nodes=31, early_stopping=False,
            random_state=0)), True),
    }


def cross_validate(build, use_weights, X, y, g, folds, size_of):
    oof = np.empty(len(y), dtype=object)
    fold_scores = []
    for f in sorted(set(folds)):
        tr, va = folds != f, folds == f
        model = build()
        if use_weights:
            model.fit(X[tr], y[tr], clf__sample_weight=training_weights(y[tr], g[tr], size_of))
        else:
            model.fit(X[tr], y[tr])
        pred = model.predict(X[va])
        oof[va] = pred
        fold_scores.append(score(y[va], pred, photo_weights(g[va], size_of)))
    return oof, np.array(fold_scores)


# --------------------------------------------------------------------------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    project_root = Path(__file__).resolve().parent.parent
    feat_dir = project_root / "data" / "features"
    split_path = project_root / "data" / "splits" / "split_v1.csv"
    models_dir = project_root / "models"
    reports_dir = project_root / "reports"
    for p in (feat_dir / "features_v1.npz", feat_dir / "features_meta.csv"):
        if not p.exists():
            print(f"ERROR: {p} not found. Run Stage 3 first.")
            sys.exit(1)
    if (models_dir / "candidates").exists() and any((models_dir / "candidates").iterdir()):
        print(f"STOPPED: {models_dir / 'candidates'} already contains models.")
        print("Rename or delete that folder yourself if you want to train again.")
        sys.exit(1)

    out = []
    def log(text=""):
        print(text)
        out.append(text)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 4 - SPLIT, TRAIN AND COMPARE MODELS")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    # ---- load -----------------------------------------------------------------
    d = np.load(feat_dir / "features_v1.npz")
    n_basic = d["X_color"].shape[1] + d["X_texture"].shape[1]
    X = np.hstack([d["X_color"], d["X_texture"], d["X_hog"]]).astype(np.float32)
    n_total = X.shape[1]
    y, g, src, ids = d["fishcare_class"], d["group_id"], d["source"], d["image_id"]
    with open(feat_dir / "features_meta.csv", newline="", encoding="utf-8-sig") as fh:
        meta = list(csv.DictReader(fh))
    assert [m["image_id"] for m in meta] == list(ids), "features_meta.csv does not match the .npz"
    diag = np.array([[float(m["mean_brightness"]), float(m["sharpness"])] for m in meta], dtype=np.float32)
    classes = sorted(set(y), key=str.lower)
    size_of = Counter(g)
    log(f"Images: {len(y)}   Classes: {len(classes)}   Groups: {len(size_of)}   "
        f"Features: {n_total} ({n_basic} colour+texture, {n_total - n_basic} HOG)")

    # ---- split (by group), or load the existing split --------------------------
    if split_path.exists():
        with open(split_path, newline="", encoding="utf-8-sig") as fh:
            table = {r["image_id"]: r for r in csv.DictReader(fh)}
        assert set(table) == set(ids), "split_v1.csv does not match the current features - rename it to make a new split"
        is_test = np.array([table[i]["split"] == "test" for i in ids])
        fold = np.array([int(table[i]["cv_fold"]) for i in ids])
        log(f"Split: loaded the existing {split_path.name} (the test set stays the same as before)")
    else:
        outer = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
        tr_idx, te_idx = next(iter(outer.split(X, y, g)))
        is_test = np.zeros(len(y), dtype=bool)
        is_test[te_idx] = True
        fold = np.full(len(y), -1)
        inner = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED + 1)
        for k, (_a, b) in enumerate(inner.split(X[tr_idx], y[tr_idx], g[tr_idx])):
            fold[tr_idx[b]] = k
        split_path.parent.mkdir(parents=True, exist_ok=True)
        with open(split_path, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["image_id", "group_id", "fishcare_class", "source", "split", "cv_fold"])
            for i in range(len(y)):
                w.writerow([ids[i], g[i], y[i], src[i], "test" if is_test[i] else "train", fold[i]])
        log(f"Split: created {split_path}")

    train_groups, test_groups = set(g[~is_test]), set(g[is_test])
    assert not (train_groups & test_groups), "a group is on both sides of the split!"
    log("")
    log("-" * 78)
    log("1. THE SPLIT (by group: no photo is on both sides)")
    log("-" * 78)
    log(f"{'class':<38}{'train img':>10}{'train grp':>10}{'test img':>10}{'test grp':>10}")
    warnings = []
    for c in classes:
        tr, te = (y == c) & ~is_test, (y == c) & is_test
        n_tg = len(set(g[te]))
        log(f"{c:<38}{tr.sum():>10}{len(set(g[tr])):>10}{te.sum():>10}{n_tg:>10}")
        if n_tg < 8:
            warnings.append(f"{c}: only {n_tg} test groups -> its test scores will be very uncertain")
    log(f"{'TOTAL':<38}{(~is_test).sum():>10}{len(train_groups):>10}{is_test.sum():>10}{len(test_groups):>10}")
    for wmsg in warnings:
        log(f"  WARNING: {wmsg}")
    log("")
    log("Datasets on each side (images):")
    for s in sorted(set(src)):
        log(f"  {s:<28} train {int(((src == s) & ~is_test).sum()):>6}   test {int(((src == s) & is_test).sum()):>6}")

    # ---- cross-validation on the training part ----------------------------------
    Xt, Dt, yt, gt, ft = X[~is_test], diag[~is_test], y[~is_test], g[~is_test], fold[~is_test]
    builders = model_builders(n_basic, n_total)
    results = {}
    oofs = {}
    log("")
    log("-" * 78)
    log("2. CROSS-VALIDATION RESULTS (training part only, 5 folds, photo-weighted)")
    log("-" * 78)
    log("macro-F1 = average F1 over the classes (every class counts the same). 1.00 is perfect.")
    log("")
    for name, (build, use_w) in builders.items():
        t0 = time.time()
        print(f"Training and checking: {name} ...")
        oof, fs = cross_validate(build, use_w, Xt, yt, gt, ft, size_of)
        results[name] = {"macro_f1": float(fs[:, 0].mean()), "macro_f1_std": float(fs[:, 0].std()),
                         "accuracy": float(fs[:, 1].mean()), "seconds": time.time() - t0}
        oofs[name] = oof

    baselines = {}
    print("Checking the two cheating baselines ...")
    for name, build, Xin in [
        ("Baseline: random guess", lambda: Pipeline([("clf", DummyClassifier(strategy="uniform", random_state=0))]), Dt),
        ("Baseline: brightness + sharpness only", lambda: Pipeline([("clf", RandomForestClassifier(
            n_estimators=200, min_samples_leaf=10, n_jobs=-1, random_state=0))]), Dt),
    ]:
        _oof, fs = cross_validate(build, True, Xin, yt, gt, ft, size_of)
        baselines[name] = {"macro_f1": float(fs[:, 0].mean()), "macro_f1_std": float(fs[:, 0].std()),
                           "accuracy": float(fs[:, 1].mean())}

    log(f"{'model':<40}{'macro-F1':>10}{'(+/-)':>8}{'accuracy':>10}{'minutes':>9}")
    ranked = sorted(results.items(), key=lambda kv: -kv[1]["macro_f1"])
    for name, r in ranked:
        log(f"{name:<40}{r['macro_f1']:>10.3f}{r['macro_f1_std']:>8.3f}{r['accuracy']:>10.3f}{r['seconds'] / 60:>9.1f}")
    log("")
    for name, r in baselines.items():
        log(f"{name:<40}{r['macro_f1']:>10.3f}{r['macro_f1_std']:>8.3f}{r['accuracy']:>10.3f}")
    best_name = ranked[0][0]
    shortcut = baselines["Baseline: brightness + sharpness only"]["macro_f1"]
    log("")
    if shortcut >= 0.5 * ranked[0][1]["macro_f1"]:
        log("WARNING: brightness + sharpness alone reach half or more of the best model's score.")
        log("The datasets differ in picture style, so part of the score may come from recognising the")
        log("DATASET, not the disease. We must test this properly in Stage 5.")
    else:
        log("The brightness + sharpness baseline is clearly weaker than the real models.")

    # ---- best model: per-class detail --------------------------------------------
    log("")
    log("-" * 78)
    log(f"3. BEST MODEL PER CLASS: {best_name} (cross-validation predictions, photo-weighted)")
    log("-" * 78)
    wv = photo_weights(gt, size_of)
    p, r, f, _ = precision_recall_fscore_support(yt, oofs[best_name], labels=classes,
                                                 sample_weight=wv, zero_division=0)
    log(f"{'class':<38}{'precision':>10}{'recall':>8}{'F1':>7}{'train grp':>10}")
    for k, c in enumerate(classes):
        log(f"{c:<38}{p[k]:>10.2f}{r[k]:>8.2f}{f[k]:>7.2f}{len(set(gt[yt == c])):>10}")

    # ---- final training of every candidate on the whole training part -------------
    log("")
    log("-" * 78)
    log("4. FINAL TRAINING (every model on the whole training part)")
    log("-" * 78)
    cand_dir = models_dir / "candidates"
    cand_dir.mkdir(parents=True, exist_ok=True)
    w_all = training_weights(yt, gt, size_of)
    for name, (build, use_w) in builders.items():
        print(f"Final fit: {name} ...")
        model = build()
        if use_w:
            model.fit(Xt, yt, clf__sample_weight=w_all)
        else:
            model.fit(Xt, yt)
        fname = "".join(ch if ch.isalnum() else "_" for ch in name).strip("_") + ".joblib"
        joblib.dump(model, cand_dir / fname)
        results[name]["file"] = fname
        log(f"  saved {cand_dir / fname}")
    (models_dir / "model_info.json").write_text(json.dumps({
        "created": started.isoformat(), "scikit_learn": sklearn.__version__,
        "classes": classes, "image_size": 128,
        "feature_layout": {"color": int(d["X_color"].shape[1]), "texture": int(d["X_texture"].shape[1]),
                           "hog": int(d["X_hog"].shape[1])},
        "best_model_by_cv": best_name, "cv_results": results, "baselines": baselines,
        "split_file": "data/splits/split_v1.csv",
        "note": "Models are trained on the TRAIN part only. The test part is untouched until Stage 5.",
    }, indent=2), encoding="utf-8")

    log("")
    log("The TEST set was not used for anything in this stage.")
    log(f"Best model by cross-validation: {best_name}")

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"stage4_training_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out), encoding="utf-8")
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()