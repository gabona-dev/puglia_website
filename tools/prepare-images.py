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
    # original,    output,                 crop,                        widths
    ("poolnight",  "piscina-notte",        (0, .09, 1, .885),           (800, 1600, 2400)),
    ("poolnight",  "piscina-notte-mobile", (.237, .19, .77, .885),      (853,)),
    ("poolnight",  "share",                (0, .2, 1, .9),              (1200,)),
    ("horizon",    "villa-ulivi-mare",     (.235, 0, 1, .915),          (800, 1279, 2000)),
    ("horizon",    "horizon",              (0, .021, .891, .402),       (800, 1490, 2400)),
    ("horizon",    "horizon-tall",         (.53, .021, .891, .402),     (604,)),
    ("terrace",    "terrace",              (.11, .503, .613, .818),     (730, 1400)),
    ("garden",     "garden",               (0, 0, 1, 1),                (800, 1448, 2200)),
    ("pool",       "pool",                 (.329, .646, .668, .903),    (567, 1134)),
    ("facade",     "facade",               (0, .276, 1, .737),          (800, 1448, 2400)),
    ("facade",     "facade-tall",          (.38, .2, .95, .76),         (800, 1200)),
    ("drive",      "drive",                (0, .16, 1, 1),              (640, 1086, 1600)),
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
    limit = im.width * (2 if target == "pool" else 1)
    sizes = [x for x in widths if x <= limit * 1.01] or [im.width]
    if target == "share":   # exactly 1200 x 630
        im, sizes = ImageOps.fit(im, (1200, 630), Image.LANCZOS), [1200]
    for i, x in enumerate(sizes):
        r = im.resize((x, round(im.height * x / im.width)), Image.LANCZOS)
        if target == "share":
            r.save(out / "share.jpg", quality=84, progressive=True); continue
        r.save(out / f"{target}-{x}.webp", quality=74, method=6)
        if i == len(sizes) - 1:
            r.save(out / f"{target}.jpg", quality=80, progressive=True, optimize=True)
    print(target, sizes, im.size)
