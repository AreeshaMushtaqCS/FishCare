"""
FishCare - Stage 1: Dataset Inspection
======================================

What this program does
----------------------
It looks inside the folder where you downloaded your datasets and tells you:
  * how many images are in every folder and every ZIP file,
  * what the folder structure looks like (so we can see class names),
  * which train / validation / test splits exist,
  * which annotation / metadata files exist (CSV, YAML, JSON, TXT, XML),
  * which downloads are incomplete (.crdownload etc.),
  * hints about ZIP files that might be copies of already-extracted folders.

It is READ-ONLY:
  * it never renames, moves, deletes, edits or extracts your files,
  * ZIP files are only "peeked into" (their file list is read in memory),
  * the only thing it writes is its own report, inside FishCare/reports/.

It uses only Python's standard library, so there is nothing to install.

How to run: see the instructions in the chat (PyCharm: right-click > Run).
"""

import argparse
import json
import os
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

# --------------------------------------------------------------------------
# Settings (you can change these later if you want)
# --------------------------------------------------------------------------
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff", ".webp"}
METADATA_EXTS = {".csv", ".tsv", ".yaml", ".yml", ".json", ".txt", ".xml", ".md"}
PREVIEWABLE_EXTS = {".yaml", ".yml", ".csv", ".tsv"}   # small files we peek into
INCOMPLETE_EXTS = {".crdownload", ".part", ".partial", ".tmp", ".download"}
OTHER_ARCHIVE_EXTS = {".rar", ".7z", ".tar", ".gz", ".tgz", ".bz2", ".xz"}

# Folder names that usually mean "this is a data split"
SPLIT_NAMES = {
    "train": "train", "training": "train",
    "val": "validation", "valid": "validation", "validation": "validation",
    "test": "test", "testing": "test",
}

