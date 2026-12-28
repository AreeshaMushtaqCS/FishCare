"""
FishCare retrain v2 - Steps 7 to 9
Extract features, compare models, evaluate, save the final model and unusual-picture check.
"""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.covariance import LedoitWolf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from stage3_extract_features import extract_one  # noqa: E402

TRAIN_MANIFEST = ROOT / "data" / "inventory" / "step6_train_manifest.csv"
TEST_MANIFEST = ROOT / "data" / "inventory" / "step6_test_manifest.csv"
FEAT_DIR = ROOT / "data" / "features_v2"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
SEED = 42
N_FOLDS = 5
HOG_PCA = 100


def photo_weights(groups, size_of):
    return np.array([1.0 / size_of[g] for g in groups])


def training_weights(y, groups, size_of):
    w = photo_weights(groups, size_of)
    totals = defaultdict(float)
    for label, wi in zip(y, w):
        totals[label] += wi
    w = np.array([wi / totals[label] for label, wi in zip(y, w)])
    return w * len(w) / w.sum()


def preprocessor(n_basic, n_total):
    return ColumnTransformer([
        ("basic", StandardScaler(), list(range(0, n_basic))),
        ("hog", Pipeline([
            ("scale", StandardScaler()),
            ("pca", PCA(n_components=HOG_PCA, random_state=0)),
        ]), list(range(n_basic, n_total))),
    ])


def make_gb(n_basic, n_total):
    return Pipeline([
        ("prep", preprocessor(n_basic, n_total)),
        ("clf", HistGradientBoostingClassifier(
            max_iter=200, learning_rate=0.08, max_leaf_nodes=31,
            early_stopping=False, random_state=0)),
    ])


def extract_paths(paths, workers):
    colors, textures, hogs, bright, sharp, ok = [], [], [], [], [], []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, result in enumerate(pool.map(extract_one, paths, chunksize=16), start=1):
            if result is None:
                ok.append(False)
                colors.append(None)
                textures.append(None)
                hogs.append(None)
                bright.append(np.nan)
                sharp.append(np.nan)
            else:
                color, texture, hog_vec, mean_gray, sharpness = result
                ok.append(True)
                colors.append(color)
                textures.append(texture)
                hogs.append(hog_vec)
                bright.append(mean_gray)
                sharp.append(sharpness)
            if i % 2000 == 0:
                print(f"  features {i}/{len(paths)}", flush=True)
    return colors, textures, hogs, bright, sharp, ok


def stack_ok(rows, colors, textures, hogs, bright, sharp, ok):
    keep = [i for i, flag in enumerate(ok) if flag]
    Xc = np.stack([colors[i] for i in keep])
    Xt = np.stack([textures[i] for i in keep])
    Xh = np.stack([hogs[i] for i in keep])
    X = np.hstack([Xc, Xt, Xh]).astype(np.float32)
    meta = [rows[i] for i in keep]
    diag = np.array([[bright[i], sharp[i]] for i in keep], dtype=np.float32)
    return X, meta, diag


def score_photo(y_true, y_pred, groups):
    size_of = Counter(groups)
    w = photo_weights(groups, size_of)
    return {
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", sample_weight=w, zero_division=0)),
        "accuracy": float(accuracy_score(y_true, y_pred, sample_weight=w)),
    }


