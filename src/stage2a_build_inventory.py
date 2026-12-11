"""
FishCare - Stage 2a: Image Inventory + Label-Mapping Template
=============================================================

Goal of Stage 2a
----------------
Make ONE table (a CSV file) that lists EVERY usable image from your datasets,
together with the label the original dataset gave it and where it came from.
Nothing is copied or extracted yet. Your original datasets are only READ.

It also creates an editable file, config/label_mapping.csv, where YOU decide
which FishCare class each original label belongs to.

Files written (all inside the FishCare project, never inside your datasets):
    data/inventory/image_inventory.csv   one row per image
    data/inventory/inventory_meta.json   where the datasets are, counts, etc.
    config/label_mapping.csv             the mapping YOU will edit
                                         (never overwritten if it already exists)
    reports/stage2a_inventory_<time>.txt readable summary

Needs: py7zr (already installed in Stage 1b) for the MatsyaDx .7z archives.
"""

import csv
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from stage1_inspect_datasets import IMAGE_EXTS, Report, ask_for_path, normalize
from stage1b_deep_inspect import read_yaml_names

# --------------------------------------------------------------------------
# What we know from the Stage 1 / 1b reports
# (folder names are relative to the datasets folder you give the program)
# --------------------------------------------------------------------------
SOURCES = [
    {"name": "archive5_south_asia", "type": "folder_labelled",
     "path": "archive (5)/Freshwater Fish Disease Aquaculture in south asia",
     "expected": 2450},
    {"name": "yolov8_fish_disease_v1i", "type": "yolo",
     "path": "fish disease.v1i.yolov8", "expected": 9011},
    {"name": "multiclass_v1i", "type": "classes_csv",
     "path": "fishdisease.v1i.multiclass", "expected": 1067},
    {"name": "matsyadx_bd", "type": "sevenz_folder_labelled",
     "path": "MatsyaDx-BD An image dataset of freshwater fish di", "expected": 2137},
]

EXCLUDED = [
    ("archive (6)", "shrimp images, not fish"),
    ("Fish disease 9911.v1i.yolov8", "no label files at all, so no image can be given a label"),
]

FIELDS = ["image_id", "source", "original_label", "label_detail", "split_in_source",
          "location", "member", "filename", "roboflow_group", "size_bytes"]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def make_row(source, label, detail, split, location, member, filename, size):
    group = ""
    if ".rf." in filename:   # Roboflow: augmented copies share the text before '.rf.'
        group = f"{source}|{filename.split('.rf.')[0]}"
    return {"source": source, "original_label": label, "label_detail": detail,
            "split_in_source": split, "location": location, "member": member,
            "filename": filename, "roboflow_group": group, "size_bytes": size}


def is_image(name):
    return os.path.splitext(name)[1].lower() in IMAGE_EXTS


# --------------------------------------------------------------------------
# One reader per dataset "style"
# --------------------------------------------------------------------------
def rows_folder_labelled(root, src):
    """Layout:  <split>/<class folder>/<image>.  Label = the class folder."""
    base = root / src["path"]
    rows = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames.sort()
        for fn in sorted(filenames):
            if not is_image(fn):
                continue
            full = Path(dirpath) / fn
            parts = full.relative_to(base).parts
            label = parts[-2] if len(parts) >= 2 else "(no folder)"
            split = parts[0] if len(parts) >= 3 else ""
            rows.append(make_row(src["name"], label, "", split,
                                 full.relative_to(root).as_posix(), "", fn,
                                 full.stat().st_size))
    return rows, []


