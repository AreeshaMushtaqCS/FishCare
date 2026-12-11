"""
FishCare - Stage 2d: Find copies of the same photo and make final group IDs
===========================================================================

Why we need this
----------------
Exact fingerprints (Stage 2b) only find byte-identical files. But the same
photo often appears several times in slightly different forms: flipped,
rotated, shrunk, or saved again as a new JPEG. If one copy lands in the
training set and another in the test set, the test result looks better than
it really is (data leakage).

What this program does
----------------------
1. Reads data/clean_manifest.csv (made by Stage 2c).
2. Turns every image into a tiny 16x16 grey picture.
3. Compares EVERY image with EVERY other image. For each comparison the second
   image is tried in all 8 ways of flipping/rotating by 90 degrees, and the best
   match counts. The match score is a correlation: 1.0 = identical picture.
4. Images of the SAME class whose score is >= the threshold (default 0.97) are
   joined into one group. They are also joined with the name-based groups from
   Stage 2b. Result: one final 'group_id' per image.
5. Pairs with a high score but DIFFERENT classes are NOT merged. They are listed
   for you to review (the same photo with two different labels).

Originals and the clean dataset are only READ.

Needs:  numpy and pillow     ->   python -m pip install numpy pillow
Run:    stage2d_similarity_groups.py            (default threshold 0.97)
        stage2d_similarity_groups.py --threshold 0.95
"""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from stage1_inspect_datasets import Report

try:
    import numpy as np
    from PIL import Image
except ImportError:
    print("This stage needs numpy and pillow. Install them with:")
    print("    python -m pip install numpy pillow")
    sys.exit(1)

THUMB = 16          # thumbnails are THUMB x THUMB pixels
STD_FLOOR = 2.0     # avoids blowing up almost-flat pictures
CHUNK = 200         # how many images are compared against all others at once


# --------------------------------------------------------------------------
def thumbnail(path):
    """Tiny grey version of the picture as a (16, 16) array, or None if unreadable."""
    try:
        with Image.open(path) as img:
            img.draft("L", (128, 128))             # fast decoding for big JPEGs
            small = img.convert("L").resize((THUMB, THUMB), Image.LANCZOS)
            return np.asarray(small, dtype=np.float32)
    except Exception:  # noqa: BLE001
        return None


def eight_views(t):
    """The picture, rotated 0/90/180/270 degrees, and each of those mirrored."""
    views = []
    for flip in (False, True):
        base = t[:, ::-1] if flip else t
        for k in range(4):
            views.append(np.rot90(base, k))
    return views


class UnionFind:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)   # smaller id stays the root


