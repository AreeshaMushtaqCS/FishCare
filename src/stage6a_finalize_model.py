"""
FishCare - Stage 6a: Finalise the model for the app
===================================================

Input : data/features/features_v1.npz, data/splits/split_v1.csv, models/model_info.json,
        models/candidates/Gradient_Boosting.joblib        (Stages 3-5)
Output: models/fishcare_final.joblib            the model the app will use
        models/fishcare_final_info.json         class names, confidence threshold, limitations
        reports/stage6a_finalize_<time>.txt

What this program does
----------------------
1. CONFIDENCE CHECK. The model gives a probability with every answer. Using the
   Stage 4 model (trained on the TRAIN part only) and the TEST photos, we check: when the
   model says "90 % sure", is it right about 90 % of the time? From this we choose the
   probability above which the app says "confident" and below which it says "uncertain".
   (Rule fixed in advance: the lowest threshold from 0.5, 0.6, 0.7, 0.8, 0.9 at which the
   photo-weighted accuracy of the answers above it is at least 85 %.)

2. FINAL MODEL. The same Gradient Boosting model is trained again on ALL labelled images
   (train + test): 20 % more photos, which helps the small classes. Its quality is the one
   measured in Stage 5 for the train-only version; we cannot measure it on test photos any
   more because it has now seen them.

3. SELF-CHECK. The prediction code in fishcare_predict.py must produce exactly the same
   numbers as Stage 3. We compare them on 25 random images.

4. SMOKE TEST. A few pictures are run through the saved model and the predictor.

Run: stage6a_finalize_model.py        (about 3-5 minutes)
"""

import csv
import json
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    import joblib
    import sklearn
    from sklearn.metrics import accuracy_score, f1_score
except ImportError:
    print("This stage needs scikit-learn (python -m pip install scikit-learn).")
    sys.exit(1)

from fishcare_predict import FishCarePredictor, features_from_source
from stage4_train_models import model_builders, photo_weights, training_weights

