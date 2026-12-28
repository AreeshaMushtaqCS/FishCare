"""
FishCare retrain v2 - Step 5
Hash every kept mapped file, drop exact copies, and group near-copies.

Input : data/inventory/step4_kept_mapped.csv
Output: data/inventory/step5_hashed.csv
        data/inventory/step5_unique_photos.csv
        data/inventory/step5_hash_summary.json
        reports/stage5_hash_groups_20261228.txt
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IN_CSV = ROOT / "data" / "inventory" / "step4_kept_mapped.csv"
OUT_HASHED = ROOT / "data" / "inventory" / "step5_hashed.csv"
OUT_UNIQUE = ROOT / "data" / "inventory" / "step5_unique_photos.csv"
OUT_SUMMARY = ROOT / "data" / "inventory" / "step5_hash_summary.json"
REPORT = ROOT / "reports" / "stage5_hash_groups_20261228.txt"

AUG_PREFIX = re.compile(r"^aug_(?:box_)?(?:origin|xflip|yflip)_", re.IGNORECASE)
EXT_TAG = re.compile(r"_(?:jpe?g|png|webp|bmp|tif|tiff)$", re.IGNORECASE)
FISH_DIR = re.compile(r"(Fish_\d+)", re.IGNORECASE)
THUMB = 16
CORR_THRESHOLD = 0.97


def sha256_of(path: str) -> tuple[str, str, str]:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                h.update(chunk)
        return path, h.hexdigest(), ""
    except OSError as exc:
        return path, "", f"{type(exc).__name__}: {exc}"


def name_group(row: dict) -> str:
    path = Path(row["file_path"])
    name = path.name
    cls = row["fishcare_class"]
    source = row["source_folder"]
    if ".rf." in name:
        core = name.split(".rf.")[0]
        core = AUG_PREFIX.sub("", core)
        core = EXT_TAG.sub("", core)
        return f"rf|{cls}|{core}"
    fish = FISH_DIR.search(str(path))
    if source == "matsyadx_bd" and fish:
        return f"matsya|{cls}|{fish.group(1)}"
    stem = path.stem
    stem = AUG_PREFIX.sub("", stem)
    return f"stem|{source}|{cls}|{stem}"


def thumbnail(path: str):
    try:
        with Image.open(path) as img:
            img = img.convert("L").resize((THUMB, THUMB), Image.BILINEAR)
            arr = np.asarray(img, dtype=np.float32).reshape(-1)
        arr = arr - arr.mean()
        std = float(arr.std())
        if std < 2.0:
            std = 2.0
        return arr / std
    except Exception:
        return None


class UnionFind:
    def __init__(self, n: int):
        self.p = list(range(n))
        self.r = [0] * n

    def find(self, x: int) -> int:
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.r[ra] < self.r[rb]:
            self.p[ra] = rb
        elif self.r[ra] > self.r[rb]:
            self.p[rb] = ra
        else:
            self.p[rb] = ra
            self.r[ra] += 1


def main() -> None:
    rows = list(csv.DictReader(IN_CSV.open(encoding="utf-8")))
    print(f"kept mapped rows: {len(rows)}")
    paths = [r["file_path"] for r in rows]
    workers = max(1, min(7, (os.cpu_count() or 2) - 1))
    hashes = {}
    errors = []
    print(f"hashing with {workers} workers...")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, (path, digest, err) in enumerate(pool.map(sha256_of, paths, chunksize=64), start=1):
            hashes[path] = digest
            if err:
                errors.append(f"{path}: {err}")
            if i % 5000 == 0:
                print(f"  hashed {i}/{len(paths)}")

    for r in rows:
        r["sha256"] = hashes.get(r["file_path"], "")
        r["name_group"] = name_group(r)
        r["step5_status"] = "pending" if r["sha256"] else "unreadable"

    by_hash = defaultdict(list)
    for r in rows:
        if r["sha256"]:
            by_hash[r["sha256"]].append(r)

    conflict_hashes = 0
    duplicate_files = 0
    unique_rows = []
    for digest, members in by_hash.items():
        classes = {m["fishcare_class"] for m in members}
        if len(classes) > 1:
            conflict_hashes += 1
            for m in members:
                m["step5_status"] = "label_conflict"
            continue
        # keep one representative: prefer original_like, then shortest path
        members_sorted = sorted(
            members,
            key=lambda m: (
                0 if m["copy_kind"] == "original_like" else 1 if m["copy_kind"] == "re_upload" else 2,
                len(m["file_path"]),
                m["file_path"],
            ),
        )
        keep = members_sorted[0]
        keep["step5_status"] = "unique"
        unique_rows.append(keep)
        for extra in members_sorted[1:]:
            extra["step5_status"] = "exact_duplicate"
            extra["duplicate_of"] = keep["file_path"]
            duplicate_files += 1

    print(f"unique after exact hash: {len(unique_rows)}")
    print("building near-copy groups...")

    # Start groups from name/path keys, then merge by thumbnail correlation within class.
    uf = UnionFind(len(unique_rows))
    index_of = {id(r): i for i, r in enumerate(unique_rows)}
    by_name = defaultdict(list)
    for i, r in enumerate(unique_rows):
        by_name[r["name_group"]].append(i)
    for members in by_name.values():
        for j in members[1:]:
            uf.union(members[0], j)

    thumbs = []
    unreadable_thumbs = 0
    for i, r in enumerate(unique_rows):
        th = thumbnail(r["file_path"])
        thumbs.append(th)
        if th is None:
            unreadable_thumbs += 1
        if (i + 1) % 2000 == 0:
            print(f"  thumbnails {i+1}/{len(unique_rows)}")

    by_class = defaultdict(list)
    for i, r in enumerate(unique_rows):
        if thumbs[i] is not None:
            by_class[r["fishcare_class"]].append(i)

    near_pairs = 0
    for cls, idxs in by_class.items():
        mat = np.stack([thumbs[i] for i in idxs]).astype(np.float32)
        n = len(idxs)
        print(f"  compare class {cls}: {n} unique photos")
        # chunked all-pairs correlation
        for start in range(0, n, 250):
            block = mat[start:start + 250]
            # correlation = dot / THUMB^2 because thumbnails are z-scored
            sims = (block @ mat.T) / float(THUMB * THUMB)
            for bi, row_sims in enumerate(sims):
                i = idxs[start + bi]
                hits = np.where(row_sims >= CORR_THRESHOLD)[0]
                for h in hits:
                    j = idxs[int(h)]
                    if j <= i:
                        continue
                    uf.union(i, j)
                    near_pairs += 1

    # assign group ids
    root_to_gid = {}
    for i, r in enumerate(unique_rows):
        root = uf.find(i)
        if root not in root_to_gid:
            root_to_gid[root] = f"g{len(root_to_gid)+1:06d}"
        r["group_id"] = root_to_gid[root]

    group_sizes = Counter(r["group_id"] for r in unique_rows)
    for r in unique_rows:
        r["group_size"] = str(group_sizes[r["group_id"]])

    # write hashed table
    hashed_fields = list(rows[0].keys())
    if "duplicate_of" not in hashed_fields:
        hashed_fields.append("duplicate_of")
    for r in rows:
        r.setdefault("duplicate_of", "")
        r.setdefault("group_id", "")
        r.setdefault("group_size", "")
    # copy group ids onto unique rows already; duplicates keep empty group
    unique_by_path = {r["file_path"]: r for r in unique_rows}
    for r in rows:
        if r["file_path"] in unique_by_path:
            u = unique_by_path[r["file_path"]]
            r["group_id"] = u["group_id"]
            r["group_size"] = u["group_size"]

    with OUT_HASHED.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=hashed_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    unique_fields = hashed_fields
    with OUT_UNIQUE.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=unique_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(unique_rows)

    class_unique = Counter(r["fishcare_class"] for r in unique_rows)
    class_groups = defaultdict(set)
    for r in unique_rows:
        class_groups[r["fishcare_class"]].add(r["group_id"])

    summary = {
        "created": datetime.now().isoformat(timespec="seconds"),
        "input_kept": len(rows),
        "unreadable": sum(1 for r in rows if r["step5_status"] == "unreadable"),
        "label_conflict_files": sum(1 for r in rows if r["step5_status"] == "label_conflict"),
        "label_conflict_hashes": conflict_hashes,
        "exact_duplicate_files": duplicate_files,
        "unique_photos": len(unique_rows),
        "photo_groups": len(group_sizes),
        "near_copy_pairs_merged": near_pairs,
        "unreadable_thumbnails": unreadable_thumbs,
        "unique_by_class": dict(class_unique.most_common()),
        "groups_by_class": {c: len(g) for c, g in sorted(class_groups.items())},
        "errors": errors[:50],
        "next_step_started": False,
    }
    OUT_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        "FishCare step 5: hash, drop exact copies, group near-copies",
        f"Created: {summary['created']}",
        "",
        f"Input kept mapped files: {len(rows)}",
        f"Unreadable: {summary['unreadable']}",
        f"Label-conflict files: {summary['label_conflict_files']} ({conflict_hashes} hashes)",
        f"Exact duplicate files removed: {duplicate_files}",
        f"Unique photographs kept: {len(unique_rows)}",
        f"Photo groups after near-copy merge: {len(group_sizes)}",
        f"Near-copy pairs merged: {near_pairs}",
        "",
        "Unique photos and groups by class",
    ]
    for cls, n in class_unique.most_common():
        lines.append(f"  {n:6d} unique  {len(class_groups[cls]):6d} groups  {cls}")
    lines += [
        "",
        "Saved:",
        f"  {OUT_HASHED}",
        f"  {OUT_UNIQUE}",
        f"  {OUT_SUMMARY}",
        "Step 6 was not started by this script.",
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