# --------------------------------------------------------------------------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    parser = argparse.ArgumentParser(description="FishCare Stage 2d - similarity groups")
    parser.add_argument("--threshold", type=float, default=0.97,
                        help="similarity (0-1) from which two images count as the same photo")
    args = parser.parse_args()
    thr = args.threshold

    project_root = Path(__file__).resolve().parent.parent
    manifest_path = project_root / "data" / "clean_manifest.csv"
    reports_dir = project_root / "reports"
    if not manifest_path.exists():
        print(f"ERROR: {manifest_path} not found. Run Stage 2c first.")
        sys.exit(1)

    with open(manifest_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    rows.sort(key=lambda r: r["image_id"])
    n_all = len(rows)

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 2d - SIMILARITY GROUPS")
    out(f"Created on : {started:%Y-%m-%d %H:%M:%S}")
    out(f"Images in the clean dataset : {n_all}")
    out(f"Similarity threshold        : {thr}")

    # ---- 1. tiny pictures ---------------------------------------------------
    print(f"Reading {n_all} images (a few minutes, MatsyaDx photos are big) ...")
    thumbs, ok_rows, unreadable = [], [], []
    for i, r in enumerate(rows, start=1):
        t = thumbnail(project_root / r["clean_path"])
        if t is None:
            unreadable.append(r)
        else:
            thumbs.append(t)
            ok_rows.append(r)
        if i % 1000 == 0:
            print(f"  {i}/{n_all}")
    n = len(ok_rows)
    out(f"Images read successfully    : {n}")
    if unreadable:
        out(f"UNREADABLE images           : {len(unreadable)} (each gets its own group)")
        for r in unreadable[:10]:
            out(f"    {r['clean_path']}")

    X = np.empty((n, THUMB * THUMB), dtype=np.float32)      # normal view, normalised
    Y = np.empty((n * 8, THUMB * THUMB), dtype=np.float32)  # 8 views per image
    for i, t in enumerate(thumbs):
        mean, std = t.mean(), max(float(t.std()), STD_FLOOR)
        z = (t - mean) / std
        X[i] = z.ravel()
        for k, v in enumerate(eight_views(z)):
            Y[i * 8 + k] = v.ravel()

    # ---- 2. compare everything with everything ------------------------------
    print("Comparing all images with each other ...")
    classes = [r["fishcare_class"] for r in ok_rows]
    nn_sim = np.zeros(n, dtype=np.float32)
    nn_idx = np.zeros(n, dtype=np.int64)
    pairs_same, pairs_cross = [], []
    for a in range(0, n, CHUNK):
        b = min(a + CHUNK, n)
        s = (X[a:b] @ Y.T) / (THUMB * THUMB)               # (chunk, n*8)
        s = s.reshape(b - a, n, 8).max(axis=2)             # best of the 8 views
        for r_i in range(b - a):
            s[r_i, a + r_i] = -1.0                         # an image is not its own twin
        nn_idx[a:b] = s.argmax(axis=1)
        nn_sim[a:b] = s.max(axis=1)
        for r_i, j in np.argwhere(s >= thr):
            i = a + int(r_i)
            j = int(j)
            if j > i:
                (pairs_same if classes[i] == classes[j] else pairs_cross).append((i, j, float(s[r_i, j])))
        if (a // CHUNK) % 10 == 0:
            print(f"  {b}/{n}")

    # ---- 3. groups ----------------------------------------------------------
    uf = UnionFind([r["image_id"] for r in rows])
    by_name_key = defaultdict(list)
    for r in rows:
        by_name_key[r["group_key"]].append(r["image_id"])
    for ids in by_name_key.values():
        for other in ids[1:]:
            uf.union(ids[0], other)
    name_groups_per_class = {}
    for c in {r["fishcare_class"] for r in rows}:
        name_groups_per_class[c] = len({uf.find(r["image_id"]) for r in rows if r["fishcare_class"] == c})
    for i, j, _s in pairs_same:
        uf.union(ok_rows[i]["image_id"], ok_rows[j]["image_id"])

    roots = sorted({uf.find(r["image_id"]) for r in rows})
    gid = {root: f"g{k:05d}" for k, root in enumerate(roots, start=1)}
    for r in rows:
        r["group_id"] = gid[uf.find(r["image_id"])]
    size_of = Counter(r["group_id"] for r in rows)
    for r in rows:
        r["group_size"] = size_of[r["group_id"]]
        r["nn_similarity"] = ""
        r["nn_image_id"] = ""
        r["cross_class_similar"] = "no"
    index_of = {r["image_id"]: k for k, r in enumerate(ok_rows)}
    for k, r in enumerate(ok_rows):
        r["nn_similarity"] = f"{nn_sim[k]:.4f}"
        r["nn_image_id"] = ok_rows[nn_idx[k]]["image_id"]
    for i, j, _s in pairs_cross:
        ok_rows[i]["cross_class_similar"] = ok_rows[j]["cross_class_similar"] = "yes"

    # ---- 4. report ------------------------------------------------------------
    out.heading("1. HOW SIMILAR IS EACH IMAGE TO ITS CLOSEST NEIGHBOUR?", "-")
    out("(1.00 = same picture. This helps us judge whether the threshold is sensible.)")
    edges = [-1.01, 0.80, 0.85, 0.90, 0.95, 0.97, 0.98, 0.99, 1.01]
    labels = ["below 0.80", "0.80 - 0.85", "0.85 - 0.90", "0.90 - 0.95", "0.95 - 0.97",
              "0.97 - 0.98", "0.98 - 0.99", "0.99 and above"]
    hist, _ = np.histogram(nn_sim, bins=edges)
    for lab, cnt in zip(labels, hist):
        out(f"  {lab:<16}{int(cnt):>7}  images")

    out.heading("2. GROUPS PER CLASS", "-")
    out("'name groups' = Stage 2b (file names).  'final groups' = after picture similarity.")
    out("")
    all_classes = sorted({r["fishcare_class"] for r in rows}, key=str.lower)
    for c in all_classes:
        rs = [r for r in rows if r["fishcare_class"] == c]
        groups = {r["group_id"] for r in rs}
        multi_src = 0
        for g in groups:
            if len({r["source"] for r in rs if r["group_id"] == g}) > 1:
                multi_src += 1
        out(f"{c}")
        out(f"    images: {len(rs):>5}   name groups: {name_groups_per_class[c]:>5}   "
            f"final groups: {len(groups):>5}   groups mixing 2+ datasets: {multi_src}")
    out("")
    out(f"Total images: {n_all}   Total final groups: {len(set(gid.values()))}")

    out.heading("3. GROUP SIZES", "-")
    buckets = Counter()
    for sz in size_of.values():
        buckets["1 image" if sz == 1 else "2-5" if sz <= 5 else "6-20" if sz <= 20 else "more than 20"] += 1
    for k in ("1 image", "2-5", "6-20", "more than 20"):
        out(f"  groups with {k:<13}: {buckets[k]}")
    out("")
    out("Ten largest groups (a very large group can mean the threshold is too low):")
    for g, sz in size_of.most_common(10):
        rs = [r for r in rows if r["group_id"] == g]
        out(f"  {g}: {sz:>4} images, class {rs[0]['fishcare_class']}, "
            f"datasets: {', '.join(sorted({r['source'] for r in rs}))}")

    out.heading("4. SAME PHOTO, DIFFERENT CLASS (not merged, please review)", "-")
    out(f"Pairs with similarity >= {thr} but different classes: {len(pairs_cross)}")
    involved = {i for p in pairs_cross for i in p[:2]}
    out(f"Images involved: {len(involved)}")
    pair_counter = Counter(tuple(sorted((classes[i], classes[j]))) for i, j, _ in pairs_cross)
    if pair_counter:
        out("")
        out("Class pairs most often involved:")
        for (c1, c2), cnt in pair_counter.most_common(10):
            out(f"  {cnt:>5}  {c1}  <->  {c2}")
        out("")
        out("Examples (highest similarity first):")
        for i, j, s in sorted(pairs_cross, key=lambda p: -p[2])[:15]:
            out(f"  {s:.3f}  {classes[i]}: {ok_rows[i]['clean_path']}")
            out(f"         {classes[j]}: {ok_rows[j]['clean_path']}")

    out.heading("5. PAIRS MERGED INTO GROUPS", "-")
    src_pair = Counter()
    for i, j, _s in pairs_same:
        src_pair["same dataset" if ok_rows[i]["source"] == ok_rows[j]["source"] else "different datasets"] += 1
    out(f"Pairs of similar images inside the same class: {len(pairs_same)}")
    for k, v in src_pair.items():
        out(f"  {v:>7}  {k}")

    out.heading("6. WHAT COMES NEXT", "-")
    out("final 'group_id' values are saved in data/clean_manifest_grouped.csv.")
    out("Stage 3 reads that file. The train/test split (Stage 4) will be done BY GROUP so that")
    out("copies of one photo never end up on both sides.")

    # ---- 5. write -------------------------------------------------------------
    fields = list(rows[0].keys())
    with open(project_root / "data" / "clean_manifest_grouped.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"stage2d_groups_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out.lines), encoding="utf-8")
    (project_root / "data" / "inventory").mkdir(parents=True, exist_ok=True)
    (project_root / "data" / "inventory" / "grouping_summary.json").write_text(json.dumps({
        "created": started.isoformat(), "threshold": thr, "images": n_all,
        "final_groups": len(set(gid.values())),
        "cross_class_pairs": len(pairs_cross), "same_class_pairs": len(pairs_same),
    }, indent=2), encoding="utf-8")
    print("\nDone. Files written:")
    print(f"  {project_root / 'data' / 'clean_manifest_grouped.csv'}")
    print(f"  {report_path}")


if __name__ == "__main__":
    main()