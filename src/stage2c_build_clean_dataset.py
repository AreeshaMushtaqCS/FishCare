"""
FishCare - Stage 2c: Build the clean dataset folder
===================================================

Input : data/inventory/image_inventory_mapped.csv   (made by Stage 2b)
Output: data/clean/<Class_name>/<image_id>.<ext>     the clean dataset
        data/clean_manifest.csv                     one row per clean image
        data/inventory/image_inventory_final.csv    every image + its final status
        reports/stage2c_clean_dataset_<time>.txt    readable report

What this program does
----------------------
1. Checks that you have enough free disk space.
2. Extracts ONLY the needed images from the MatsyaDx .7z archives into a
   temporary folder (data/_stg) INSIDE THE FISHCARE PROJECT.
3. Fingerprints (SHA-256) the extracted images and repeats the exact-duplicate
   check from Stage 2b for everything, including the .7z images.
4. Copies / moves the final images into data/clean/<class>/ and names each file
   after its image_id, so every file can be traced back to its source.
5. Removes the temporary folder.

Optional:  --max-side 1024
    Images whose longest side is bigger than 1024 pixels are stored as JPEG
    with the longest side shrunk to 1024 (the picture is not distorted).
    Smaller images are copied unchanged. This makes the clean dataset MUCH
    smaller (the MatsyaDx photos are about 2 MB each) and needs the package
    Pillow (pip install pillow). Fingerprints are always taken from the
    ORIGINAL bytes, before any resizing. Default: no resizing.

Your ORIGINAL datasets are never changed: plain files are copied, .7z archives
are only read. The only thing this program deletes is its own temporary folder.

It refuses to run if data/clean already contains files (so runs never mix).
If you want to rebuild, delete or rename the data/clean folder yourself first.
"""

import argparse
import csv
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from stage1_inspect_datasets import Report, human_size
from stage2b_apply_mapping import sha256_of

MARGIN = 1.10             # we ask for 10 % more space than strictly needed
EXTRA_GB = 1.0            # plus 1 GB of safety