PREVIEW_BYTES = 4096        # how many bytes we read from a metadata file
PREVIEW_LINES = 12          # how many lines of it we show
MAX_PREVIEWS_PER_SOURCE = 5
MAX_TREE_DEPTH = 5
MAX_TREE_CHILDREN = 15
MAX_FOLDER_TABLE_ROWS = 60


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def human_size(num_bytes):
    """Turn 1536000 into '1.5 MB'."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def normalize(name):
    """Lower-case and keep only letters/digits, used to compare names."""
    return "".join(ch for ch in name.lower() if ch.isalnum())


class Report:
    """Prints every line on screen AND remembers it so we can save it."""

    def __init__(self):
        self.lines = []

    def __call__(self, text=""):
        print(text)
        self.lines.append(text)

    def heading(self, title, char="="):
        self("")
        self(char * 78)
        self(title)
        self(char * 78)


# --------------------------------------------------------------------------
# Core analysis: works on a plain list of (relative_path, size_in_bytes).
# The same function is used for real folders AND for ZIP contents.
# --------------------------------------------------------------------------
def analyse(entries):
    info = {
        "total_files": 0,
        "images": 0,
        "image_bytes": 0,
        "image_exts": Counter(),
        "folder_images": Counter(),      # folder tuple -> images directly inside
        "split_images": Counter(),       # 'train'/'validation'/'test' -> images
        "metadata": [],                  # (relative_path, size)
        "yolo_label_files": 0,           # .txt files inside a 'labels' folder
        "incomplete": [],                # (relative_path, size)
        "zips": [],                      # ZIP files found inside this source
        "other_archives": [],
        "other_exts": Counter(),
        "splits": set(),
        "dirs": set(),
    }
    for rel, size in entries:
        parts = rel.split("/")
        name, folders = parts[-1], tuple(parts[:-1])
        ext = os.path.splitext(name)[1].lower()
        info["total_files"] += 1

        for i in range(len(folders)):
            info["dirs"].add(folders[: i + 1])

        split_here = None
        for f in folders:
            if f.lower() in SPLIT_NAMES:
                split_here = SPLIT_NAMES[f.lower()]
                info["splits"].add(split_here)
                break

        if ext in IMAGE_EXTS:
            info["images"] += 1
            info["image_bytes"] += size
            info["image_exts"][ext] += 1
            info["folder_images"][folders] += 1
            if split_here:
                info["split_images"][split_here] += 1
        elif ext in INCOMPLETE_EXTS:
            info["incomplete"].append((rel, size))
        elif ext == ".zip":
            info["zips"].append((rel, size))
        elif ext in OTHER_ARCHIVE_EXTS:
            info["other_archives"].append((rel, size))
        elif ext == ".txt" and folders and folders[-1].lower() == "labels":
            info["yolo_label_files"] += 1
        elif ext in METADATA_EXTS:
            info["metadata"].append((rel, size))
        else:
            info["other_exts"][ext if ext else "(no extension)"] += 1
    return info


def recursive_counts(info):
    """For every folder: images inside it including all its subfolders."""
    rec = Counter()
    for folder, n in info["folder_images"].items():
        for i in range(len(folder) + 1):
            rec[folder[:i]] += n
    return rec


def print_tree(out, info):
    rec = recursive_counts(info)
    children = defaultdict(list)
    for d in info["dirs"]:
        children[d[:-1]].append(d)

    if not info["dirs"]:
        out("  (no subfolders)")
        return

    def walk(folder, prefix, depth):
        kids = sorted(children.get(folder, []), key=lambda k: k[-1].lower())
        if depth >= MAX_TREE_DEPTH:
            if kids:
                out(f"{prefix}+-- ... ({len(kids)} deeper folders not shown)")
            return
        for kid in kids[:MAX_TREE_CHILDREN]:
            total = rec.get(kid, 0)
            direct = info["folder_images"].get(kid, 0)
            label = f"{kid[-1]}/   [{total} images"
            if direct and direct != total:
                label += f", {direct} directly inside"
            label += "]"
            out(f"{prefix}+-- {label}")
            walk(kid, prefix + "|   ", depth + 1)
        if len(kids) > MAX_TREE_CHILDREN:
            out(f"{prefix}+-- ... and {len(kids) - MAX_TREE_CHILDREN} more folders")

    walk((), "  ", 0)


def print_folder_table(out, info):
    rows = sorted(info["folder_images"].items(), key=lambda kv: "/".join(kv[0]).lower())
    if not rows:
        out("  (no folder directly contains images)")
        return
    for folder, n in rows[:MAX_FOLDER_TABLE_ROWS]:
        shown = "/".join(folder) if folder else "(top level)"
        out(f"  {n:>7}  {shown}")
    if len(rows) > MAX_FOLDER_TABLE_ROWS:
        out(f"  ... and {len(rows) - MAX_FOLDER_TABLE_ROWS} more folders with images")


def print_previews(out, info, read_head):
    """Show the first lines of a few small YAML/CSV files (read-only)."""
    candidates = [m for m in info["metadata"]
                  if os.path.splitext(m[0])[1].lower() in PREVIEWABLE_EXTS]
    # YAML first (it often lists the class names), then CSV
    candidates.sort(key=lambda m: (os.path.splitext(m[0])[1].lower() not in {".yaml", ".yml"}, m[0]))
    for rel, _size in candidates[:MAX_PREVIEWS_PER_SOURCE]:
        out(f"  --- first lines of: {rel}")
        try:
            raw = read_head(rel)
            text = raw.decode("utf-8", errors="replace")
            for line in text.splitlines()[:PREVIEW_LINES]:
                out(f"      {line[:150]}")
        except Exception as exc:  # noqa: BLE001 - we only report, never crash
            out(f"      (could not read preview: {exc})")
    if len(candidates) > MAX_PREVIEWS_PER_SOURCE:
        out(f"  ... {len(candidates) - MAX_PREVIEWS_PER_SOURCE} more YAML/CSV files not previewed")


def report_source(out, title, info, read_head, extra_lines=()):
    """Print the full report block for one folder or one ZIP."""
    out.heading(title, "-")
    for line in extra_lines:
        out(line)
    out(f"Total files        : {info['total_files']}")
    out(f"Images             : {info['images']}  ({human_size(info['image_bytes'])})")
    if info["image_exts"]:
        exts = ", ".join(f"{e}: {n}" for e, n in info["image_exts"].most_common())
        out(f"Image types        : {exts}")
    if info["splits"]:
        order = ["train", "validation", "test"]
        parts = [f"{s}: {info['split_images'][s]}" for s in order if s in info["splits"]]
        out(f"Splits detected    : {', '.join(parts)}")
    else:
        out("Splits detected    : none (no train/valid/test folder names found)")
    out(f"YOLO label files   : {info['yolo_label_files']}  (.txt files inside a 'labels' folder)")
    out(f"Metadata files     : {len(info['metadata'])}")
    out(f"Incomplete files   : {len(info['incomplete'])}")
    if info["zips"]:
        out(f"ZIPs found inside  : {len(info['zips'])} (listed separately if they are in the main folder)")

    if info["metadata"]:
        out("")
        out("Metadata / annotation files:")
        for rel, size in sorted(info["metadata"])[:25]:
            out(f"  {human_size(size):>9}  {rel}")
        if len(info["metadata"]) > 25:
            out(f"  ... and {len(info['metadata']) - 25} more")
    if info["incomplete"]:
        out("")
        out("INCOMPLETE downloads:")
        for rel, size in info["incomplete"]:
            out(f"  {human_size(size):>9}  {rel}")
    if info["other_archives"]:
        out("")
        out("Other archives (NOT inspected - only ZIP is supported):")
        for rel, size in info["other_archives"]:
            out(f"  {human_size(size):>9}  {rel}")
    if info["other_exts"]:
        out("")
        out("Other file types: " + ", ".join(f"{e}: {n}" for e, n in info["other_exts"].most_common(10)))

    out("")
    out("Folder structure (images counted per folder):")
    print_tree(out, info)
    out("")
    out("Folders that directly contain images (these names are often the class labels):")
    print_folder_table(out, info)
    out("")
    print_previews(out, info, read_head)


def summary_row(kind, name, info, note=""):
    return {
        "kind": kind,
        "name": name,
        "images": info["images"],
        "total_files": info["total_files"],
        "splits": sorted(info["splits"]),
        "split_images": dict(info["split_images"]),
        "yolo_label_files": info["yolo_label_files"],
        "metadata_files": [m[0] for m in info["metadata"]],
        "incomplete_files": [i[0] for i in info["incomplete"]],
        "folders_with_images": {"/".join(k) if k else "(top level)": v
                                for k, v in info["folder_images"].items()},
        "note": note,
    }


# --------------------------------------------------------------------------
# Inspecting a ZIP file WITHOUT extracting it
# --------------------------------------------------------------------------
def inspect_zip(out, root, zip_rel, summary):
    zip_path = root / zip_rel
    size = zip_path.stat().st_size
    title = f"ZIP FILE: {zip_rel}"
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            name_map = {}
            entries = []
            compressed_total = 0
            for zi in zf.infolist():
                if zi.is_dir():
                    continue
                clean = zi.filename.replace("\\", "/")
                if clean.startswith("__MACOSX/") or clean.endswith(".DS_Store"):
                    continue
                name_map[clean] = zi.filename
                entries.append((clean, zi.file_size))
                compressed_total += zi.compress_size

            info = analyse(entries)

            def read_head(rel):
                with zf.open(name_map[rel]) as fh:
                    return fh.read(PREVIEW_BYTES)

            extra = [
                f"ZIP size on disk   : {human_size(size)}",
                f"Uncompressed size  : {human_size(sum(s for _, s in entries))}",
                "(Read-only: only the file list was read, nothing was extracted.)",
            ]
            report_source(out, title, info, read_head, extra)
            summary.append(summary_row("zip", zip_rel, info))
    except zipfile.BadZipFile:
        out.heading(title, "-")
        out(f"ZIP size on disk   : {human_size(size)}")
        out("PROBLEM: this file is not a valid ZIP (corrupted or incomplete download).")
        summary.append({"kind": "zip", "name": zip_rel, "images": 0,
                        "note": "BAD ZIP (corrupted or incomplete)"})
    except Exception as exc:  # noqa: BLE001
        out.heading(title, "-")
        out(f"PROBLEM: could not open this ZIP: {exc}")
        summary.append({"kind": "zip", "name": zip_rel, "images": 0,
                        "note": f"could not open: {exc}"})


# --------------------------------------------------------------------------
# Main program
# --------------------------------------------------------------------------
def ask_for_path(cli_path):
    raw = cli_path
    if not raw:
        raw = input("Enter the full path of the folder that contains your downloaded datasets:\n> ")
    raw = raw.strip().strip('"').strip("'")
    return Path(raw).expanduser()


def main():
    # Make Windows consoles tolerant of odd characters in file names
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    parser = argparse.ArgumentParser(description="FishCare Stage 1 - read-only dataset inspection")
    parser.add_argument("path", nargs="?", help="folder containing the downloaded datasets")
    args = parser.parse_args()

    root = ask_for_path(args.path)
    if not root.exists() or not root.is_dir():
        print(f"\nERROR: '{root}' is not an existing folder. Check the path and try again.")
        sys.exit(1)
    root = root.resolve()

    project_root = Path(__file__).resolve().parent.parent
    reports_dir = project_root / "reports"
    try:
        reports_dir.resolve().relative_to(root)
        print("\nERROR: the FishCare project folder is inside the folder you asked me to scan.")
        print("I would have to write my report there, and Stage 1 must not touch your datasets.")
        print("Please keep the FishCare project outside your datasets folder.")
        sys.exit(1)
    except ValueError:
        pass  # good: reports folder is outside the datasets folder

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 1 - DATASET INSPECTION REPORT")
    out(f"Created on     : {started:%Y-%m-%d %H:%M:%S}")
    out(f"Folder scanned : {root}")
    out("Mode           : READ-ONLY (nothing is renamed, moved, deleted or extracted)")

    # ---- 1. Walk the whole folder tree once -------------------------------
    entries, walk_errors = [], []
    for dirpath, _dirnames, filenames in os.walk(root, onerror=lambda e: walk_errors.append(str(e))):
        for fn in filenames:
            full = Path(dirpath) / fn
            try:
                size = full.stat().st_size
            except OSError:
                size = 0
            entries.append((full.relative_to(root).as_posix(), size))

    # ---- 2. Split into: loose files at the top, and one group per sub-folder
    loose, groups, zip_paths = [], defaultdict(list), []
    for rel, size in entries:
        parts = rel.split("/")
        if len(parts) == 1:
            loose.append((rel, size))
        else:
            groups[parts[0]].append(("/".join(parts[1:]), size))
        if rel.lower().endswith(".zip"):
            zip_paths.append(rel)

    overall = analyse(entries)
    out.heading("1. OVERVIEW", "-")
    out(f"Files found (all levels)   : {overall['total_files']}")
    out(f"Sub-folders at the top     : {len(groups)}")
    out(f"ZIP files                  : {len(zip_paths)}")
    out(f"Images outside ZIPs        : {overall['images']}")
    out(f"Incomplete downloads       : {len(overall['incomplete'])}")
    if walk_errors:
        out(f"Folders that could not be read: {len(walk_errors)}")
        for err in walk_errors[:10]:
            out(f"  {err}")

    summary = []

    # ---- 3. Loose files directly inside the main folder -------------------
    out.heading("2. LOOSE FILES DIRECTLY IN THE MAIN FOLDER", "-")
    if loose:
        for rel, size in sorted(loose, key=lambda x: x[0].lower()):
            tag = ""
            ext = os.path.splitext(rel)[1].lower()
            if ext in INCOMPLETE_EXTS:
                tag = "   <-- INCOMPLETE DOWNLOAD"
            elif ext == ".zip":
                tag = "   (ZIP - inspected below)"
            out(f"  {human_size(size):>9}  {rel}{tag}")
    else:
        out("  (none)")

    # ---- 4. Extracted folders ---------------------------------------------
    out.heading("3. EXTRACTED FOLDERS", "=")
    if not groups:
        out("  (no sub-folders found)")
    for top in sorted(groups, key=str.lower):
        info = analyse(groups[top])

        def read_head(rel, top=top):
            with open(root / top / rel, "rb") as fh:
                return fh.read(PREVIEW_BYTES)

        report_source(out, f"FOLDER: {top}", info, read_head)
        summary.append(summary_row("folder", top, info))

    # ---- 5. ZIP files (peeked into, never extracted) ----------------------
    out.heading("4. ZIP FILES (inspected without extracting)", "=")
    if not zip_paths:
        out("  (no ZIP files found)")
    for zip_rel in sorted(zip_paths, key=str.lower):
        inspect_zip(out, root, zip_rel, summary)

    # ---- 6. Summary table + hints -----------------------------------------
    out.heading("5. SUMMARY TABLE", "=")
    out(f"{'Type':<7}{'Images':>8}  {'Splits':<24}{'Meta':>5}  Name")
    for row in summary:
        splits = ",".join(row.get("splits", [])) or "-"
        meta = len(row.get("metadata_files", []))
        extra = f"   [{row['note']}]" if row.get("note") else ""
        out(f"{row['kind']:<7}{row['images']:>8}  {splits:<24}{meta:>5}  {row['name']}{extra}")

    out.heading("6. HINTS (not confirmed - please verify)", "=")
    hints = []
    folders = [r for r in summary if r["kind"] == "folder"]
    zips = [r for r in summary if r["kind"] == "zip"]
    for z in zips:
        z_stem = normalize(Path(z["name"]).stem)
        for f in folders:
            same_name = z_stem and (z_stem in normalize(f["name"]) or normalize(f["name"]) in z_stem)
            same_count = z["images"] > 0 and z["images"] == f["images"]
            if same_name or same_count:
                hints.append(
                    f"ZIP '{z['name']}' ({z['images']} images) and folder '{f['name']}' "
                    f"({f['images']} images) may be the SAME dataset "
                    f"({'similar names' if same_name else ''}"
                    f"{' + ' if same_name and same_count else ''}"
                    f"{'same image count' if same_count else ''}). Do not count both."
                )
    if any(r.get("incomplete_files") for r in summary) or overall["incomplete"]:
        hints.append("There are incomplete downloads - finish or re-download them before Stage 2.")
    for r in summary:
        if "BAD ZIP" in r.get("note", ""):
            hints.append(f"ZIP '{r['name']}' is corrupted - re-download it.")
        if r.get("images", 0) == 0 and r["kind"] in {"folder", "zip"} and not r.get("note"):
            hints.append(f"'{r['name']}' contains no images (it may be code, documents or only labels).")
    if hints:
        for h in hints:
            out(f"  * {h}")
    else:
        out("  (no automatic hints)")

    out("")
    out("Reminder: these are counts of IMAGE FILES, not proof that every image is a good,")
    out("correctly-labelled fish photo. Mapping to our 4 classes happens in Stage 2.")

    # ---- 7. Save the report (only inside FishCare/reports) ----------------
    reports_dir.mkdir(parents=True, exist_ok=True)
    stamp = started.strftime("%Y%m%d_%H%M%S")
    txt_path = reports_dir / f"stage1_inspection_{stamp}.txt"
    json_path = reports_dir / f"stage1_inspection_{stamp}.json"
    txt_path.write_text("\n".join(out.lines), encoding="utf-8")
    json_path.write_text(
        json.dumps({"scanned_folder": str(root), "created": started.isoformat(),
                    "sources": summary}, indent=2),
        encoding="utf-8")
    print("\nDone. Reports saved to:")
    print(f"  {txt_path}")
    print(f"  {json_path}")


if __name__ == "__main__":
    main()