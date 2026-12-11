"""
FishCare - Stage 2a helper: look at sample images before deciding the mapping
=============================================================================

Some original labels (for example 'branchitis' or 'object') cannot be understood
from their names alone. This program copies a few RANDOM sample images for every
label whose 'fishcare_class' is still empty in config/label_mapping.csv into
FishCare/data/preview/, and builds a web page (preview.html) so you can look at
them all in your browser.

* Originals are only READ. The copies go into the FishCare project folder.
* The same random seed is used each time, so you get the same samples again.
* Labels stored inside .7z archives are skipped (they have clear names).
"""

import csv
import html
import json
import random
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

SAMPLES_PER_LABEL = 16
SEED = 42


def safe_name(text):
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_") or "label"


def main():
    project_root = Path(__file__).resolve().parent.parent
    mapping_path = project_root / "config" / "label_mapping.csv"
    inventory_path = project_root / "data" / "inventory" / "image_inventory.csv"
    meta_path = project_root / "data" / "inventory" / "inventory_meta.json"
    preview_dir = project_root / "data" / "preview"

    for p in (mapping_path, inventory_path, meta_path):
        if not p.exists():
            print(f"ERROR: {p} not found. Run stage2a_build_inventory.py first.")
            sys.exit(1)

    datasets_root = Path(json.loads(meta_path.read_text(encoding="utf-8"))["datasets_root"])

    # 1. Which labels still need a decision?
    with open(mapping_path, newline="", encoding="utf-8-sig") as fh:
        todo = {(r["source"], r["original_label"]): int(r["image_count"])
                for r in csv.DictReader(fh) if not r["fishcare_class"].strip()}
    if not todo:
        print("Every label already has a fishcare_class. Nothing to preview.")
        return

    # 2. Collect candidate images (plain files only, not inside .7z)
    candidates = defaultdict(list)
    with open(inventory_path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            key = (row["source"], row["original_label"])
            if key in todo and not row["member"]:
                candidates[key].append(row["location"])

    # 3. Copy samples + write the web page
    rng = random.Random(SEED)
    preview_dir.mkdir(parents=True, exist_ok=True)
    page = ["<html><head><meta charset='utf-8'><title>FishCare label preview</title>",
            "<style>body{font-family:sans-serif} img{height:170px;margin:3px;border:1px solid #888}"
            "</style></head><body><h1>FishCare - sample images per label</h1>"]
    for key in sorted(todo, key=lambda k: (k[0], k[1].lower())):
        source, label = key
        files = sorted(candidates.get(key, []))
        if not files:
            print(f"(skipped, no plain image files: {source} / {label})")
            continue
        chosen = rng.sample(files, min(SAMPLES_PER_LABEL, len(files)))
        sub = f"{safe_name(source)}__{safe_name(label)}"
        (preview_dir / sub).mkdir(exist_ok=True)
        page.append(f"<h2>{html.escape(label)} &nbsp;<small>({html.escape(source)}, "
                    f"{todo[key]} images in total)</small></h2>")
        for i, rel in enumerate(chosen, start=1):
            src_file = datasets_root / rel
            dest_name = f"{i:02d}_{Path(rel).name}"
            try:
                shutil.copy2(src_file, preview_dir / sub / dest_name)
            except OSError as exc:
                print(f"could not copy {src_file}: {exc}")
                continue
            page.append(f"<img src='{quote(sub)}/{quote(dest_name)}' title='{html.escape(dest_name)}'>")
        print(f"{source} / {label}: {len(chosen)} samples")
    page.append("</body></html>")
    (preview_dir / "preview.html").write_text("\n".join(page), encoding="utf-8")

    print("\nDone. Open this file in your browser (double-click it in File Explorer):")
    print(f"  {preview_dir / 'preview.html'}")


if __name__ == "__main__":
    main()