def rows_yolo(root, src):
    """Layout: <split>/images + <split>/labels + data.yaml (YOLO)."""
    base = root / src["path"]
    names = read_yaml_names(base / "data.yaml") if (base / "data.yaml").exists() else None
    if not names:
        raise RuntimeError("data.yaml with class names was not found")
    rows = []
    for split_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        images_dir, labels_dir = split_dir / "images", split_dir / "labels"
        if not (images_dir.is_dir() and labels_dir.is_dir()):
            continue
        for img in sorted(images_dir.iterdir()):
            if not is_image(img.name):
                continue
            label_file = labels_dir / (img.stem + ".txt")
            ids = set()
            detail = ""
            if not label_file.exists():
                label, detail = "NONE", "no label file"
            else:
                with open(label_file, "r", encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        parts = line.split()
                        if parts:
                            try:
                                ids.add(int(float(parts[0])))
                            except ValueError:
                                pass
                def nm(c):
                    return names[c] if 0 <= c < len(names) else f"class_{c}"
                if not ids:
                    label, detail = "NONE", "empty label file"
                elif len(ids) == 1:
                    label = nm(next(iter(ids)))
                else:
                    label, detail = "MULTI", "|".join(sorted(nm(c) for c in ids))
            rows.append(make_row(src["name"], label, detail, split_dir.name,
                                 img.relative_to(root).as_posix(), "", img.name,
                                 img.stat().st_size))
    return rows, []


def rows_classes_csv(root, src):
    """Layout: <split>/_classes.csv with one 0/1 column per class + images next to it."""
    base = root / src["path"]
    rows, notes = [], []
    for split_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        csv_path = split_dir / "_classes.csv"
        if not csv_path.exists():
            continue
        with open(csv_path, "r", encoding="utf-8", errors="replace", newline="") as fh:
            table = list(csv.reader(fh))
        if not table:
            continue
        classes = [h.strip() for h in table[0][1:]]
        missing = 0
        for row in table[1:]:
            if not row:
                continue
            fname = row[0].strip()
            chosen = [classes[i] for i, c in enumerate(row[1:]) if c.strip() == "1" and i < len(classes)]
            img = split_dir / fname
            if not img.exists():
                missing += 1
                continue
            if len(chosen) == 1:
                label, detail = chosen[0], ""
            elif not chosen:
                label, detail = "NONE", "no class marked"
            else:
                label, detail = "MULTI", "|".join(sorted(chosen))
            rows.append(make_row(src["name"], label, detail, split_dir.name,
                                 img.relative_to(root).as_posix(), "", fname,
                                 img.stat().st_size))
        if missing:
            notes.append(f"{split_dir.name}: {missing} images listed in the CSV were not found on disk")
    return rows, notes


def rows_sevenz(root, src):
    """Layout inside each .7z:  <disease>/<species>/<image>.  Only the file LIST is read."""
    try:
        import py7zr
    except ImportError:
        raise RuntimeError("py7zr is not installed (run: python -m pip install py7zr)")
    base = root / src["path"]
    rows = []
    for arch in sorted(base.rglob("*.7z"), key=lambda p: str(p).lower()):
        with py7zr.SevenZipFile(arch, mode="r") as z:
            infos = z.list()
        for info in infos:
            if info.is_directory:
                continue
            member = info.filename.replace("\\", "/")
            if not is_image(member):
                continue
            parts = member.split("/")
            label = parts[0] if len(parts) >= 2 else "(no folder)"
            detail = parts[1] if len(parts) >= 3 else ""
            rows.append(make_row(src["name"], label, detail, "",
                                 arch.relative_to(root).as_posix(), member, parts[-1],
                                 int(info.uncompressed or 0)))
    return rows, []


READERS = {"folder_labelled": rows_folder_labelled, "yolo": rows_yolo,
           "classes_csv": rows_classes_csv, "sevenz_folder_labelled": rows_sevenz}


# --------------------------------------------------------------------------
# Suggested mapping (only for obvious name matches - YOU make the final call)
# --------------------------------------------------------------------------
def suggest(label):
    n = normalize(label)
    if n.startswith("multi") or n.startswith("none"):
        return "EXCLUDE", "image has no single clear label"
    if n in {"healthy", "healthyfish"}:
        return "Healthy", "same name"
    if "bacterialred" in n:
        return "Bacterial Red Disease", "same name"
    if "bacterialgill" in n:
        return "Bacterial Gill Disease", "same name"
    if "epizooticulcerative" in n or n == "eus":
        return "EUS (Epizootic Ulcerative Syndrome)", "same name"
    if "aeromoniasis" in n:
        return "Aeromoniasis", "same name"
    if "saprolegniasis" in n:
        return "Fungal Disease (Saprolegniasis)", "same name"
    if n.startswith("parasitic"):
        return "Parasitic Disease", "same name"
    if "whitetail" in n:
        return "Viral White Tail Disease", "same name"
    return "", "REVIEW: not an obvious match - you decide (or write EXCLUDE)"


# --------------------------------------------------------------------------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    root = ask_for_path(sys.argv[1] if len(sys.argv) > 1 else None)
    if not root.exists() or not root.is_dir():
        print(f"\nERROR: '{root}' is not an existing folder.")
        sys.exit(1)
    root = root.resolve()

    project_root = Path(__file__).resolve().parent.parent
    inventory_dir = project_root / "data" / "inventory"
    config_dir = project_root / "config"
    reports_dir = project_root / "reports"
    try:
        project_root.relative_to(root)
        print("\nERROR: the FishCare project is inside your datasets folder. Move it outside first.")
        sys.exit(1)
    except ValueError:
        pass

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 2a - IMAGE INVENTORY")
    out(f"Created on     : {started:%Y-%m-%d %H:%M:%S}")
    out(f"Datasets folder: {root}")
    out("Mode           : originals are only READ (nothing extracted, copied or changed)")

    all_rows, problems, source_counts = [], [], {}
    for src in SOURCES:
        src_dir = root / src["path"]
        if not src_dir.is_dir():
            problems.append(f"Source '{src['name']}': folder not found -> {src['path']}")
            continue
        print(f"Reading {src['name']} ...")
        try:
            rows, notes = READERS[src["type"]](root, src)
        except Exception as exc:  # noqa: BLE001
            problems.append(f"Source '{src['name']}': {exc}")
            continue
        problems.extend(f"Source '{src['name']}': {n}" for n in notes)
        source_counts[src["name"]] = len(rows)
        all_rows.extend(rows)

    for i, row in enumerate(all_rows, start=1):
        row["image_id"] = f"img_{i:06d}"

    # ---- report ---------------------------------------------------------
    out.heading("1. SOURCES READ", "-")
    for src in SOURCES:
        if src["name"] in source_counts:
            got, exp = source_counts[src["name"]], src["expected"]
            status = "matches Stage 1/1b" if got == exp else f"DIFFERENT (Stage 1/1b saw {exp})"
            out(f"  {got:>6}  {src['name']}   [{status}]")
        else:
            out(f"  {'-':>6}  {src['name']}   [NOT READ - see problems]")
    out(f"  {len(all_rows):>6}  TOTAL images in the inventory")

    out.heading("2. SOURCES LEFT OUT ON PURPOSE", "-")
    for name, why in EXCLUDED:
        out(f"  {name}: {why}")

    if problems:
        out.heading("3. PROBLEMS", "-")
        for p in problems:
            out(f"  * {p}")

    out.heading("4. LABELS FOUND PER SOURCE", "-")
    label_counts = Counter((r["source"], r["original_label"]) for r in all_rows)
    current = None
    for (source, label), n in sorted(label_counts.items(), key=lambda kv: (kv[0][0], kv[0][1].lower())):
        if source != current:
            out("")
            out(f"[{source}]")
            current = source
        out(f"  {n:>6}  {label}")

    out.heading("5. POSSIBLE AUGMENTED COPIES (Roboflow-style names)", "-")
    groups_by_source = defaultdict(list)
    for r in all_rows:
        if r["roboflow_group"]:
            groups_by_source[r["source"]].append(r["roboflow_group"])
    if groups_by_source:
        for source, groups in groups_by_source.items():
            out(f"  {source}: {len(groups)} images belong to {len(set(groups))} groups")
        out("  (images in one group are copies of one photo; Stage 2c keeps each group together)")
    else:
        out("  none found")

    # ---- write files -----------------------------------------------------
    inventory_dir.mkdir(parents=True, exist_ok=True)
    config_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    with open(inventory_dir / "image_inventory.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)

    (inventory_dir / "inventory_meta.json").write_text(json.dumps({
        "datasets_root": str(root),
        "created": started.isoformat(),
        "sources": {k: v for k, v in source_counts.items()},
        "excluded": EXCLUDED,
        "problems": problems,
    }, indent=2), encoding="utf-8")

    mapping_path = config_dir / "label_mapping.csv"
    if mapping_path.exists():
        mapping_path = config_dir / "label_mapping.NEW.csv"
        out("")
        out("NOTE: config/label_mapping.csv already exists, so it was NOT touched.")
        out("      A fresh template was written to config/label_mapping.NEW.csv instead.")
    with open(mapping_path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow(["source", "original_label", "image_count", "fishcare_class", "note"])
        for (source, label), n in sorted(label_counts.items(), key=lambda kv: (kv[0][0], kv[0][1].lower())):
            cls, note = suggest(label)
            writer.writerow([source, label, n, cls, note])

    stamp = started.strftime("%Y%m%d_%H%M%S")
    report_path = reports_dir / f"stage2a_inventory_{stamp}.txt"
    report_path.write_text("\n".join(out.lines), encoding="utf-8")

    print("\nDone. Files written:")
    print(f"  {inventory_dir / 'image_inventory.csv'}")
    print(f"  {inventory_dir / 'inventory_meta.json'}")
    print(f"  {mapping_path}")
    print(f"  {report_path}")


if __name__ == "__main__":
    main()