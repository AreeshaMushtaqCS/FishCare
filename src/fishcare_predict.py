"""
FishCare - prediction module
============================

One self-contained file that turns a fish picture into a prediction. It is used

  * from the command line:      python src/fishcare_predict.py my_fish.jpg
  * from Python / Flask:        from fishcare_predict import FishCarePredictor
                                predictor = FishCarePredictor()
                                result = predictor.predict("my_fish.jpg")

To use it inside another project (for example your Flask app) copy THREE things:
  1. this file                              fishcare_predict.py
  2. models/fishcare_final.joblib           the trained model
  3. models/fishcare_final_info.json        class names, thresholds, limitations
  4. models/fishcare_ood.joblib             (optional) the "unusual picture" check from Stage 6b
and pass their paths:  FishCarePredictor(model_path="...", info_path="...", ood_path="...")

The feature measurements below are an exact copy of Stage 3. If you ever change Stage 3
you MUST change them here too and retrain the model (Stage 6a checks that they agree).

Needs: pillow, numpy, scipy, scikit-image, scikit-learn, joblib
       (python -m pip install scikit-image scikit-learn)
"""

import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import laplace  # noqa: F401  (kept so the environment check matches Stage 3)
from skimage.color import rgb2gray, rgb2hsv
from skimage.feature import graycomatrix, graycoprops, hog, local_binary_pattern

IMG_SIZE = 128
GLCM_PROPS = ["contrast", "dissimilarity", "homogeneity", "energy", "correlation", "ASM"]

DISCLAIMER = ("FishCare is a student screening aid, not a diagnosis. It only knows the conditions it was "
              "trained on, cannot tell whether a picture really shows a fish, and was NOT tested on photos "
              "from sources other than its training datasets. Ask an aquaculture or veterinary expert "
              "before treating fish.")


# --------------------------------------------------------------------------
# Picture -> numbers (exact copy of Stage 3)
# --------------------------------------------------------------------------
def load_rgb(source):
    """Open a path, bytes, file-like object or PIL image; return a 128x128 RGB uint8 array."""
    if isinstance(source, Image.Image):
        img = source.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
        return np.asarray(img)
    if isinstance(source, (bytes, bytearray)):
        source = io.BytesIO(source)
    with Image.open(source) as im:
        im.draft("RGB", (IMG_SIZE * 2, IMG_SIZE * 2))
        img = im.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
    return np.asarray(img)


def features_from_rgb(rgb):
    """Returns one row of 1851 numbers: 47 colour + 40 texture + 1764 HOG."""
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
    return np.concatenate([color, texture, hog_vec])


def features_from_source(source):
    return features_from_rgb(load_rgb(source))


# --------------------------------------------------------------------------
class FishCarePredictor:
    def __init__(self, model_path=None, info_path=None, ood_path=None):
        import joblib
        base = Path(__file__).resolve().parent.parent / "models"
        model_path = Path(model_path) if model_path else base / "fishcare_final.joblib"
        info_path = Path(info_path) if info_path else base / "fishcare_final_info.json"
        if not model_path.exists() or not info_path.exists():
            raise FileNotFoundError(
                f"Model files not found ({model_path.name}, {info_path.name}). Run stage6a_finalize_model.py first.")
        self.model = joblib.load(model_path)
        self.info = json.loads(info_path.read_text(encoding="utf-8"))
        self.threshold = float(self.info.get("confidence_threshold", 0.7))
        # optional "unusual picture" check (Stage 6b)
        ood_path = Path(ood_path) if ood_path else model_path.parent / "fishcare_ood.joblib"
        self.ood = joblib.load(ood_path) if ood_path.exists() else None

    def predict(self, source, top=3):
        """
        source: file path, bytes, file-like object or PIL image.
        Returns a dictionary with the best guess, the top-N list and a confidence status.
        """
        if isinstance(source, (str, Path)):
            path = Path(source)
            if path.is_dir():
                raise ValueError(f"'{path}' is a folder, not a picture file.")
            if not path.exists():
                raise ValueError(f"File not found: '{path}'. Check the spelling and the file extension "
                                 "(.jpg, .jpeg, .png ...).")
        try:
            rgb = load_rgb(source)
        except Exception as exc:  # noqa: BLE001
            raise ValueError(
                f"This file could not be opened as a picture ({type(exc).__name__}). Supported: JPG, PNG, "
                "WEBP, BMP, GIF, TIFF. iPhone HEIC pictures must be converted to JPG first.") from exc
        x = features_from_rgb(rgb).reshape(1, -1)
        proba = self.model.predict_proba(x)[0]
        classes = list(self.model.classes_)
        order = np.argsort(-proba)
        ranked = [(classes[i], float(proba[i])) for i in order[:top]]
        best, p1 = ranked[0]
        warnings = []
        try:
            if isinstance(source, Image.Image):
                w, h = source.size
            else:
                data = source if isinstance(source, (bytes, bytearray)) else None
                with Image.open(io.BytesIO(data) if data is not None else source) as im:
                    w, h = im.size
            if min(w, h) < 100:
                warnings.append("The picture is very small, so the result is less reliable.")
        except Exception:  # noqa: BLE001
            pass
        confident = p1 >= self.threshold
        unusual, percentile = False, None
        if self.ood is not None:
            z = self.model.named_steps["prep"].transform(x)
            dist = float(np.sqrt(self.ood["lw"].mahalanobis(z)[0]))
            percentile = float(np.searchsorted(self.ood["train_distances"], dist) / len(self.ood["train_distances"]) * 100)
            unusual = dist > self.ood["threshold"]
        if unusual:
            warnings.append("This picture looks very different from the pictures FishCare was trained on. It may "
                            "not be a fish, or it may come from another camera or setting. Do not trust the answer.")
        elif not confident:
            warnings.append("The model is not sure about this picture. Treat the result as a weak hint.")
        status = "unusual" if unusual else ("confident" if confident else "uncertain")
        return {
            "label": best,
            "confidence": p1,
            "status": status,
            "unusual_picture": unusual,
            "unusual_percentile": percentile,
            "top": ranked,
            "all": {c: float(p) for c, p in zip(classes, proba)},
            "warnings": warnings,
            "disclaimer": DISCLAIMER,
        }


# --------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="FishCare - predict from picture(s)")
    parser.add_argument("images", nargs="+", help="path(s) of fish picture(s)")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--model", default=None)
    parser.add_argument("--info", default=None)
    parser.add_argument("--ood", default=None)
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    predictor = FishCarePredictor(args.model, args.info, args.ood)
    for path in args.images:
        print("=" * 70)
        print(f"Picture: {path}")
        try:
            res = predictor.predict(path, top=args.top)
        except Exception as exc:  # noqa: BLE001
            print(f"  ERROR: {exc}")
            continue
        print(f"Most likely: {res['label']}  ({res['confidence'] * 100:.0f}%)   [{res['status']}]")
        for k, (c, p) in enumerate(res["top"], start=1):
            print(f"  {k}. {c:<38}{p * 100:>5.0f}%")
        if res["unusual_percentile"] is not None:
            print(f"  Unusual-picture score: farther from the training pictures than "
                  f"{res['unusual_percentile']:.1f}% of them")
        for w in res["warnings"]:
            print(f"  ! {w}")
    print("=" * 70)
    print(DISCLAIMER)


if __name__ == "__main__":
    main()