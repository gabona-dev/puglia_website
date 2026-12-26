"""Optional helper: turns your original photographs into the web files the site uses.

  pip install pillow
  python tools/prepare-images.py path/to/folder-with-originals

Name the originals as in SOURCES. Each entry lists: original file, output name,
crop (left, top, right, bottom as fractions of the image) and output widths.
Change a crop if your new photograph is framed differently.
"""
import sys
from pathlib import Path
from PIL import Image, ImageOps

SOURCES = [
    # original,  output name,                 crop,                       widths
    ("poolnight", "piscina-notte",           (0, .09, 1, .885),          (800, 1600, 2400)),
    ("poolnight", "piscina-notte-mobile",    (.237, .19, .77, .885),     (853,)),
    ("facade",  "villa-notte",               (0, .3, 1, .72),            (800, 1448, 2400)),
    ("facade",  "villa-notte-mobile",        (.38, .26, .95, .74),       (800,)),
    ("horizon", "villa-ulivi-mare",          (.235, 0, 1, .915),         (800, 1279, 2000)),
    ("horizon", "ulivi-adriatico",           (0, .021, .891, .402),      (800, 1490, 2400)),
    ("horizon", "ulivi-adriatico-mobile",    (.5, .021, .891, .402),     (653,)),
    ("pool",    "villa-piscina",             (.036, .297, .958, .76),    (800, 1540, 2400)),
    ("pool",    "villa-piscina-mobile",      (.27, .37, .745, .765),     (793,)),
    ("garden",  "giardino-tramonto",         (.112, .25, 1, .78),        (800, 1286, 2200)),
    ("garden",  "giardino-tramonto-mobile",  (.25, .2, .82, .78),        (800,)),
    ("drive",   "viale-ulivi",               (0, .44, 1, .82),           (800, 1086, 2000)),
    ("drive",   "viale-ulivi-mobile",        (.12, .4, .9, .84),         (800,)),
    ("pool",    "piscina-ghiaia",            (.329, .646, .668, .903),   (567, 1134)),
    ("poolnight", "share",                   (0, .2, 1, .9),           (1200,)),
]
out = Path(__file__).resolve().parent.parent / "assets" / "images"
src = Path(sys.argv[1])
for name, target, box, widths in SOURCES:
    path = next(iter(sorted(src.glob(name + ".*"))), None)
    if not path:
        print("skipped", target, "- no original named", name); continue
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w, h = im.size
    im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
    # Never enlarge, except the small pool detail, which gets one 2x version.
    limit = im.width * (2 if target == "piscina-ghiaia" else 1)
    sizes = [x for x in widths if x <= limit * 1.01] or [im.width]
    for i, x in enumerate(sizes):
        if target == "share":   # exactly 1200 x 630
            im = ImageOps.fit(im, (1200, 630), Image.LANCZOS)
        r = im.resize((x, round(im.height * x / im.width)), Image.LANCZOS)
        if target == "share":
            r.save(out / "share.jpg", quality=84, progressive=True); continue
        r.save(out / f"{target}-{x}.webp", quality=74, method=6)
        if i == len(sizes) - 1:
            r.save(out / f"{target}.jpg", quality=80, progressive=True, optimize=True)
    print(target, sizes, im.size)

# Sizes for tools/build.py
import json
info = {}
for f in sorted(out.glob("*.jpg")):
    n = f.stem
    if n.endswith("-mobile") or n == "share":
        continue
    w, h = Image.open(f).size
    widths = sorted(int(p.stem.rsplit("-", 1)[1]) for p in out.glob(n + "-[0-9]*.webp"))
    info[n] = {"w": w, "h": h, "widths": widths}
    phone = out / (n + "-mobile.jpg")
    if phone.exists():
        info[n]["phone"] = list(Image.open(phone).size)
(out.parent.parent / "tools" / "images.json").write_text(json.dumps(info, indent=1))