def main():
    started = datetime.now()
    FEAT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    workers = max(1, min(6, (os.cpu_count() or 2) - 1))

    train_rows = list(csv.DictReader(TRAIN_MANIFEST.open(encoding="utf-8")))
    test_rows = list(csv.DictReader(TEST_MANIFEST.open(encoding="utf-8")))
    print(f"train files {len(train_rows)}  test files {len(test_rows)}  workers {workers}", flush=True)

    feat_path = FEAT_DIR / "features_v2.npz"
    meta_path = FEAT_DIR / "features_meta_v2.csv"
    if feat_path.exists() and meta_path.exists():
        print("loading existing features_v2.npz", flush=True)
        d = np.load(feat_path, allow_pickle=True)
        X_train, X_test = d["X_train"], d["X_test"]
        y_train, y_test = d["y_train"], d["y_test"]
        g_train, g_test = d["g_train"], d["g_test"]
        src_train, src_test = d["src_train"], d["src_test"]
        aug_train = d["aug_train"]
        diag_train, diag_test = d["diag_train"], d["diag_test"]
        n_basic = int(d["n_basic"])
    else:
        print("extracting train features...", flush=True)
        tr = extract_paths([r["file_path"] for r in train_rows], workers)
        print("extracting test features...", flush=True)
        te = extract_paths([r["file_path"] for r in test_rows], workers)
        X_train, meta_train, diag_train = stack_ok(train_rows, *tr)
        X_test, meta_test, diag_test = stack_ok(test_rows, *te)
        y_train = np.array([r["fishcare_class"] for r in meta_train])
        y_test = np.array([r["fishcare_class"] for r in meta_test])
        g_train = np.array([r["group_id"] for r in meta_train])
        g_test = np.array([r["group_id"] for r in meta_test])
        src_train = np.array([r["source_folder"] for r in meta_train])
        src_test = np.array([r["source_folder"] for r in meta_test])
        aug_train = np.array([r["is_augmented"] == "1" for r in meta_train])
        n_basic = 47 + 40
        np.savez_compressed(
            feat_path,
            X_train=X_train, X_test=X_test,
            y_train=y_train, y_test=y_test,
            g_train=g_train, g_test=g_test,
            src_train=src_train, src_test=src_test,
            aug_train=aug_train,
            diag_train=diag_train, diag_test=diag_test,
            n_basic=n_basic,
        )
        with meta_path.open("w", newline="", encoding="utf-8") as fh:
            fields = ["split", "image_id", "file_path", "group_id", "fishcare_class", "source_folder", "is_augmented"]
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            for r in meta_train:
                w.writerow({k: r[k] for k in fields if k != "split"} | {"split": "train"})
            for r in meta_test:
                w.writerow({k: r[k] for k in fields if k != "split"} | {"split": "test"})
        print(f"saved features train {len(y_train)} test {len(y_test)}", flush=True)

    n_total = X_train.shape[1]
    classes = sorted(set(y_train) | set(y_test), key=str.lower)
    print(f"features {n_total}  classes {len(classes)}", flush=True)

    # Step 7: compare models on unique (non-augmented) train photos only.
    uniq = ~aug_train
    Xu, yu, gu = X_train[uniq], y_train[uniq], g_train[uniq]
    print(f"CV on unique train photos: {len(yu)}", flush=True)
    group_count = {cls: len(set(gu[yu == cls])) for cls in set(yu)}
    cv_classes = {cls for cls, n in group_count.items() if n >= N_FOLDS}
    cv_mask = np.array([cls in cv_classes for cls in yu])
    print(f"CV classes with at least {N_FOLDS} train groups: {len(cv_classes)}", flush=True)
    skipped = sorted(set(yu) - cv_classes)
    if skipped:
        print("CV skipped rare classes: " + ", ".join(skipped), flush=True)
    Xu_cv, yu_cv, gu_cv = Xu[cv_mask], yu[cv_mask], gu[cv_mask]

    builders = {
        "Dummy most frequent": lambda: Pipeline([
            ("prep", preprocessor(n_basic, n_total)),
            ("clf", DummyClassifier(strategy="most_frequent")),
        ]),
        "Logistic Regression": lambda: Pipeline([
            ("prep", preprocessor(n_basic, n_total)),
            ("clf", LogisticRegression(max_iter=3000, C=1.0)),
        ]),
        "Random Forest": lambda: Pipeline([
            ("prep", preprocessor(n_basic, n_total)),
            ("clf", RandomForestClassifier(n_estimators=200, min_samples_leaf=2, n_jobs=-1, random_state=0)),
        ]),
        "Gradient Boosting": lambda: make_gb(n_basic, n_total),
    }

    # brightness/sharpness cheating baseline
    brightness_model = Pipeline([
        ("scale", StandardScaler()),
        ("clf", HistGradientBoostingClassifier(max_iter=100, random_state=0)),
    ])

    cv = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    cv_results = {}
    size_u = Counter(gu_cv)
    for name, build in builders.items():
        fold_f1 = []
        t0 = time.time()
        print(f"CV {name}...", flush=True)
        for fold, (tr, va) in enumerate(cv.split(Xu_cv, yu_cv, gu_cv), start=1):
            model = build()
            w = training_weights(yu_cv[tr], gu_cv[tr], size_u)
            try:
                model.fit(Xu_cv[tr], yu_cv[tr], clf__sample_weight=w)
            except TypeError:
                model.fit(Xu_cv[tr], yu_cv[tr])
            pred = model.predict(Xu_cv[va])
            fold_f1.append(score_photo(yu_cv[va], pred, gu_cv[va])["macro_f1"])
            print(f"  fold {fold} macro-F1 {fold_f1[-1]:.3f}", flush=True)
        cv_results[name] = {
            "mean_macro_f1": float(np.mean(fold_f1)),
            "folds": [float(x) for x in fold_f1],
            "seconds": round(time.time() - t0, 1),
        }
        print(f"  mean {cv_results[name]['mean_macro_f1']:.3f}", flush=True)

    # cheating baseline CV
    fold_f1 = []
    Du = diag_train[uniq][cv_mask]
    print("CV brightness/sharpness baseline...", flush=True)
    for tr, va in cv.split(Du, yu_cv, gu_cv):
        brightness_model.fit(Du[tr], yu_cv[tr])
        pred = brightness_model.predict(Du[va])
        fold_f1.append(score_photo(yu_cv[va], pred, gu_cv[va])["macro_f1"])
    cv_results["Brightness and sharpness only"] = {
        "mean_macro_f1": float(np.mean(fold_f1)),
        "folds": [float(x) for x in fold_f1],
    }

    best_name = max(
        (k for k in cv_results if k != "Brightness and sharpness only" and k != "Dummy most frequent"),
        key=lambda k: cv_results[k]["mean_macro_f1"],
    )
    print(f"best CV model: {best_name}", flush=True)

    # Train-only Gradient Boosting on the 80k augmented train set, evaluate on original test photos.
    print("training train-only Gradient Boosting on augmented train set...", flush=True)
    size_train = Counter(g_train)
    gb = make_gb(n_basic, n_total)
    gb.fit(X_train, y_train, clf__sample_weight=training_weights(y_train, g_train, size_train))
    pred_test = gb.predict(X_test)
    test_scores = score_photo(y_test, pred_test, g_test)
    print(f"test photo-weighted accuracy {test_scores['accuracy']:.3f} macro-F1 {test_scores['macro_f1']:.3f}", flush=True)

    # per-class
    labels = sorted(set(y_test), key=str.lower)
    p, r, f, s = precision_recall_fscore_support(y_test, pred_test, labels=labels, zero_division=0)
    per_class = []
    for i, cls in enumerate(labels):
        per_class.append({
            "class": cls,
            "precision": float(p[i]),
            "recall": float(r[i]),
            "f1": float(f[i]),
            "test_images": int(s[i]),
            "test_groups": int(len(set(g_test[y_test == cls]))),
        })

    cm = confusion_matrix(y_test, pred_test, labels=labels)
    eval_dir = ROOT / "data" / "evaluation_v2"
    eval_dir.mkdir(parents=True, exist_ok=True)
    with (eval_dir / "confusion_matrix.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["true\\pred"] + labels)
        for i, cls in enumerate(labels):
            w.writerow([cls] + [int(x) for x in cm[i]])
    with (eval_dir / "test_predictions.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["group_id", "true", "pred", "source"])
        for g, yt, yp, src in zip(g_test, y_test, pred_test, src_test):
            w.writerow([g, yt, yp, src])

    # cross-source: south_asia_hf vs matsyadx_bd on shared classes
    shared = ["Bacterial Gill Disease", "Bacterial Red Disease", "Healthy"]
    def subset(X, y, src, names, sources):
        mask = np.isin(y, names) & np.isin(src, sources)
        return X[mask], y[mask]

    # use unique train+test originals from those sources
    X_all_u = np.vstack([Xu, X_test])
    y_all_u = np.concatenate([yu, y_test])
    src_all_u = np.concatenate([src_train[uniq], src_test])
    cross = {}
    for train_src, test_src, key in [
        ("south_asia_hf", "matsyadx_bd", "south_asia_to_matsyadx"),
        ("matsyadx_bd", "south_asia_hf", "matsyadx_to_south_asia"),
    ]:
        Xtr, ytr = subset(X_all_u, y_all_u, src_all_u, shared, [train_src])
        Xte, yte = subset(X_all_u, y_all_u, src_all_u, shared, [test_src])
        if len(ytr) and len(yte):
            m = make_gb(n_basic, n_total)
            m.fit(Xtr, ytr)
            pred = m.predict(Xte)
            cross[key] = {
                "train_images": int(len(ytr)),
                "test_images": int(len(yte)),
                "macro_f1": float(f1_score(yte, pred, average="macro", zero_division=0)),
                "accuracy": float(accuracy_score(yte, pred)),
                "chance": round(1 / len(shared), 3),
            }
            print(f"cross {key}: macro-F1 {cross[key]['macro_f1']:.3f}", flush=True)

    # Step 9: confidence threshold from train-only model on test photos
    proba = gb.predict_proba(X_test)
    conf = proba.max(axis=1)
    pred_labels = gb.classes_[proba.argmax(axis=1)]
    threshold = 0.6
    threshold_table = []
    for t in (0.5, 0.6, 0.7, 0.8, 0.9):
        mask = conf >= t
        if mask.sum() == 0:
            acc = 0.0
        else:
            acc = float((pred_labels[mask] == y_test[mask]).mean())
        threshold_table.append({"threshold": t, "coverage": float(mask.mean()), "accuracy": acc})
        if acc >= 0.85:
            threshold = t
            break

    # final model on all unique originals + augmented train files
    print("training final model on train+test unique photos plus train augmentations...", flush=True)
    # Use train augmented set + original test photos for the deployed model.
    X_final = np.vstack([X_train, X_test])
    y_final = np.concatenate([y_train, y_test])
    g_final = np.concatenate([g_train, g_test])
    size_final = Counter(g_final)
    final = make_gb(n_basic, n_total)
    final.fit(X_final, y_final, clf__sample_weight=training_weights(y_final, g_final, size_final))
    joblib.dump(final, MODELS / "fishcare_final.joblib")
    joblib.dump(gb, MODELS / "candidates_v2_gradient_boosting_train_only.joblib")

    # unusual check on unique original photos
    print("fitting unusual-picture check...", flush=True)
    Xu_all = np.vstack([Xu, X_test])
    Xt = final.named_steps["prep"].transform(Xu_all)
    cov = LedoitWolf().fit(Xt)
    # reference distances via a simple split
    rng = np.random.default_rng(SEED)
    idx = np.arange(len(Xt))
    rng.shuffle(idx)
    cut = max(1, int(0.8 * len(idx)))
    fit_i, ref_i = idx[:cut], idx[cut:]
    cov_ref = LedoitWolf().fit(Xt[fit_i])
    ref_dist = cov_ref.mahalanobis(Xt[ref_i])
    threshold_ood = float(np.percentile(ref_dist, 99.0))
    ood = {
        "mean": cov.location_,
        "precision": cov.precision_,
        "threshold": threshold_ood,
        "percentile": 99.0,
    }
    joblib.dump(ood, MODELS / "fishcare_ood.joblib")

    info = {
        "created": datetime.now().isoformat(timespec="seconds"),
        "scikit_learn": __import__("sklearn").__version__,
        "model": "Gradient Boosting (HistGradientBoosting) with standardisation and PCA on HOG",
        "classes": list(final.classes_),
        "image_size": 128,
        "confidence_threshold": threshold,
        "trained_on": f"{len(y_final)} images: {int((~aug_train).sum())} unique train photos, {int(aug_train.sum())} train augmentations, {len(y_test)} unique test photos",
        "evaluation_of_train_only_version": {
            "test_accuracy_photo_weighted": round(test_scores["accuracy"], 3),
            "test_macro_f1_photo_weighted": round(test_scores["macro_f1"], 3),
            "test_groups": int(len(set(g_test))),
            "test_images": int(len(y_test)),
        },
        "cv_unique_train": cv_results,
        "best_cv_model": best_name,
        "cross_dataset": cross,
        "per_class_test": per_class,
        "confidence_table": threshold_table,
        "known_limitations": [
            "Accuracy was measured on held-out unique photos from the collected public datasets.",
            "Cross-source scores show whether the model works on photos from another dataset.",
            "Branchitis, Keratitis and Lymphocystis had no kept folders in this collection.",
            "White Spot Disease and Swim Bladder Disease had only one photo group after near-copy grouping.",
            "The model cannot tell whether a picture shows a fish, and only knows the listed classes.",
            "FishCare is a student prototype, not a diagnostic tool.",
        ],
        "unusual_check": {
            "method": "Mahalanobis distance (Ledoit-Wolf covariance) on the model's preprocessed features",
            "threshold_percentile": 99.0,
            "threshold": threshold_ood,
        },
    }
    (MODELS / "fishcare_final_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    (MODELS / "model_info.json").write_text(json.dumps({
        "best_model": best_name,
        "cv": cv_results,
        "classes": list(final.classes_),
    }, indent=2), encoding="utf-8")

    # reports
    lines = [
        "FishCare steps 7-9: features, train, evaluate, save model",
        f"Created: {started:%Y-%m-%d %H:%M:%S}",
        f"Finished: {datetime.now():%Y-%m-%d %H:%M:%S}",
        "",
        f"Train feature rows: {len(y_train)}",
        f"Test feature rows: {len(y_test)}",
        f"Unique train photos used in CV: {len(yu)}",
        "",
        "Cross-validation on unique train photos (macro-F1)",
    ]
    for name, res in cv_results.items():
        lines.append(f"  {res['mean_macro_f1']:.3f}  {name}")
    lines += [
        "",
        f"Best compared model: {best_name}",
        "Deployed model: Gradient Boosting, matching the existing website predictor.",
        "",
        f"Held-out test photo-weighted accuracy: {test_scores['accuracy']:.3f}",
        f"Held-out test photo-weighted macro-F1: {test_scores['macro_f1']:.3f}",
        f"Test groups: {len(set(g_test))}  test images: {len(y_test)}",
        "",
        "Per-class test F1",
    ]
    for row in per_class:
        lines.append(f"  {row['f1']:.3f}  {row['class']}  test images {row['test_images']}  groups {row['test_groups']}")
    lines.append("")
    lines.append("Cross-source test")
    for k, v in cross.items():
        lines.append(f"  {k}: macro-F1 {v['macro_f1']:.3f}  accuracy {v['accuracy']:.3f}  chance {v['chance']}")
    lines += [
        "",
        f"Confidence threshold: {threshold}",
        "Saved models/fishcare_final.joblib, fishcare_final_info.json, fishcare_ood.joblib",
    ]
    report = REPORTS / "stage7_9_train_eval_20261228.txt"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "data" / "inventory" / "step7_9_summary.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
