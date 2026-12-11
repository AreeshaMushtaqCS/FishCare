"""
FishCare - Stage 1b: Deeper (still READ-ONLY) inspection
========================================================

Stage 1 told us WHAT is in the folders. Stage 1b answers the questions that
Stage 1 could not:

  A. YOLO datasets (data.yaml + images/ + labels/):
       how many images contain each class? any images without labels?
       are there probably-augmented copies of the same source image?
  B. "Multiclass" datasets that use a _classes.csv file:
       how many images per class column?
  C. .7z archives (Stage 1 could not look inside them):
       what is inside, how many images, which folders?

Nothing is renamed, moved, deleted or extracted. We only read file lists and
small text files, and write our own report into FishCare/reports/.

Needs ONE package for part C:   py7zr      (pip install py7zr)
Parts A and B work without it.
"""

import ast
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

# Re-use the helpers we already wrote in Stage 1 (same folder: src/)
from stage1_inspect_datasets import (
    IMAGE_EXTS,
    Report,
    analyse,
    ask_for_path,
    human_size,
    print_folder_table,
    print_tree,
)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def roboflow_stats(image_names):
    """
    Roboflow exports name files like  'photo_jpg.rf.<hash>.jpg'.
    Augmented copies of ONE source photo share the part before '.rf.'.
    Returns (how many names contain '.rf.', how many different source names).
    """
    prefixes = [n.split(".rf.")[0] for n in image_names if ".rf." in n]
    return len(prefixes), len(set(prefixes))


def read_yaml_names(yaml_path):
    """Very small YAML reader: only extracts the class 'names' list."""
    try:
        lines = yaml_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for i, line in enumerate(lines):
        if not line.strip().startswith("names:"):
            continue
        rest = line.split(":", 1)[1].strip()
        try:
            if rest.startswith("["):
                return [str(x) for x in ast.literal_eval(rest)]
            if rest.startswith("{"):
                d = ast.literal_eval(rest)
                return [str(d[k]) for k in sorted(d)]
        except (ValueError, SyntaxError):
            return None
        names, indexed = [], {}
        for nxt in lines[i + 1:]:
            s = nxt.strip()
            if not s:
                continue
            if s.startswith("- "):
                names.append(s[2:].strip().strip("'\""))
            elif re.match(r"^\d+\s*:", s):
                k, v = s.split(":", 1)
                indexed[int(k)] = v.strip().strip("'\"")
            else:
                break
        if indexed:
            return [indexed[k] for k in sorted(indexed)]
        return names or None
    return None


def find_yaml_above(folder, root):
    """Look for data.yaml in this folder or its parents (but not above root)."""
    cur = folder
    while True:
        cand = cur / "data.yaml"
        if cand.exists():
            return cand
        if cur == root or cur.parent == cur:
            return None
        cur = cur.parent


