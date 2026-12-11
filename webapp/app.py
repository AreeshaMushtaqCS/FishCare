"""
FishCare web app (Flask)
========================

Serves your FishCare design and connects it to the trained model.

Run (PyCharm: right-click this file > Run, or in the Terminal from the FishCare folder):
    python webapp/app.py
Then open  http://127.0.0.1:5000  in your browser.

What it does
------------
  GET  /                      the FishCare interface (templates/index.html)
  POST /api/predict           upload a picture, get the model's closest matches
  GET  /api/history           the saved scans (newest first)
  DELETE /api/history/<id>    delete a scan and its stored picture
  GET  /scan-image/<id>       the stored (reduced-size) picture of a scan
  GET  /healthz               is the model loaded?

Where things are stored (folder webapp/instance, created automatically):
  scans.db        SQLite database with one row per scan
  scans/*.jpg     reduced-size copies of the scanned pictures (longest side 640 px)

The trained model is NOT in this folder. It is read from the FishCare project:
  models/fishcare_final.joblib, models/fishcare_final_info.json, models/fishcare_ood.joblib
and the measuring code from src/fishcare_predict.py.
"""

import io
import json
import re
import sqlite3
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, abort, g, jsonify, render_template, request, send_from_directory
from PIL import Image, ImageOps

WEBAPP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = WEBAPP_DIR.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
THUMB_SIDE = 640
HISTORY_LIMIT = 60
Image.MAX_IMAGE_PIXELS = 60_000_000          # refuse "decompression bomb" pictures

app = Flask(__name__, instance_path=str(WEBAPP_DIR / "instance"))
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES + 512 * 1024   # a little room for the form envelope
INSTANCE = Path(app.instance_path)
SCAN_DIR = INSTANCE / "scans"
DB_PATH = INSTANCE / "scans.db"
SCAN_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------
# Model (loaded once)
# --------------------------------------------------------------------------
PREDICTOR = None
MODEL_ERROR = None
MODEL_INFO = {}
_predict_lock = threading.Lock()


def load_model():
    global PREDICTOR, MODEL_ERROR, MODEL_INFO
    try:
        from fishcare_predict import FishCarePredictor
        models = PROJECT_DIR / "models"
        PREDICTOR = FishCarePredictor(models / "fishcare_final.joblib", models / "fishcare_final_info.json")
        MODEL_INFO = PREDICTOR.info
        MODEL_ERROR = None
    except Exception as exc:  # noqa: BLE001 - the page must still open without a model
        PREDICTOR, MODEL_INFO = None, {}
        MODEL_ERROR = f"{type(exc).__name__}: {exc}"


load_model()

