"""
FishCare - Stage 2e: Final manifest + visual check of the groups
================================================================

Input : data/clean_manifest_grouped.csv   (made by Stage 2d)

What this program does
----------------------
1. Finds images that look like the SAME photo but carry DIFFERENT class labels
   (flagged in Stage 2d as cross_class_similar = yes).
2. Leaves out the WHOLE GROUP of every flagged image. Reason: if one photo has two
   labels, at least one label is wrong, and its copies carry the same wrong label.
   (The image files stay in data/clean - only the manifest changes.)
3. Writes the manifest that Stage 3 will use:
       data/clean_manifest_final.csv
   and the list of left-out images:
       data/excluded_conflict_images.csv
4. Writes data/group_preview.html. Open it in your browser to CHECK with your own
   eyes that images placed in one group really are the same photo.

Only reads the clean dataset. Nothing is deleted.
"""

import csv
import html
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from stage1_inspect_datasets import Report

MAX_PER_GROUP = 6


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data"
    grouped_path = data_dir / "clean_manifest_grouped.csv"
    if not grouped_path.exists():
        print(f"ERROR: {grouped_path} not found. Run Stage 2d first.")
        sys.exit(1)

    with open(grouped_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    fields = list(rows[0].keys())

    out = Report()
    started = datetime.now()
    out.heading("FISHCARE - STAGE 2e - FINAL MANIFEST")
    out(f"Created on : {started:%Y-%m-%d %H:%M:%S}")

    # ---- 1. drop groups that contain a cross-class conflict -----------------
    flagged = [r for r in rows if r["cross_class_similar"] == "yes"]
    bad_groups = {r["group_id"] for r in flagged}
    dropped = [r for r in rows if r["group_id"] in bad_groups]
    kept = [r for r in rows if r["group_id"] not in bad_groups]

    out.heading("1. SAME PHOTO UNDER TWO CLASSES", "-")
    out(f"Flagged images (Stage 2d)           : {len(flagged)}")
    out(f"Groups containing a flagged image   : {len(bad_groups)}")
    out(f"Images left out with those groups   : {len(dropped)}")
    drop_by_class = Counter(r["fishcare_class"] for r in dropped)
    for c, n in sorted(drop_by_class.items()):
        out(f"    {n:>5}  {c}")

    # ---- 2. result ---------------------------------------------------------
    out.heading("2. FINAL DATASET (what Stage 3 will use)", "-")
    out("'groups' = estimated different photos after picture-similarity grouping.")
    out("")
    classes = sorted({r["fishcare_class"] for r in rows}, key=str.lower)
    for c in classes:
        rs = [r for r in kept if r["fishcare_class"] == c]
        groups = {r["group_id"] for r in rs}
        srcs = Counter(r["source"] for r in rs)
        note = "   <-- very few different photos" if len(groups) < 100 else ""
        out(f"{c}")
        out(f"    images: {len(rs):>5}   groups: {len(groups):>4}{note}")
        out("    from: " + ", ".join(f"{s} {n}" for s, n in sorted(srcs.items())))
    out("")
    out(f"Total images: {len(kept)}   Total groups: {len({r['group_id'] for r in kept})}   "
        f"Classes: {len({r['fishcare_class'] for r in kept})}")

    # ---- 3. write files -----------------------------------------------------
    with open(data_dir / "clean_manifest_final.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)
    with open(data_dir / "excluded_conflict_images.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(dropped)

    # ---- 4. preview page -----------------------------------------------------
    rng = random.Random(7)
    by_group = defaultdict(list)
    for r in rows:
        by_group[r["group_id"]].append(r)

    def block(title, explain, group_ids):
        parts = [f"<h2>{html.escape(title)}</h2><p>{html.escape(explain)}</p>"]
        for g in group_ids:
            members = by_group[g]
            srcs = ", ".join(sorted({m["source"] for m in members}))
            classes_here = ", ".join(sorted({m["fishcare_class"] for m in members}))
            parts.append(f"<h3>{g} &mdash; {len(members)} images &mdash; {html.escape(classes_here)} "
                         f"&mdash; {html.escape(srcs)}</h3><div>")
            for m in members[:MAX_PER_GROUP]:
                rel = m["clean_path"][len("data/"):] if m["clean_path"].startswith("data/") else m["clean_path"]
                parts.append(f"<img src='{quote(rel)}' title='{html.escape(m['image_id'])}'>")
            parts.append("</div>")
        return "\n".join(parts)

    def sample(ids, k):
        ids = sorted(ids)
        return rng.sample(ids, min(k, len(ids)))

    matsya = [g for g, ms in by_group.items()
              if ms[0]["source"] == "matsyadx_bd" and 2 <= len(ms) <= 12]
    mixed = [g for g, ms in by_group.items() if len({m["source"] for m in ms}) > 1]
    biggest = [g for g, _n in Counter({g: len(ms) for g, ms in by_group.items()}).most_common(4)]

    page = ["<html><head><meta charset='utf-8'><title>FishCare group preview</title>",
            "<style>body{font-family:sans-serif} img{height:150px;margin:3px;border:1px solid #888}"
            "h3{margin-bottom:2px;font-size:14px}</style></head><body>",
            "<h1>FishCare - do the images in each row show the same photo?</h1>",
            "<p>Each row is ONE group. Question for every row: are these copies/near-copies of one "
            "photo (same fish, same moment)? Or are they clearly different fish?</p>"]
    page.append(block("A. Groups with the same photo under two classes (left out of the final dataset)",
                      "These rows show what the conflict is.", sorted(bad_groups)))
    page.append(block("B. Random MatsyaDx groups (2-12 images)",
                      "Are these the same fish photographed several times, or different fish?",
                      sample(matsya, 10)))
    page.append(block("C. Groups that mix two datasets",
                      "Same photo found in two different datasets.", sample(mixed, 8)))
    page.append(block("D. The biggest groups",
                      "Only the first images of each group are shown. Do they look like the same photo?",
                      biggest))
    page.append("</body></html>")
    (data_dir / "group_preview.html").write_text("\n".join(page), encoding="utf-8")

    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"stage2e_final_{started:%Y%m%d_%H%M%S}.txt"
    report_path.write_text("\n".join(out.lines), encoding="utf-8")
    print(f"\nDone. Files written:")
    print(f"  {data_dir / 'clean_manifest_final.csv'}")
    print(f"  {data_dir / 'excluded_conflict_images.csv'}")
    print(f"  {data_dir / 'group_preview.html'}   <- open this in your browser")
    print(f"  {report_path}")


if __name__ == "__main__":
    main()