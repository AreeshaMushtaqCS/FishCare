"""
FishCare - Stage 2b: Apply the label mapping, group copies, find exact duplicates
=================================================================================

Input  (made by Stage 2a):
    data/inventory/image_inventory.csv
    data/inventory/inventory_meta.json
    config/label_mapping.csv         <- the file YOU edited

What this program does
----------------------
1. Checks your mapping file for mistakes (blank rows, spelling variants).
2. Gives every image its FishCare class (or drops it if you wrote EXCLUDE).
3. Builds a 'group_key' for every image. Images of ONE photo (for example a
   flipped copy made by Roboflow) get the SAME group_key, so that later they
   can be kept together in the same train/test split (this avoids data leakage).
4. Finds EXACT duplicate files (identical bytes) using a SHA-256 fingerprint.
     - same bytes, same class      -> keep one, mark the others 'duplicate'
     - same bytes, different class -> 'label_conflict' (we don't trust them)
5. Writes data/inventory/image_inventory_mapped.csv and a readable report.

Originals are only READ. Images inside .7z archives are not fingerprinted yet:
that happens in Stage 2c, when we extract them into our own clean folder.
"""

import csv
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from stage1_inspect_datasets import Report, normalize

AUG_PREFIX = re.compile(r"^aug_(?:box_)?(?:origin|xflip|yflip)_", re.IGNORECASE)
EXT_TAG = re.compile(r"_(?:jpe?g|png|webp|bmp)$", re.IGNORECASE)

EXTRA_FIELDS = ["fishcare_class", "status", "duplicate_of", "group_key", "sha256"]


# --------------------------------------------------------------------------
def clean_class(text):
    return " ".join(text.split())


