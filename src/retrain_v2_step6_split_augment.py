"""
FishCare retrain v2 - Step 6
Split unique photo groups, then augment training photos only until 80k train files.
Test photos stay original.
"""

from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parent.parent
UNIQUE = ROOT / "data" / "inventory" / "step5_unique_photos.csv"
SPLIT_CSV = ROOT / "data" / "splits" / "split_v2.csv"
AUG_DIR = ROOT / "data" / "train_aug_v2"
TRAIN_MANIFEST = ROOT / "data" / "inventory" / "step6_train_manifest.csv"
TEST_MANIFEST = ROOT / "data" / "inventory" / "step6_test_manifest.csv"
SUMMARY = ROOT / "data" / "inventory" / "step6_split_augment_summary.json"
REPORT = ROOT / "reports" / "stage6_split_augment_20261228.txt"
TARGET_TRAIN = 80000
SEED = 42


def split_groups(rows):
    by_class = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_class[r["fishcare_class"]][r["group_id"]].append(r)

    rng = random.Random(SEED)
    assignment = {}
    notes = []
    for cls, groups in sorted(by_class.items()):
        gids = sorted(groups)
        rng.shuffle(gids)
        n = len(gids)
        if n == 1:
            n_test = 0
            notes.append(f"{cls}: only 1 photo group, kept in train, no test photos")
        elif n < 5:
            n_test = 1
            notes.append(f"{cls}: only {n} photo groups, 1 group held out for test")
        else:
            n_test = max(1, round(n * 0.20))
            if n_test >= n:
                n_test = n - 1
        test_ids = set(gids[:n_test])
        for gid in gids:
            assignment[gid] = "test" if gid in test_ids else "train"
    return assignment, notes


def shrink(img: Image.Image, max_side: int = 256) -> Image.Image:
    img = img.convert("RGB")
    w, h = img.size
    scale = max_side / max(w, h)
    if scale < 1:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BILINEAR)
    return img


