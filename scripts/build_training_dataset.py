import random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "source_photos"
OUT = ROOT / "data" / "training_dataset_v7"
OLD = RAW / "original"
NEW = RAW / "added_later"
GROUPS = {
    "APC": [OLD / "APC", NEW / "APC"],
    "IFV": [OLD / "IFV", NEW / "IFV"],
    "Tanks": [OLD / "Tanks", NEW / "Tanks"],
    "Background": [OLD / "Background"],
}
DUPLICATES = {"APC24", "APC29", "APC34", "IFV55", "Tank38", "Tank75"}
SKIP = {"APC17"}
VAL_FRACTION = 0.25
IMG_EXT = {".jpg", ".jpeg", ".png"}
MIN_PIECE = 0.18
MIN_KEEP = 0.6
DRY = "--dry" in sys.argv


def seams(g, axis):
    a = g if axis == 1 else g.T
    n = a.shape[1]
    diff = np.median(np.abs(np.diff(a, axis=1)), axis=0)
    std = a.std(axis=0)
    cuts = []
    base = np.median(diff) + 1e-6
    for x in np.where((diff > max(20, 8 * base)))[0]:
        cuts.append((x + 1, x + 1))
    flat = std < 3
    x = 0
    while x < n:
        if flat[x]:
            s = x
            while x < n and flat[x]:
                x += 1
            if s > 0 and x < n and x - s >= 2:
                cuts.append((s, x))
        x += 1
    pieces, start = [], 0
    for s, e in sorted(cuts):
        if s - start >= MIN_PIECE * n and n - e >= MIN_PIECE * n:
            pieces.append((start, s)); start = e
    pieces.append((start, n))
    return pieces


def split_image(img, depth=0):
    g = np.asarray(img.convert("L"), dtype=np.float32)
    W, H = img.size
    out = []
    for x0, x1 in seams(g, 1):
        for y0, y1 in seams(g[:, x0:x1], 0):
            if (x1 - x0, y1 - y0) != (W, H) and depth < 2:
                sub = split_image(img.crop((x0, y0, x1, y1)), depth + 1)
                out += [(x0 + a, y0 + b, x0 + c, y0 + d) for a, b, c, d in sub]
            else:
                out.append((x0, y0, x1, y1))
    return out


def read_boxes(txt, W, H):
    boxes = []
    if txt.exists():
        for l in txt.read_text().split("\n"):
            p = l.split()
            if len(p) == 5:
                c, x, y, w, h = int(p[0]), *map(float, p[1:])
                boxes.append((c, (x - w / 2) * W, (y - h / 2) * H, (x + w / 2) * W, (y + h / 2) * H))
    return boxes


def cut(img, boxes):
    frames = split_image(img)
    if len(frames) < 2:
        return None
    res = [[f, []] for f in frames]
    for c, bx0, by0, bx1, by1 in boxes:
        area = (bx1 - bx0) * (by1 - by0)
        best = None
        for r in res:
            x0, y0, x1, y1 = r[0]
            ix0, iy0, ix1, iy1 = max(bx0, x0), max(by0, y0), min(bx1, x1), min(by1, y1)
            inter = max(0, ix1 - ix0) * max(0, iy1 - iy0)
            if inter / area >= MIN_KEEP:
                best = (r, (c, ix0, iy0, ix1, iy1))
            elif inter / area > 0.1:
                return None
        if best is None:
            return None
        best[0][1].append(best[1])
    return res


def yolo(boxes, x0, y0, W, H):
    return "".join(f"{c} {((a + b) / 2 - x0) / W:.6f} {((d + e) / 2 - y0) / H:.6f} {(b - a) / W:.6f} {(e - d) / H:.6f}\n"
                   for c, a, d, b, e in boxes)


if OUT.exists() and not DRY:
    sys.exit(f"{OUT} already exists, remove it first")
random.seed(0)
stats, review_empty, review_cut = {}, [], []
for group, dirs in GROUPS.items():
    imgs = sorted(f for d in dirs for f in d.iterdir() if f.suffix.lower() in IMG_EXT and f.stem not in DUPLICATES)
    random.shuffle(imgs)
    k = round(len(imgs) * VAL_FRACTION)
    for i, src in enumerate(imgs):
        part = "val" if i < k else "train"
        if src.stem in SKIP:
            continue
        img = Image.open(src).convert("RGB")
        W, H = img.size
        boxes = read_boxes(src.with_suffix(".txt"), W, H)
        pieces = cut(img, boxes) if group != "Background" else None
        if pieces is None:
            pieces = [[(0, 0, W, H), boxes]]
        else:
            review_cut.append((src, pieces))
        n_out = 0
        for j, ((x0, y0, x1, y1), bxs) in enumerate(pieces):
            name = src.stem if len(pieces) == 1 else f"{src.stem}_f{j + 1}"
            if len(pieces) > 1 and not bxs:
                review_empty.append(f"{src.stem}_f{j + 1}")
                continue
            n_out += 1
            if DRY:
                continue
            (OUT / "images" / part).mkdir(parents=True, exist_ok=True)
            (OUT / "labels" / part).mkdir(parents=True, exist_ok=True)
            img.crop((x0, y0, x1, y1)).save(OUT / "images" / part / f"{name}.jpg", quality=95)
            (OUT / "labels" / part / f"{name}.txt").write_text(yolo(bxs, x0, y0, x1 - x0, y1 - y0))
        s = stats.setdefault(group, {"train": [0, 0], "val": [0, 0]})
        s[part][0] += 1; s[part][1] += n_out

for g, s in stats.items():
    print(f"{g:10s} train: {s['train'][0]} photos -> {s['train'][1]} images | val: {s['val'][0]} photos -> {s['val'][1]} images")
print("collages cut:", len(review_cut), "| empty frames left out:", len(review_empty))

if not DRY:
    (OUT / "data.yaml").write_text(
        "train: images/train\nval: images/val\nnames:\n"
        "  0: Infantry Fighting Vehicles\n  1: Tanks\n  2: Armoured Personnel Carries\n")
    rev = OUT / "_review"; rev.mkdir(exist_ok=True)
    colors = {0: "lime", 1: "red", 2: "cyan"}
    tiles = []
    for src, pieces in review_cut:
        img = Image.open(src).convert("RGB"); d = ImageDraw.Draw(img); lw = max(3, img.width // 200)
        for (x0, y0, x1, y1), bxs in pieces:
            d.rectangle([x0, y0, x1 - 1, y1 - 1], outline="yellow", width=lw)
            if not bxs:
                d.line([x0, y0, x1, y1], fill="yellow", width=lw); d.line([x0, y1, x1, y0], fill="yellow", width=lw)
            for c, a, b, e, f in bxs:
                d.rectangle([a, b, e, f], outline=colors[c], width=lw)
        img.thumbnail((480, 480)); t = Image.new("RGB", (480, 500)); t.paste(img); ImageDraw.Draw(t).text((4, 484), src.stem, fill="white")
        tiles.append(t)
    for p in range(0, len(tiles), 24):
        chunk = tiles[p:p + 24]; sheet = Image.new("RGB", (4 * 480, ((len(chunk) + 3) // 4) * 500))
        for i, t in enumerate(chunk):
            sheet.paste(t, ((i % 4) * 480, (i // 4) * 500))
        sheet.save(rev / f"collages_{p // 24 + 1}.jpg", quality=85)
    (rev / "empty_frames.txt").write_text("\n".join(review_empty) + "\n")