THRESHOLD_CANDIDATES = [0.5, 0.6, 0.7, 0.8, 0.9]
REQUIRED_ACCURACY = 0.85


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    root = Path(__file__).resolve().parent.parent
    models_dir = root / "models"
    fdir = root / "data" / "features"
    cand = models_dir / "candidates" / "Gradient_Boosting.joblib"
    for p in (fdir / "features_v1.npz", fdir / "features_meta.csv", root / "data" / "splits" / "split_v1.csv",
              models_dir / "model_info.json", cand):
        if not p.exists():
            print(f"ERROR: {p} not found. Run Stages 3 and 4 first.")
            sys.exit(1)
    if (models_dir / "fishcare_final.joblib").exists():
        print("STOPPED: models/fishcare_final.joblib already exists. Rename or delete it to run again.")
        sys.exit(1)

    out = []
    def log(t=""):
        print(t)
        out.append(t)

    started = datetime.now()
    log("=" * 78)
    log("FISHCARE - STAGE 6a - FINALISE THE MODEL")
    log("=" * 78)
    log(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    d = np.load(fdir / "features_v1.npz")
    n_basic = d["X_color"].shape[1] + d["X_texture"].shape[1]
    X = np.hstack([d["X_color"], d["X_texture"], d["X_hog"]]).astype(np.float32)
    y, g, ids = d["fishcare_class"], d["group_id"], d["image_id"]
    with open(fdir / "features_meta.csv", newline="", encoding="utf-8-sig") as fh:
        meta = list(csv.DictReader(fh))
    with open(root / "data" / "splits" / "split_v1.csv", newline="", encoding="utf-8-sig") as fh:
        table = {r["image_id"]: r for r in csv.DictReader(fh)}
    is_test = np.array([table[i]["split"] == "test" for i in ids])
    size_of = Counter(g)

    # ---- 1. confidence check ------------------------------------------------------
    log("")
    log("-" * 78)
    log("1. CAN WE TRUST THE PROBABILITIES? (train-only model, test photos, photo-weighted)")
    log("-" * 78)
    model_tr = joblib.load(cand)
    proba = model_tr.predict_proba(X[is_test])
    classes = list(model_tr.classes_)
    pred = np.array(classes)[proba.argmax(axis=1)]
    top = proba.max(axis=1)
    yte, gte = y[is_test], g[is_test]
    w = photo_weights(gte, size_of)
    correct = (pred == yte).astype(float)
    macro_f1 = f1_score(yte, pred, average="macro", sample_weight=w, zero_division=0)
    acc = accuracy_score(yte, pred, sample_weight=w)
    log(f"Train-only model on the test set: accuracy {acc:.3f}, macro-F1 {macro_f1:.3f}  (same as Stage 5)")
    log("")
    edges = [0.0, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0001]
    log(f"{'model says':<14}{'photos*':>9}{'share':>8}{'was right':>11}")
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (top >= lo) & (top < hi)
        if m.sum() == 0:
            continue
        log(f"{lo:.1f} - {min(hi, 1.0):.1f}   {w[m].sum():>9.0f}{w[m].sum() / w.sum() * 100:>7.0f}%"
            f"{(correct[m] * w[m]).sum() / w[m].sum() * 100:>10.0f}%")
    log("* photos = groups counted once each.")
    log("")
    log(f"{'threshold':<12}{'answers above it':>18}{'right among them':>18}")
    chosen = None
    for t in THRESHOLD_CANDIDATES:
        m = top >= t
        share = w[m].sum() / w.sum() if m.any() else 0
        accm = (correct[m] * w[m]).sum() / w[m].sum() if m.any() else 0
        log(f"{t:<12.1f}{share * 100:>17.0f}%{accm * 100:>17.0f}%")
        if chosen is None and m.any() and accm >= REQUIRED_ACCURACY:
            chosen = t
    if chosen is None:
        chosen = THRESHOLD_CANDIDATES[-1]
        log(f"No threshold reached {REQUIRED_ACCURACY:.0%}; using the strictest one ({chosen}).")
    log(f"Chosen 'confident' threshold: {chosen}")

    # ---- 2. final model on ALL data ------------------------------------------------
    log("")
    log("-" * 78)
    log("2. TRAINING THE FINAL MODEL ON ALL LABELLED IMAGES")
    log("-" * 78)
    print("Training (about 2-3 minutes) ...")
    t0 = time.time()
    build, _use_w = model_builders(n_basic, X.shape[1])["Gradient Boosting"]
    final = build()
    final.fit(X, y, clf__sample_weight=training_weights(y, g, size_of))
    models_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(final, models_dir / "fishcare_final.joblib")
    log(f"Trained on {len(y)} images ({len(size_of)} photo groups), {len(classes)} classes, "
        f"{(time.time() - t0) / 60:.1f} minutes.")

    # ---- 3. self-check ---------------------------------------------------------------
    log("")
    log("-" * 78)
    log("3. SELF-CHECK: does fishcare_predict.py give exactly the Stage 3 numbers?")
    log("-" * 78)
    rng = np.random.default_rng(0)
    sample = rng.choice(len(meta), size=25, replace=False)
    worst = 0.0
    for k in sample:
        row = features_from_source(root / meta[k]["clean_path"])
        worst = max(worst, float(np.abs(row - X[k]).max()))
    log(f"Largest difference over 25 images: {worst:.2e}")
    if worst > 1e-4:
        log("WARNING: the numbers differ! The predictor does not match Stage 3 - do not use the app yet.")
    else:
        log("OK: the predictor measures pictures exactly like the training did.")

    # ---- 4. info file + smoke test ------------------------------------------------------
    info = {
        "created": started.isoformat(),
        "scikit_learn": sklearn.__version__,
        "model": "Gradient Boosting (HistGradientBoosting) with standardisation and PCA on HOG",
        "classes": classes,
        "image_size": 128,
        "confidence_threshold": chosen,
        "trained_on": f"all {len(y)} labelled images (train + test parts)",
        "evaluation_of_train_only_version": {
            "test_accuracy_photo_weighted": round(float(acc), 3),
            "test_macro_f1_photo_weighted": round(float(macro_f1), 3),
            "test_groups": int(len(set(gte))),
        },
        "known_limitations": [
            "Accuracy was measured only on new photos from the SAME datasets used for training.",
            "Trained on one dataset and tested on another, the model scored near or below chance "
            "(macro-F1 0.34 and 0.18 against a chance level of 0.33).",
            "Keratitis and Branchitis are the weakest classes (few independent photos).",
            "The model cannot tell whether a picture shows a fish, and only knows the listed classes.",
        ],
    }
    (models_dir / "fishcare_final_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")

    log("")
    log("-" * 78)
    log("4. SMOKE TEST (saved model + predictor on 6 pictures)")
    log("-" * 78)
    log("These pictures were part of the final training, so this only proves that the files work.")
    predictor = FishCarePredictor()
    pick = rng.choice(len(meta), size=6, replace=False)
    for k in pick:
        res = predictor.predict(root / meta[k]["clean_path"])
        log(f"  true: {meta[k]['fishcare_class']:<34} predicted: {res['label']:<34}"
            f"{res['confidence'] * 100:>4.0f}%  {res['status']}")

    log("")
    log(f"Saved: {models_dir / 'fishcare_final.joblib'}")
    log(f"Saved: {models_dir / 'fishcare_final_info.json'}")
    rep = root / "reports"
    rep.mkdir(parents=True, exist_ok=True)
    (rep / f"stage6a_finalize_{started:%Y%m%d_%H%M%S}.txt").write_text("\n".join(out), encoding="utf-8")
    print("\nReport saved in the reports folder.")


if __name__ == "__main__":
    main()