def augment_image(img: Image.Image, kind: int) -> Image.Image:
    img = shrink(img)
    if kind == 0:
        return ImageOps.mirror(img)
    if kind == 1:
        return ImageOps.flip(img)
    if kind == 2:
        return img.rotate(90, expand=True)
    if kind == 3:
        return img.rotate(180, expand=True)
    if kind == 4:
        return ImageEnhance.Brightness(img).enhance(0.85)
    if kind == 5:
        return ImageEnhance.Brightness(img).enhance(1.15)
    if kind == 6:
        return ImageEnhance.Contrast(img).enhance(1.15)
    # small crop
    w, h = img.size
    dx, dy = max(1, w // 20), max(1, h // 20)
    cropped = img.crop((dx, dy, w - dx, h - dy))
    return cropped.resize((w, h), Image.BILINEAR)


def main() -> None:
    rows = list(csv.DictReader(UNIQUE.open(encoding="utf-8")))
    assignment, notes = split_groups(rows)
    for r in rows:
        r["split"] = assignment[r["group_id"]]

    train_unique = [r for r in rows if r["split"] == "train"]
    test_unique = [r for r in rows if r["split"] == "test"]

    # leak check
    train_g = {r["group_id"] for r in train_unique}
    test_g = {r["group_id"] for r in test_unique}
    assert not (train_g & test_g)

    SPLIT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with SPLIT_CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=[
                "file_path", "group_id", "fishcare_class", "source_folder",
                "sha256", "copy_kind", "split",
            ],
        )
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in w.fieldnames})

    # train manifest starts with unique train originals
    train_rows = []
    for i, r in enumerate(train_unique, start=1):
        train_rows.append({
            "image_id": f"tr{i:06d}",
            "file_path": r["file_path"],
            "group_id": r["group_id"],
            "fishcare_class": r["fishcare_class"],
            "source_folder": r["source_folder"],
            "split": "train",
            "is_augmented": "0",
            "aug_of": "",
        })

    AUG_DIR.mkdir(parents=True, exist_ok=True)
    need = max(0, TARGET_TRAIN - len(train_rows))
    print(f"unique train photos: {len(train_unique)}; need {need} augmented train files to reach {TARGET_TRAIN}", flush=True)

    rng = random.Random(SEED + 7)
    made = 0
    failures = 0
    # cycle through train unique photos
    idx = 0
    while made < need and train_unique:
        src = train_unique[idx % len(train_unique)]
        kind = made % 8
        idx += 1
        out_name = f"aug_{made+1:06d}.jpg"
        out_path = AUG_DIR / out_name
        try:
            with Image.open(src["file_path"]) as im:
                aug = augment_image(im, kind)
                aug.save(out_path, format="JPEG", quality=90)
        except Exception:
            failures += 1
            continue
        made += 1
        train_rows.append({
            "image_id": f"aug{made:06d}",
            "file_path": str(out_path),
            "group_id": src["group_id"],
            "fishcare_class": src["fishcare_class"],
            "source_folder": src["source_folder"],
            "split": "train",
            "is_augmented": "1",
            "aug_of": src["file_path"],
        })
        if made % 5000 == 0:
            print(f"  augmented {made}/{need}", flush=True)

    test_rows = []
    for i, r in enumerate(test_unique, start=1):
        test_rows.append({
            "image_id": f"te{i:06d}",
            "file_path": r["file_path"],
            "group_id": r["group_id"],
            "fishcare_class": r["fishcare_class"],
            "source_folder": r["source_folder"],
            "split": "test",
            "is_augmented": "0",
            "aug_of": "",
        })

    fields = ["image_id", "file_path", "group_id", "fishcare_class", "source_folder", "split", "is_augmented", "aug_of"]
    with TRAIN_MANIFEST.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(train_rows)
    with TEST_MANIFEST.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(test_rows)

    def class_split_counts(part):
        c_img = Counter(r["fishcare_class"] for r in part)
        c_grp = defaultdict(set)
        for r in part:
            c_grp[r["fishcare_class"]].add(r["group_id"])
        return {cls: {"images": c_img[cls], "groups": len(c_grp[cls])} for cls in sorted(c_img)}

    summary = {
        "created": datetime.now().isoformat(timespec="seconds"),
        "unique_photos": len(rows),
        "train_unique": len(train_unique),
        "test_unique": len(test_unique),
        "train_groups": len(train_g),
        "test_groups": len(test_g),
        "augmented_train_files": made,
        "train_files_total": len(train_rows),
        "target_train": TARGET_TRAIN,
        "augment_failures": failures,
        "train_by_class_unique": class_split_counts(train_unique),
        "test_by_class": class_split_counts(test_unique),
        "notes": notes,
        "test_augmented": 0,
    }
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        "FishCare step 6: split by photo group, augment train only",
        f"Created: {summary['created']}",
        "",
        f"Unique photos: {len(rows)}",
        f"Train unique photos: {len(train_unique)} in {len(train_g)} groups",
        f"Test unique photos: {len(test_unique)} in {len(test_g)} groups",
        f"Augmented train files written: {made}",
        f"Train files total: {len(train_rows)} (target {TARGET_TRAIN})",
        f"Test files: {len(test_rows)} original photos, 0 augmented",
        f"Augment failures: {failures}",
        "",
        "Class split (unique photos / groups)",
    ]
    classes = sorted({r["fishcare_class"] for r in rows})
    for cls in classes:
        tr = [r for r in train_unique if r["fishcare_class"] == cls]
        te = [r for r in test_unique if r["fishcare_class"] == cls]
        lines.append(
            f"  {cls}: train {len(tr)} photos / {len({r['group_id'] for r in tr})} groups; "
            f"test {len(te)} photos / {len({r['group_id'] for r in te})} groups"
        )
    lines.append("")
    lines.append("Notes")
    for n in notes:
        lines.append(f"- {n}")
    lines.append("- No photo group is on both sides of the split.")
    lines.append("- Test photos were not augmented.")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