def load_mapping(path):
    """Returns (mapping dict, list of error strings)."""
    errors, mapping = [], {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            key = (r["source"].strip(), r["original_label"].strip())
            cls = clean_class(r["fishcare_class"])
            if not cls:
                errors.append(f"Blank fishcare_class: {key[0]} / {key[1]}")
            mapping[key] = cls
    # spelling variants of the same class name, e.g. 'Healthy' and 'healthy'
    spellings = defaultdict(set)
    for cls in mapping.values():
        if cls and cls != "EXCLUDE":
            spellings[normalize(cls)].add(cls)
    for variants in spellings.values():
        if len(variants) > 1:
            errors.append("These class names look like the same class written differently: "
                          + " | ".join(sorted(variants)))
    if any(c.lower() == "exclude" and c != "EXCLUDE" for c in mapping.values()):
        errors.append("Write EXCLUDE in capital letters exactly.")
    return mapping, errors


def group_key(row, cls):
    name = row["filename"]
    if ".rf." in name:                      # Roboflow export: copies share the text before '.rf.'
        core = name.split(".rf.")[0]
        core = AUG_PREFIX.sub("", core)     # drop 'aug_xflip_' etc.
        core = EXT_TAG.sub("", core)        # drop trailing '_jpg'
        return f"{row['source']}|{cls}|{core}"
    path = row["location"] + ("::" + row["member"] if row["member"] else "")
    return f"{row['source']}|{cls}|{os.path.splitext(path)[0]}"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    project_root = Path(__file__).resolve().parent.parent
    inv_dir = project_root / "data" / "inventory"
    mapping_path = project_root / "config" / "label_mapping.csv"
    reports_dir = project_root / "reports"
    for p in (inv_dir / "image_inventory.csv", inv_dir / "inventory_meta.json", mapping_path):
        if not p.exists():
            print(f"ERROR: {p} not found. Run Stage 2a first.")
            sys.exit(1)

    datasets_root = Path(json.loads((inv_dir / "inventory_meta.json").read_text(encoding="utf-8"))["datasets_root"])

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 2b - APPLY MAPPING, GROUPS, DUPLICATES")
    out(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    # ---- 1. load + check ---------------------------------------------------
    with open(inv_dir / "image_inventory.csv", newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    mapping, errors = load_mapping(mapping_path)

    inv_keys = {(r["source"], r["original_label"]) for r in rows}
    for key in sorted(inv_keys - set(mapping)):
        errors.append(f"Label missing from mapping file: {key[0]} / {key[1]}")
    unused = sorted(set(mapping) - inv_keys)

    out.heading("1. MAPPING FILE CHECK", "-")
    if errors:
        out("PROBLEMS FOUND - nothing was written. Fix config/label_mapping.csv and run again:")
        for e in errors:
            out(f"  * {e}")
        print("\nStopped.")
        sys.exit(1)
    out(f"Mapping rows: {len(mapping)}  - no blanks, no spelling variants, nothing missing.")
    for key in unused:
        out(f"  (warning) mapping row not used by any image: {key[0]} / {key[1]}")

    # ---- 2. apply mapping + group keys ------------------------------------
    for r in rows:
        cls = mapping[(r["source"], r["original_label"])]
        r["fishcare_class"] = "" if cls == "EXCLUDE" else cls
        r["status"] = "excluded_mapping" if cls == "EXCLUDE" else "pending"
        r["duplicate_of"] = ""
        r["sha256"] = ""
        r["group_key"] = "" if cls == "EXCLUDE" else group_key(r, cls)

    # ---- 3. fingerprints of plain files (not inside .7z) -------------------
    todo = [r for r in rows if r["status"] == "pending" and not r["member"]]
    print(f"Fingerprinting {len(todo)} image files (this can take a few minutes)...")
    problems = []
    for i, r in enumerate(todo, start=1):
        try:
            r["sha256"] = sha256_of(datasets_root / r["location"])
        except OSError as exc:
            r["status"] = "unreadable"
            problems.append(f"{r['location']}: {exc}")
        if i % 2000 == 0:
            print(f"  {i}/{len(todo)}")

    by_hash = defaultdict(list)
    for r in rows:
        if r["sha256"] and r["status"] == "pending":
            by_hash[r["sha256"]].append(r)

    conflict_sets, dup_sets = [], []
    for digest, members in by_hash.items():
        if len(members) < 2:
            continue
        classes = {m["fishcare_class"] for m in members}
        if len(classes) > 1:
            for m in members:
                m["status"] = "label_conflict"
            conflict_sets.append(members)
        else:
            members.sort(key=lambda m: m["image_id"])
            keeper = members[0]
            for m in members[1:]:
                m["status"] = "duplicate"
                m["duplicate_of"] = keeper["image_id"]
            dup_sets.append(members)
    for r in rows:
        if r["status"] == "pending":
            r["status"] = "kept"

    # ---- 4. report ---------------------------------------------------------
    status_counts = Counter(r["status"] for r in rows)
    out.heading("2. WHAT HAPPENED TO THE IMAGES", "-")
    for s in ("kept", "excluded_mapping", "duplicate", "label_conflict", "unreadable"):
        if status_counts.get(s):
            out(f"  {status_counts[s]:>6}  {s}")
    out(f"  {len(rows):>6}  total in inventory")
    kept = [r for r in rows if r["status"] == "kept"]
    sevenz_kept = sum(1 for r in kept if r["member"])
    out("")
    out(f"Of the kept images, {sevenz_kept} are inside .7z archives and are NOT yet checked for")
    out("exact duplicates (Stage 2c does that while extracting them).")

    out.heading("3. KEPT IMAGES PER CLASS", "-")
    out("'groups' = estimated number of different photos (copies of one photo count once).")
    out("")
    classes = sorted({r["fishcare_class"] for r in kept}, key=str.lower)
    for cls in classes:
        rs = [r for r in kept if r["fishcare_class"] == cls]
        groups = {r["group_key"] for r in rs}
        by_src = Counter(r["source"] for r in rs)
        out(f"{cls}")
        out(f"    images: {len(rs):>5}    groups: {len(groups):>5}")
        out("    from: " + ", ".join(f"{s} {n}" for s, n in sorted(by_src.items())))
    out("")
    out(f"Classes: {len(classes)}   Kept images: {len(kept)}   "
        f"Groups: {len({r['group_key'] for r in kept})}")

    out.heading("4. EXACT DUPLICATES (identical file contents)", "-")
    out(f"Sets of identical files in the SAME class      : {len(dup_sets)} "
        f"({sum(len(s) - 1 for s in dup_sets)} extra files marked 'duplicate')")
    out(f"Sets of identical files in DIFFERENT classes   : {len(conflict_sets)} "
        f"({sum(len(s) for s in conflict_sets)} images marked 'label_conflict')")
    for title, sets in (("Examples - same class", dup_sets), ("Examples - label conflict", conflict_sets)):
        if sets:
            out("")
            out(f"{title} (first 8):")
            for s in sets[:8]:
                out("  - " + "  |  ".join(f"{m['fishcare_class']}: {m['location']}" for m in s[:3])
                    + (f"  (+{len(s) - 3} more)" if len(s) > 3 else ""))
    if problems:
        out("")
        out("Unreadable files:")
        for p in problems[:20]:
            out(f"  {p}")

    out.heading("5. WHAT THIS DOES NOT CATCH YET", "-")
    out("Exact fingerprints only find byte-identical files. Flipped, resized or re-saved copies of")
    out("one photo have different fingerprints. Name-based groups catch many Roboflow copies, but")
    out("the same photo can also appear in two different datasets. A picture-similarity check is")
    out("planned after Stage 2c, once all images are in our clean folder.")

    # ---- 5. write files ----------------------------------------------------
    fields = list(rows[0].keys())
    for f in EXTRA_FIELDS:
        if f not in fields:
            fields.append(f)
    with open(inv_dir / "image_inventory_mapped.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    summary = {"created": started.isoformat(), "status_counts": dict(status_counts),
               "classes": {c: {"images": sum(1 for r in kept if r["fishcare_class"] == c),
                               "groups": len({r["group_key"] for r in kept if r["fishcare_class"] == c})}
                           for c in classes}}
    (inv_dir / "mapping_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"stage2b_mapping_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out.lines), encoding="utf-8")
    print("\nDone. Files written:")
    print(f"  {inv_dir / 'image_inventory_mapped.csv'}")
    print(f"  {inv_dir / 'mapping_summary.json'}")
    print(f"  {report_path}")


if __name__ == "__main__":
    main()