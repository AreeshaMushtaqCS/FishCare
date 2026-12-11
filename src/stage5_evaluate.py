"""
FishCare - Stage 5: Evaluation on the untouched TEST set
========================================================

Input : data/features/features_v1.npz, data/splits/split_v1.csv,
        models/candidates/*.joblib, models/model_info.json     (Stage 3 + 4)
Output: reports/stage5_evaluation_<time>.txt
        reports/figures/confusion_matrix.png
        data/evaluation/confusion_matrix.csv
        data/evaluation/test_predictions.csv

Important rule: the FINAL model was chosen in Stage 4 by cross-validation, NOT by the
test score. This program only reports the test scores of all models. We never pick
a model because it looks better on the test set.

What is measured
----------------
1. Accuracy, precision, recall, F1 of every model on the test set. 'photo-weighted'
   means a photo with 30 copies counts once. 'image-level' counts every file.
2. For the final model: per-class scores, the confusion matrix, the most confused
   class pairs, and 95 % confidence ranges. The ranges come from re-drawing the test
   GROUPS many times (bootstrap): with only ~12 test groups in a class, a score
   can easily be off by a lot, and the range shows how much.
3. Does the model work on every dataset, or only on some?
4. Which feature group matters (colour, texture, HOG)? Each is tried alone.
5. THE CHEATING TEST: for the classes that two datasets share (Gill, Red, Healthy
   in archive5 and MatsyaDx) a model is trained on one dataset and tested on the
   OTHER. If scores collapse, the model mostly learned dataset style, not disease.

Needs:  python -m pip install matplotlib      (for the picture of the confusion matrix)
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
    from sklearn.compose import ColumnTransformer
    from sklearn.decomposition import PCA
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                                 precision_recall_fscore_support)
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
except ImportError:
    print("This stage needs scikit-learn (python -m pip install scikit-learn).")
    sys.exit(1)

from stage4_train_models import HOG_PCA_COMPONENTS, photo_weights, training_weights

N_BOOT = 500
MIN_PER_SOURCE = 50      # a class must have this many images in a dataset for the cross-dataset test


def new_gb():
    return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.08, max_leaf_nodes=31,
                                          early_stopping=False, random_state=0)


def blocks_pipeline(blocks, ranges):
    """Gradient Boosting on a chosen set of feature groups."""
    parts = []
    for b in blocks:
        cols = list(range(*ranges[b]))
        if b == "hog":
            parts.append((b, Pipeline([("s", StandardScaler()),
                                       ("p", PCA(n_components=HOG_PCA_COMPONENTS, random_state=0))]), cols))
        else:
            parts.append((b, StandardScaler(), cols))
    return Pipeline([("prep", ColumnTransformer(parts)), ("clf", new_gb())])


def fit_weighted(model, X, y, g, size_of):
    model.fit(X, y, clf__sample_weight=training_weights(y, g, size_of))
    return model


def summary(y, pred, g, size_of):
    w = photo_weights(g, size_of)
    p, r, f, _ = precision_recall_fscore_support(y, pred, average="macro", sample_weight=w, zero_division=0)
    return {"acc": accuracy_score(y, pred, sample_weight=w), "prec": p, "rec": r, "f1": f,
            "f1_img": f1_score(y, pred, average="macro", zero_division=0),
            "acc_img": accuracy_score(y, pred)}


def macro_f1_present(y, pred, w):
    labels = sorted(set(y))
    return f1_score(y, pred, labels=labels, average="macro", sample_weight=w, zero_division=0)


# --------------------------------------------------------------------------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    root = Path(__file__).resolve().parent.parent
    feat = root / "data" / "features" / "features_v1.npz"
    split_path = root / "data" / "splits" / "split_v1.csv"
    info_path = root / "models" / "model_info.json"
    for p in (feat, split_path, info_path):
        if not p.exists():
            print(f"ERROR: {p} not found. Run Stages 3 and 4 first.")
            sys.exit(1)

    out = []
    def log(t=""):
        print(t)
        out.append(t)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 5 - EVALUATION ON THE TEST SET")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    d = np.load(feat)
    X = np.hstack([d["X_color"], d["X_texture"], d["X_hog"]]).astype(np.float32)
    nc, nt = d["X_color"].shape[1], d["X_texture"].shape[1]
    ranges = {"color": (0, nc), "texture": (nc, nc + nt), "hog": (nc + nt, X.shape[1])}
    y, g, src, ids = d["fishcare_class"], d["group_id"], d["source"], d["image_id"]
    with open(split_path, newline="", encoding="utf-8-sig") as fh:
        table = {r["image_id"]: r for r in csv.DictReader(fh)}
    is_test = np.array([table[i]["split"] == "test" for i in ids])
    info = json.loads(info_path.read_text(encoding="utf-8"))
    classes = info["classes"]
    final_name = info["best_model_by_cv"]
    size_of = Counter(g)
    tr, te = ~is_test, is_test
    Xtr, ytr, gtr = X[tr], y[tr], g[tr]
    Xte, yte, gte, ste = X[te], y[te], g[te], src[te]
    wte = photo_weights(gte, size_of)
    log(f"Test set: {te.sum()} images, {len(set(gte))} groups.   Final model (chosen in Stage 4 by CV): {final_name}")

    # ---- 1. all models on the test set ---------------------------------------------
    log("")
    log("-" * 78)
    log("1. ALL MODELS ON THE TEST SET (photo-weighted unless stated)")
    log("-" * 78)
    log(f"{'model':<28}{'CV F1':>7}{'acc':>7}{'prec':>7}{'recall':>8}{'F1':>7}{'F1 image-level':>16}")
    preds = {}
    for name, rec in info["cv_results"].items():
        model = joblib.load(root / "models" / "candidates" / rec["file"])
        preds[name] = model.predict(Xte)
        s = summary(yte, preds[name], gte, size_of)
        star = " *" if name == final_name else ""
        log(f"{name + star:<28}{rec['macro_f1']:>7.3f}{s['acc']:>7.3f}{s['prec']:>7.3f}{s['rec']:>8.3f}"
            f"{s['f1']:>7.3f}{s['f1_img']:>16.3f}")
    log("(* = final model. 'CV F1' = the Stage 4 cross-validation score, for comparison.)")
    pred = preds[final_name]

    # ---- 2. final model in detail ----------------------------------------------------
    log("")
    log("-" * 78)
    log(f"2. FINAL MODEL IN DETAIL: {final_name}")
    log("-" * 78)
    p, r, f, _ = precision_recall_fscore_support(yte, pred, labels=classes, sample_weight=wte, zero_division=0)

    rng = np.random.default_rng(0)
    group_rows = defaultdict(list)
    for i, gg in enumerate(gte):
        group_rows[gg].append(i)
    group_list = sorted(group_rows)
    boot_macro, boot_class = [], []
    for _ in range(N_BOOT):
        pick = rng.choice(len(group_list), size=len(group_list), replace=True)
        idx = np.concatenate([group_rows[group_list[k]] for k in pick])
        wb = photo_weights(gte[idx], size_of)
        pb, rb, fb, sb = precision_recall_fscore_support(yte[idx], pred[idx], labels=classes,
                                                         sample_weight=wb, zero_division=0)
        fb = np.where(sb > 0, fb, np.nan)
        boot_class.append(fb)
        boot_macro.append(np.nanmean(fb))
    boot_class = np.array(boot_class)
    lo, hi = np.percentile(boot_macro, [2.5, 97.5])
    overall = summary(yte, pred, gte, size_of)
    log(f"Accuracy (photo-weighted) : {overall['acc']:.3f}")
    log(f"Macro-F1 (photo-weighted) : {overall['f1']:.3f}    95% range: {lo:.3f} - {hi:.3f}")
    log("")
    log(f"{'class':<38}{'precision':>10}{'recall':>8}{'F1':>7}{'  95% range of F1':>20}{'test grp':>10}")
    for k, c in enumerate(classes):
        clo, chi = np.nanpercentile(boot_class[:, k], [2.5, 97.5])
        log(f"{c:<38}{p[k]:>10.2f}{r[k]:>8.2f}{f[k]:>7.2f}{clo:>12.2f} -{chi:>5.2f}{len(set(gte[yte == c])):>10}")

    cm_img = confusion_matrix(yte, pred, labels=classes)
    cm_w = confusion_matrix(yte, pred, labels=classes, sample_weight=wte)
    cm_pct = cm_w / np.maximum(cm_w.sum(axis=1, keepdims=True), 1e-12) * 100
    code = {c: chr(ord("A") + k) for k, c in enumerate(classes)}
    log("")
    log("Confusion matrix: rows = TRUE class, columns = PREDICTED class, % of the true class")
    log("(photo-weighted). The diagonal is correct. Letters stand for classes:")
    for c in classes:
        log(f"   {code[c]} = {c}")
    log("      " + "".join(f"{code[c]:>6}" for c in classes))
    for k, c in enumerate(classes):
        log(f"   {code[c]}  " + "".join(f"{cm_pct[k, j]:>6.0f}" for j in range(len(classes))))
    off = [(cm_pct[k, j], classes[k], classes[j]) for k in range(len(classes))
           for j in range(len(classes)) if k != j]
    log("")
    log("Most frequent mix-ups (true class -> predicted as):")
    for pct, a, b in sorted(off, reverse=True)[:8]:
        log(f"   {pct:>4.0f}%  {a}  ->  {b}")

    # ---- 3. per dataset ----------------------------------------------------------------
    log("")
    log("-" * 78)
    log("3. DOES THE FINAL MODEL WORK ON EVERY DATASET? (test images, photo-weighted)")
    log("-" * 78)
    log(f"{'dataset':<28}{'images':>8}{'groups':>8}{'accuracy':>10}{'macro-F1*':>11}")
    for s in sorted(set(ste)):
        m = ste == s
        log(f"{s:<28}{m.sum():>8}{len(set(gte[m])):>8}"
            f"{accuracy_score(yte[m], pred[m], sample_weight=wte[m]):>10.3f}"
            f"{macro_f1_present(yte[m], pred[m], wte[m]):>11.3f}")
    log("* macro-F1 over the classes that dataset has in the test set.")

    # ---- 4. feature groups -----------------------------------------------------------------
    log("")
    log("-" * 78)
    log("4. WHICH FEATURES MATTER? (Gradient Boosting, trained on the training part, test set)")
    log("-" * 78)
    log(f"{'features':<28}{'accuracy':>10}{'macro-F1':>10}")
    for label, blocks in [("colour only", ["color"]), ("texture only", ["texture"]), ("HOG (shape) only", ["hog"]),
                          ("colour + texture", ["color", "texture"])]:
        print(f"Trying: {label} ...")
        m = fit_weighted(blocks_pipeline(blocks, ranges), Xtr, ytr, gtr, size_of)
        pr = m.predict(Xte)
        s = summary(yte, pr, gte, size_of)
        log(f"{label:<28}{s['acc']:>10.3f}{s['f1']:>10.3f}")
    log(f"{'all three (final features)':<28}{summary(yte, preds['Gradient Boosting'], gte, size_of)['acc']:>10.3f}"
        f"{summary(yte, preds['Gradient Boosting'], gte, size_of)['f1']:>10.3f}")

    # ---- 5. cheating test --------------------------------------------------------------------
    log("")
    log("-" * 78)
    log("5. THE CHEATING TEST: TRAIN ON ONE DATASET, TEST ON ANOTHER")
    log("-" * 78)
    by_src_cls = Counter(zip(src, y))
    sources = sorted(set(src))
    shared, pair = None, None
    for i, a in enumerate(sources):
        for b in sources[i + 1:]:
            common = [c for c in classes if by_src_cls[(a, c)] >= MIN_PER_SOURCE and by_src_cls[(b, c)] >= MIN_PER_SOURCE]
            if shared is None or len(common) > len(shared):
                shared, pair = common, (a, b)
    if not shared or len(shared) < 2:
        log("No two datasets share at least two classes with enough images; test skipped.")
    else:
        a, b = pair
        log(f"Datasets: {a} and {b}")
        log(f"Classes both have ({len(shared)}): {', '.join(shared)}")
        log("Chance level for macro-F1 is about 1 divided by the number of classes "
            f"= {1 / len(shared):.2f}.")
        log("")
        keep = np.isin(y, shared)

        def run(train_src, test_src, same):
            mtr = keep & (src == train_src) & tr
            if same:
                mte = keep & (src == test_src) & te
            else:
                shared_groups = set(g[keep & (src == train_src)])
                mte = keep & (src == test_src) & ~np.isin(g, list(shared_groups))
            model = fit_weighted(blocks_pipeline(["color", "texture", "hog"], ranges),
                                 X[mtr], y[mtr], g[mtr], size_of)
            pr = model.predict(X[mte])
            w = photo_weights(g[mte], size_of)
            return (macro_f1_present(y[mte], pr, w), accuracy_score(y[mte], pr, sample_weight=w),
                    int(mte.sum()), len(set(g[mte])))

        log(f"{'train on':<28}{'test on':<28}{'macro-F1':>9}{'accuracy':>10}{'images':>8}{'groups':>8}")
        for tr_s, te_s, same in [(a, a, True), (b, b, True), (a, b, False), (b, a, False)]:
            print(f"Cheating test: train {tr_s} -> test {te_s} ...")
            f1v, accv, n_img, n_grp = run(tr_s, te_s, same)
            tag = "  (same dataset)" if same else "  (OTHER dataset)"
            log(f"{tr_s:<28}{te_s:<28}{f1v:>9.3f}{accv:>10.3f}{n_img:>8}{n_grp:>8}{tag}")
        log("")
        log("How to read this: if 'same dataset' scores are high but 'OTHER dataset' scores drop to")
        log("near chance, the model learned the dataset's picture style, not the disease.")

    # ---- save files ----------------------------------------------------------------------------
    eval_dir = root / "data" / "evaluation"
    eval_dir.mkdir(parents=True, exist_ok=True)
    with open(eval_dir / "confusion_matrix.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["true \\ predicted (image counts)"] + classes)
        for k, c in enumerate(classes):
            w.writerow([c] + [int(v) for v in cm_img[k]])
    with open(eval_dir / "test_predictions.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["image_id", "group_id", "source", "true_class", "predicted_class", "correct"])
        for i, idx in enumerate(np.where(te)[0]):
            w.writerow([ids[idx], gte[i], ste[i], yte[i], pred[i], int(yte[i] == pred[i])])

    log("")
    log("-" * 78)
    log("6. FILES")
    log("-" * 78)
    log(f"  {eval_dir / 'confusion_matrix.csv'}")
    log(f"  {eval_dir / 'test_predictions.csv'}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig_dir = root / "reports" / "figures"
        fig_dir.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(9, 8))
        im = ax.imshow(cm_pct, cmap="Blues", vmin=0, vmax=100)
        ax.set_xticks(range(len(classes)))
        ax.set_yticks(range(len(classes)))
        ax.set_xticklabels([code[c] for c in classes])
        ax.set_yticklabels([f"{code[c]} {c[:26]}" for c in classes])
        ax.set_xlabel("Predicted class (letters as in the report)")
        ax.set_ylabel("True class")
        ax.set_title(f"Confusion matrix, % of each true class ({final_name}, test set)")
        for k in range(len(classes)):
            for j in range(len(classes)):
                ax.text(j, k, f"{cm_pct[k, j]:.0f}", ha="center", va="center",
                        color="white" if cm_pct[k, j] > 55 else "black", fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.04)
        fig.tight_layout()
        fig.savefig(fig_dir / "confusion_matrix.png", dpi=150)
        plt.close(fig)
        log(f"  {fig_dir / 'confusion_matrix.png'}")
    except ImportError:
        log("  (confusion_matrix.png not made: install matplotlib with  python -m pip install matplotlib)")

    rep_dir = root / "reports"
    rep_dir.mkdir(parents=True, exist_ok=True)
    report_path = rep_dir / f"stage5_evaluation_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out), encoding="utf-8")
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()