# --------------------------------------------------------------------------
# Part A - YOLO label counting
# --------------------------------------------------------------------------
def inspect_yolo(out, root, results):
    out.heading("A. YOLO DATASETS (images + labels folders)", "=")
    found_any = False
    for dirpath, dirnames, _files in os.walk(root):
        if "labels" not in [d.lower() for d in dirnames]:
            continue
        labels_dir = Path(dirpath) / next(d for d in dirnames if d.lower() == "labels")
        images_dir = None
        for d in dirnames:
            if d.lower() == "images":
                images_dir = Path(dirpath) / d
        if images_dir is None:
            continue
        found_any = True
        split_dir = Path(dirpath)
        rel_name = split_dir.relative_to(root).as_posix()

        yaml_path = find_yaml_above(split_dir, root)
        names = read_yaml_names(yaml_path) if yaml_path else None

        image_files = [f.name for f in images_dir.iterdir()
                       if f.suffix.lower() in IMAGE_EXTS]
        image_stems = {Path(n).stem for n in image_files}
        label_files = [f for f in labels_dir.iterdir() if f.suffix.lower() == ".txt"]
        label_stems = {f.stem for f in label_files}

        images_per_class = Counter()
        boxes_per_class = Counter()
        empty_labels = 0
        one_class_images = 0
        multi_class_images = 0
        bad_lines = 0
        for lf in label_files:
            ids_here = set()
            try:
                with open(lf, "r", encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        parts = line.split()
                        if not parts:
                            continue
                        try:
                            cid = int(float(parts[0]))
                        except ValueError:
                            bad_lines += 1
                            continue
                        ids_here.add(cid)
                        boxes_per_class[cid] += 1
            except OSError:
                continue
            if not ids_here:
                empty_labels += 1
            elif len(ids_here) == 1:
                one_class_images += 1
            else:
                multi_class_images += 1
            for cid in ids_here:
                images_per_class[cid] += 1

        n_rf, n_unique = roboflow_stats(image_files)

        out.heading(f"YOLO split: {rel_name}", "-")
        out(f"data.yaml used           : {yaml_path.relative_to(root).as_posix() if yaml_path else 'NOT FOUND'}")
        out(f"Images                   : {len(image_files)}")
        out(f"Label files (.txt)       : {len(label_files)}")
        out(f"Images with no label file: {len(image_stems - label_stems)}")
        out(f"Label files with no image: {len(label_stems - image_stems)}")
        out(f"Empty label files        : {empty_labels}  (image has no annotated object)")
        out(f"Images with 1 class only : {one_class_images}")
        out(f"Images with 2+ classes   : {multi_class_images}  (several objects of different classes)")
        if bad_lines:
            out(f"Unreadable label lines   : {bad_lines}")
        out("")
        out(f"{'id':>4}  {'class name':<28}{'images containing it':>22}{'boxes':>9}")
        all_ids = sorted(set(images_per_class) | set(boxes_per_class))
        for cid in all_ids:
            nm = names[cid] if names and 0 <= cid < len(names) else "(not in data.yaml)"
            out(f"{cid:>4}  {nm:<28}{images_per_class[cid]:>22}{boxes_per_class[cid]:>9}")
        if names:
            unused = [f"{i}:{n}" for i, n in enumerate(names) if i not in all_ids]
            if unused:
                out(f"Classes in data.yaml that never appear here: {', '.join(unused)}")
        out("")
        if n_rf:
            out(f"Roboflow-style names     : {n_rf} images, but only {n_unique} different source names.")
            if n_rf > n_unique:
                out(f"  -> about {n_rf - n_unique} images look like augmented COPIES of other images.")
                out("     Copies of one photo must never be split across train and test (data leakage).")
        results.append({
            "type": "yolo", "split_folder": rel_name,
            "yaml": yaml_path.relative_to(root).as_posix() if yaml_path else None,
            "images": len(image_files), "label_files": len(label_files),
            "images_without_label": len(image_stems - label_stems),
            "empty_labels": empty_labels, "single_class_images": one_class_images,
            "multi_class_images": multi_class_images,
            "classes": {str(c): {"name": (names[c] if names and 0 <= c < len(names) else None),
                                 "images": images_per_class[c], "boxes": boxes_per_class[c]}
                        for c in all_ids},
            "roboflow_named_images": n_rf, "roboflow_unique_sources": n_unique,
        })
    if not found_any:
        out("  (no folder with both 'images' and 'labels' subfolders found)")


# --------------------------------------------------------------------------
# Part B - _classes.csv (multiclass) datasets
# --------------------------------------------------------------------------
def inspect_class_csvs(out, root, results):
    out.heading("B. '_classes.csv' DATASETS", "=")
    found_any = False
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            if fn.lower() != "_classes.csv":
                continue
            found_any = True
            path = Path(dirpath) / fn
            rel = path.relative_to(root).as_posix()
            with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
                rows = list(csv.reader(fh))
            if not rows:
                out(f"{rel}: empty file")
                continue
            header = [h.strip() for h in rows[0]]
            classes = header[1:]
            counts = Counter()
            zero_rows = multi_rows = 0
            names = []
            for row in rows[1:]:
                if not row:
                    continue
                names.append(row[0].strip())
                flags = [c.strip() == "1" for c in row[1:]]
                for name, flag in zip(classes, flags):
                    if flag:
                        counts[name] += 1
                if sum(flags) == 0:
                    zero_rows += 1
                elif sum(flags) > 1:
                    multi_rows += 1
            n_rf, n_unique = roboflow_stats(names)
            out.heading(f"CSV: {rel}", "-")
            out(f"Images listed            : {len(names)}")
            out(f"Images with no class set : {zero_rows}")
            out(f"Images with 2+ classes   : {multi_rows}")
            out("")
            for c in classes:
                out(f"  {counts[c]:>6}  {c}")
            if n_rf:
                out("")
                out(f"Roboflow-style names     : {n_rf} images, only {n_unique} different source names.")
                if n_rf > n_unique:
                    out(f"  -> about {n_rf - n_unique} images look like augmented COPIES of other images.")
            results.append({"type": "classes_csv", "file": rel, "images": len(names),
                            "no_class": zero_rows, "multi_class": multi_rows,
                            "per_class": dict(counts),
                            "roboflow_named_images": n_rf, "roboflow_unique_sources": n_unique})
    if not found_any:
        out("  (no _classes.csv files found)")


# --------------------------------------------------------------------------
# Part C - .7z archives (list only, never extract)
# --------------------------------------------------------------------------
def inspect_7z(out, root, results):
    out.heading("C. .7z ARCHIVES (file list only, nothing extracted)", "=")
    archives = []
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            if fn.lower().endswith(".7z"):
                archives.append(Path(dirpath) / fn)
    if not archives:
        out("  (no .7z archives found)")
        return
    try:
        import py7zr
    except ImportError:
        out("  The package 'py7zr' is not installed, so .7z files cannot be listed.")
        out("  Install it in the PyCharm Terminal:   pip install py7zr   then run again.")
        for a in archives:
            out(f"  skipped: {a.relative_to(root).as_posix()}  ({human_size(a.stat().st_size)})")
        return

    for arch in sorted(archives, key=lambda p: str(p).lower()):
        rel = arch.relative_to(root).as_posix()
        out.heading(f"7Z: {rel}", "-")
        out(f"Size on disk       : {human_size(arch.stat().st_size)}")
        try:
            with py7zr.SevenZipFile(arch, mode="r") as z:
                infos = z.list()
            entries = [(i.filename.replace("\\", "/"), int(i.uncompressed or 0))
                       for i in infos if not i.is_directory]
        except Exception as exc:  # noqa: BLE001 - report, don't crash
            out(f"PROBLEM: could not read this archive: {exc}")
            results.append({"type": "7z", "file": rel, "error": str(exc)})
            continue
        info = analyse(entries)
        out(f"Total files        : {info['total_files']}")
        out(f"Images             : {info['images']}  ({human_size(info['image_bytes'])} uncompressed)")
        if info["image_exts"]:
            out("Image types        : " + ", ".join(f"{e}: {n}" for e, n in info["image_exts"].most_common()))
        if info["splits"]:
            out(f"Splits detected    : {', '.join(sorted(info['splits']))}")
        out(f"YOLO label files   : {info['yolo_label_files']}")
        if info["metadata"]:
            out("Metadata files:")
            for m, size in sorted(info["metadata"])[:15]:
                out(f"  {human_size(size):>9}  {m}")
        if info["other_exts"]:
            out("Other file types: " + ", ".join(f"{e}: {n}" for e, n in info["other_exts"].most_common(10)))
        out("")
        out("Folder structure (images counted per folder):")
        print_tree(out, info)
        out("")
        out("Folders that directly contain images:")
        print_folder_table(out, info)
        n_rf, n_unique = roboflow_stats([e[0].split("/")[-1] for e in entries
                                         if os.path.splitext(e[0])[1].lower() in IMAGE_EXTS])
        if n_rf:
            out(f"\nRoboflow-style names: {n_rf} images, {n_unique} different source names.")
        results.append({"type": "7z", "file": rel, "images": info["images"],
                        "total_files": info["total_files"],
                        "folders_with_images": {"/".join(k) if k else "(top level)": v
                                                for k, v in info["folder_images"].items()}})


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
    reports_dir = project_root / "reports"
    try:
        reports_dir.resolve().relative_to(root)
        print("\nERROR: the FishCare project folder is inside the folder you asked me to scan.")
        sys.exit(1)
    except ValueError:
        pass

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 1b - DEEP INSPECTION REPORT")
    out(f"Created on     : {started:%Y-%m-%d %H:%M:%S}")
    out(f"Folder scanned : {root}")
    out("Mode           : READ-ONLY (nothing is renamed, moved, deleted or extracted)")

    results = []
    inspect_yolo(out, root, results)
    inspect_class_csvs(out, root, results)
    inspect_7z(out, root, results)

    reports_dir.mkdir(parents=True, exist_ok=True)
    stamp = started.strftime("%Y%m%d_%H%M%S")
    txt_path = reports_dir / f"stage1b_deep_inspection_{stamp}.txt"
    json_path = reports_dir / f"stage1b_deep_inspection_{stamp}.json"
    txt_path.write_text("\n".join(out.lines), encoding="utf-8")
    json_path.write_text(json.dumps({"scanned_folder": str(root),
                                     "created": started.isoformat(),
                                     "results": results}, indent=2), encoding="utf-8")
    print("\nDone. Reports saved to:")
    print(f"  {txt_path}")
    print(f"  {json_path}")


if __name__ == "__main__":
    main()