DATA_DIR = WEBAPP_DIR / "data"
CONDITIONS = json.loads((DATA_DIR / "conditions.json").read_text(encoding="utf-8"))
SUMMARY = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Database
# --------------------------------------------------------------------------
def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                original_name TEXT,
                thumb TEXT NOT NULL,
                label TEXT NOT NULL,
                confidence REAL NOT NULL,
                status TEXT NOT NULL,
                unusual_percentile REAL,
                top_json TEXT NOT NULL,
                warnings_json TEXT NOT NULL
            )""")


init_db()


def row_to_dict(row):
    return {
        "id": row["id"], "created_at": row["created_at"], "original_name": row["original_name"],
        "label": row["label"], "confidence": row["confidence"], "status": row["status"],
        "unusual_percentile": row["unusual_percentile"],
        "top": json.loads(row["top_json"]), "warnings": json.loads(row["warnings_json"]),
    }


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def clean_display_name(name):
    """The file name is only shown to the user. It is never used as a path."""
    name = (name or "picture").replace("\\", "/").split("/")[-1]
    name = re.sub(r"[^\w .()\-]", "", name, flags=re.UNICODE).strip()
    return name[:80] or "picture"


def json_error(message, status):
    return jsonify({"error": message}), status


@app.errorhandler(413)
def too_large(_e):
    return json_error("That image is larger than 10 MB. Choose a smaller photo.", 413)


@app.errorhandler(404)
def not_found(_e):
    if request.path.startswith("/api/"):
        return json_error("Not found.", 404)
    return "Page not found.", 404


# --------------------------------------------------------------------------
# Pages and API
# --------------------------------------------------------------------------
@app.get("/")
def index():
    classes = MODEL_INFO.get("classes") or [c["key"] for c in CONDITIONS if c["trained"]]
    max_groups = max((c["stats"]["groups"] for c in CONDITIONS if c["stats"]), default=1)
    return render_template(
        "index.html", conditions=CONDITIONS, summary=SUMMARY, info=MODEL_INFO,
        model_ready=PREDICTOR is not None, n_classes=len(classes), max_groups=max_groups)


@app.get("/healthz")
def healthz():
    return jsonify({"model_loaded": PREDICTOR is not None, "error": MODEL_ERROR,
                    "classes": MODEL_INFO.get("classes", [])})


@app.post("/api/predict")
def api_predict():
    if PREDICTOR is None:
        return json_error("The prediction model was not found. Run stage6a_finalize_model.py first.", 503)
    upload = request.files.get("image")
    if upload is None or not upload.filename:
        return json_error("No picture was received.", 400)
    data = upload.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        return json_error("That image is larger than 10 MB. Choose a smaller photo.", 413)
    if not data:
        return json_error("The uploaded file is empty.", 400)

    # is it really a JPG / PNG / WEBP picture?
    try:
        with Image.open(io.BytesIO(data)) as probe:
            fmt = probe.format
            probe.verify()
    except Exception:  # noqa: BLE001
        return json_error("That file could not be read as a picture. Choose a JPG, PNG or WEBP image.", 400)
    if fmt not in ALLOWED_FORMATS:
        return json_error("That file type isn't supported. Choose a JPG, PNG or WEBP image.", 415)

    try:
        with _predict_lock:
            result = PREDICTOR.predict(data, top=3)
    except Exception:  # noqa: BLE001
        return json_error("The picture could not be analysed. Try a different image.", 422)

    # reduced-size copy for the history (the original upload is not kept)
    thumb_name = f"{uuid.uuid4().hex}.jpg"
    try:
        with Image.open(io.BytesIO(data)) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((THUMB_SIDE, THUMB_SIDE))
            im.save(SCAN_DIR / thumb_name, "JPEG", quality=85)
    except Exception:  # noqa: BLE001
        return json_error("The picture could not be stored. Try a different image.", 422)

    top = [{"label": c, "score": p} for c, p in result["top"]]
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cur = db().execute(
        "INSERT INTO scans (created_at, original_name, thumb, label, confidence, status, unusual_percentile,"
        " top_json, warnings_json) VALUES (?,?,?,?,?,?,?,?,?)",
        (created, clean_display_name(upload.filename), thumb_name, result["label"], result["confidence"],
         result["status"], result["unusual_percentile"], json.dumps(top), json.dumps(result["warnings"])))
    db().commit()

    return jsonify({
        "id": cur.lastrowid, "created_at": created, "label": result["label"],
        "confidence": result["confidence"], "status": result["status"], "top": top,
        "warnings": result["warnings"], "unusual_percentile": result["unusual_percentile"],
        "disclaimer": result["disclaimer"],
    })


@app.get("/api/history")
def api_history():
    rows = db().execute("SELECT * FROM scans ORDER BY id DESC LIMIT ?", (HISTORY_LIMIT,)).fetchall()
    return jsonify({"scans": [row_to_dict(r) for r in rows]})


@app.get("/scan-image/<int:scan_id>")
def scan_image(scan_id):
    row = db().execute("SELECT thumb FROM scans WHERE id = ?", (scan_id,)).fetchone()
    if row is None:
        abort(404)
    return send_from_directory(SCAN_DIR, row["thumb"], mimetype="image/jpeg", max_age=3600)


@app.delete("/api/history/<int:scan_id>")
def delete_scan(scan_id):
    row = db().execute("SELECT thumb FROM scans WHERE id = ?", (scan_id,)).fetchone()
    if row is None:
        return json_error("That record does not exist.", 404)
    (SCAN_DIR / row["thumb"]).unlink(missing_ok=True)
    db().execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    db().commit()
    return jsonify({"deleted": scan_id})


if __name__ == "__main__":
    if PREDICTOR is None:
        print("\nWARNING: the model could not be loaded:", MODEL_ERROR)
        print("The app will open, but the scanner stays disabled. Run src/stage6a_finalize_model.py first.\n")
    # debug=False: the debugger lets anyone who can reach the page run code
    app.run(host="127.0.0.1", port=5000, debug=False)