def safe_folder(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_") or "class"


def store_image(src_file, dest_base, max_side):
    """
    Put one image into the clean dataset. Returns (final_path, was_resized).
    max_side = 0 -> plain copy. Otherwise big images are shrunk and saved as JPEG.
    """
    ext = os.path.splitext(src_file.name)[1].lower()
    if max_side:
        from PIL import Image, ImageOps
        with Image.open(src_file) as img:
            if max(img.size) > max_side:
                img = ImageOps.exif_transpose(img)        # respect phone/camera rotation
                img.thumbnail((max_side, max_side), Image.LANCZOS)
                final = dest_base.with_suffix(".jpg")
                img.convert("RGB").save(final, "JPEG", quality=92)
                return final, True
    final = dest_base.with_suffix(ext)
    return final, False


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    parser = argparse.ArgumentParser(description="FishCare Stage 2c - build the clean dataset")
    parser.add_argument("--max-side", type=int, default=0,
                        help="shrink images whose longest side is bigger than this many pixels (0 = never)")
    args = parser.parse_args()
    if args.max_side:
        try:
            import PIL  # noqa: F401
        except ImportError:
            print("ERROR: --max-side needs Pillow. Install it with:  python -m pip install pillow")
            sys.exit(1)

    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data"
    inv_dir = data_dir / "inventory"
    clean_dir = data_dir / "clean"
    staging_root = data_dir / "_stg"          # short name: Windows has path-length limits
    reports_dir = project_root / "reports"

    for p in (inv_dir / "image_inventory_mapped.csv", inv_dir / "inventory_meta.json"):
        if not p.exists():
            print(f"ERROR: {p} not found. Run Stages 2a and 2b first.")
            sys.exit(1)
    datasets_root = Path(json.loads((inv_dir / "inventory_meta.json").read_text(encoding="utf-8"))["datasets_root"])

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 2c - BUILD THE CLEAN DATASET")
    out(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    with open(inv_dir / "image_inventory_mapped.csv", newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["size_bytes"] = int(r["size_bytes"] or 0)
        r["clean_path"] = ""
    kept = [r for r in rows if r["status"] == "kept"]

    # ---- safety checks ------------------------------------------------------
    if clean_dir.exists() and any(clean_dir.rglob("*")):
        print(f"\nSTOPPED: {clean_dir} already contains files.")
        print("Delete or rename that folder yourself, then run this program again.")
        sys.exit(1)

    class_folders = {}
    for cls in sorted({r["fishcare_class"] for r in kept}):
        folder = safe_folder(cls)
        if folder in class_folders.values():
            print(f"STOPPED: two class names give the same folder name '{folder}'. Rename one class.")
            sys.exit(1)
        class_folders[cls] = folder

    need = sum(r["size_bytes"] for r in kept)
    free = shutil.disk_usage(data_dir).free
    required = need * MARGIN + EXTRA_GB * 1024 ** 3
    out.heading("1. DISK SPACE", "-")
    out(f"Images to place in the clean dataset : {len(kept)}  ({human_size(need)})")
    out(f"Space needed (with safety margin)    : {human_size(required)}")
    out(f"Free space on the project drive      : {human_size(free)}")
    if free < required:
        out("NOT ENOUGH FREE SPACE. Free up disk space (or move the FishCare project to a drive")
        out("with more space) and run again. Nothing was written.")
        sys.exit(1)

    if staging_root.exists():
        assert staging_root.resolve().parent == data_dir.resolve() and staging_root.name == "_stg"
        shutil.rmtree(staging_root)            # leftover of an interrupted run (our own folder)

    # ---- 2. extract .7z members ---------------------------------------------
    members = [r for r in kept if r["member"]]
    by_archive = defaultdict(list)
    for r in members:
        by_archive[r["location"]].append(r)
    problems = []

    out.heading("2. EXTRACTING FROM .7z ARCHIVES (into data/_stg)", "-")
    if members:
        try:
            import py7zr
        except ImportError:
            print("ERROR: py7zr is not installed (python -m pip install py7zr).")
            sys.exit(1)
        for k, (arch_rel, arows) in enumerate(sorted(by_archive.items())):
            arch = datasets_root / arch_rel
            dest = staging_root / str(k)
            dest.mkdir(parents=True, exist_ok=True)
            print(f"Extracting {arch.name} ({len(arows)} images) - this can take several minutes ...")
            with py7zr.SevenZipFile(arch, mode="r") as z:
                name_map = {i.filename.replace("\\", "/"): i.filename for i in z.list() if not i.is_directory}
                targets = [name_map[r["member"]] for r in arows if r["member"] in name_map]
                z.extract(path=dest, targets=targets)
            found = 0
            for r in arows:
                p = dest.joinpath(*r["member"].split("/"))
                if p.exists():
                    r["_staged"] = p
                    found += 1
                else:
                    r["status"] = "missing_after_extract"
                    problems.append(f"not found after extraction: {arch_rel} :: {r['member']}")
            out(f"  {arch_rel}: {found}/{len(arows)} images extracted")
    else:
        out("  (no .7z images to extract)")

    # ---- 3. fingerprints + duplicate check over everything ------------------
    staged = [r for r in members if r["status"] == "kept"]
    print(f"Fingerprinting {len(staged)} extracted images ...")
    for i, r in enumerate(staged, start=1):
        r["sha256"] = sha256_of(r["_staged"])
        if i % 500 == 0:
            print(f"  {i}/{len(staged)}")

    by_hash = defaultdict(list)
    for r in rows:
        if r["status"] == "kept" and r["sha256"]:
            by_hash[r["sha256"]].append(r)
    new_dups = new_conflicts = 0
    for members_with_hash in by_hash.values():
        if len(members_with_hash) < 2:
            continue
        if len({m["fishcare_class"] for m in members_with_hash}) > 1:
            for m in members_with_hash:
                m["status"] = "label_conflict"
                new_conflicts += 1
        else:
            members_with_hash.sort(key=lambda m: m["image_id"])
            for m in members_with_hash[1:]:
                m["status"] = "duplicate"
                m["duplicate_of"] = members_with_hash[0]["image_id"]
                new_dups += 1

    out.heading("3. DUPLICATE CHECK INCLUDING THE .7z IMAGES", "-")
    out(f"Additional exact duplicates found      : {new_dups}")
    out(f"Additional images with label conflicts : {new_conflicts}")

    # ---- 4. place the final images ------------------------------------------
    final = [r for r in rows if r["status"] == "kept"]
    print(f"Placing {len(final)} images into {clean_dir} ...")
    for cls, folder in class_folders.items():
        (clean_dir / folder).mkdir(parents=True, exist_ok=True)
    size_mismatch = resized_count = 0
    for i, r in enumerate(final, start=1):
        base = clean_dir / class_folders[r["fishcare_class"]] / r["image_id"]
        src_file = r["_staged"] if r["member"] else datasets_root / r["location"]
        try:
            dest, was_resized = store_image(src_file, base, args.max_side)
        except Exception as exc:  # noqa: BLE001 - a broken image must not stop the whole run
            r["status"] = "unreadable_image"
            problems.append(f"image could not be opened and was left out: {r['location']} {r['member']} ({exc})")
            continue
        if was_resized:
            resized_count += 1
        elif r["member"]:
            shutil.move(str(src_file), dest)
        else:
            shutil.copyfile(src_file, dest)
        if not was_resized and dest.stat().st_size != r["size_bytes"]:
            size_mismatch += 1
            problems.append(f"size differs from the inventory: {dest.name}")
        r["resized"] = "yes" if was_resized else "no"
        r["stored_bytes"] = dest.stat().st_size
        r["clean_path"] = dest.relative_to(project_root).as_posix()
        if i % 1000 == 0:
            print(f"  {i}/{len(final)}")

    final = [r for r in final if r["status"] == "kept"]
    if staging_root.exists():
        shutil.rmtree(staging_root)

    # ---- 5. report + files ----------------------------------------------------
    status_counts = Counter(r["status"] for r in rows)
    out.heading("4. FINAL STATUS OF ALL INVENTORY IMAGES", "-")
    for s in ("kept", "excluded_mapping", "duplicate", "label_conflict", "unreadable", "unreadable_image", "missing_after_extract"):
        if status_counts.get(s):
            out(f"  {status_counts[s]:>6}  {s}")
    out(f"  {len(rows):>6}  total")

    out.heading("5. THE CLEAN DATASET", "-")
    out(f"Location: {clean_dir}")
    out("'groups' = estimated different photos (copies of one photo count once).")
    out("")
    for cls, folder in class_folders.items():
        rs = [r for r in final if r["fishcare_class"] == cls]
        if not rs:
            continue
        by_src = Counter(r["source"] for r in rs)
        out(f"{folder}")
        out(f"    images: {len(rs):>5}    groups: {len({r['group_key'] for r in rs}):>5}")
        out("    from: " + ", ".join(f"{s} {n}" for s, n in sorted(by_src.items())))
    out("")
    out(f"Total images: {len(final)}   Total groups: {len({r['group_key'] for r in final})}   "
        f"Classes: {len({r['fishcare_class'] for r in final})}")
    out(f"Files in data/clean on disk: {sum(1 for p in clean_dir.rglob('*') if p.is_file())}")
    out(f"Size of the clean dataset  : {human_size(sum(int(r['stored_bytes']) for r in final))}"
        f"   (images shrunk: {resized_count}, max side setting: {args.max_side or 'off'})")

    if problems:
        out.heading("6. PROBLEMS", "-")
        for p in problems[:50]:
            out(f"  * {p}")

    fields = [f for f in rows[0].keys() if not f.startswith("_")]
    for extra in ("resized", "stored_bytes"):
        if extra not in fields:
            fields.append(extra)
    with open(inv_dir / "image_inventory_final.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    manifest_fields = ["image_id", "clean_path", "fishcare_class", "group_key", "source",
                       "split_in_source", "sha256", "size_bytes", "resized", "stored_bytes"]
    with open(data_dir / "clean_manifest.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=manifest_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(final)

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"stage2c_clean_dataset_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out.lines), encoding="utf-8")
    print("\nDone. Files written:")
    print(f"  {clean_dir}")
    print(f"  {data_dir / 'clean_manifest.csv'}")
    print(f"  {inv_dir / 'image_inventory_final.csv'}")
    print(f"  {report_path}")


if __name__ == "__main__":
    main()