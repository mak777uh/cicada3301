"""Lane 968 - the drawn element left of the measure: ornament, or channel?

Lane 967 closed the layout channel with one number - the left margin is 601 px with
a one-pixel spread over continuation lines - and left exactly one thing open: on
four pages something is drawn at x = 65, far left of the 601-px measure, and a
drawn element is not transcribed text, so the transcription cannot tell us what it
is and the ledger has never looked.

Two readings, and they separate cleanly:

    decoration      one ornament, reproduced identically wherever it appears, so
                    its size and shape are the same to the pixel on every page
    channel         elements that differ page to page - a series of distinct
                    symbols, or one symbol whose position or size is varied

So this lane finds every connected ink component that lies wholly left of the text
measure on every page of the drop, and reports what they are: how many, on how many
pages, their sizes, and whether the sizes repeat to the pixel.

    python analysis/lane_968_ornaments.py
"""

import collections
import json
import os
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_968_ornaments.json")
INK = 128
MEASURE = 560          # everything whose ink ends left of this is outside the text block


def page_files():
    for sub in ("lp_ext/jpg", "lp_full"):
        d = os.path.join(tempfile.gettempdir(), sub)
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.lower().endswith((".jpg", ".png")):
                    yield "%s/%s" % (sub, name), os.path.join(d, name)


def left_components(path, min_area=40):
    with Image.open(path) as im:
        a = np.asarray(im.convert("L"), dtype=np.uint8)
    ink = a < INK
    ink[:, MEASURE:] = False                     # keep only what sits outside the measure
    lab, n = ndimage.label(ink)
    out = []
    if not n:
        return out
    objs = ndimage.find_objects(lab)
    areas = ndimage.sum(ink, lab, index=range(1, n + 1))
    for i, sl in enumerate(objs):
        if sl is None or areas[i] < min_area:
            continue
        y0, y1 = sl[0].start, sl[0].stop
        x0, x1 = sl[1].start, sl[1].stop
        if x0 >= MEASURE:
            continue
        out.append({"x0": int(x0), "x1": int(x1), "y0": int(y0), "y1": int(y1),
                    "w": int(x1 - x0), "h": int(y1 - y0), "area": int(areas[i])})
    return out


def main():
    pages = []
    sizes = collections.Counter()
    for key, path in page_files():
        comps = left_components(path)
        if not comps:
            continue
        big = [c for c in comps if c["area"] >= 200]
        pages.append({"page": key, "components": len(comps), "big": big})
        for c in big:
            sizes[(c["w"], c["h"])] += 1
        print("  %-18s %2d components, %2d above 200 px: %s" % (
            key, len(comps), len(big),
            "; ".join("%dx%d at (%d,%d) area %d" % (c["w"], c["h"], c["x0"], c["y0"], c["area"])
                      for c in big[:3])), flush=True)

    print("\npages with such a component: %d" % len(pages))
    print("distinct (width, height) among the large ones: %d" % len(sizes))
    for size, k in sizes.most_common(10):
        print("   %sx%s px  x%d" % (size[0], size[1], k))
    res = {"lane": "968", "pages_with_components": len(pages), "pages": pages,
           "sizes": {"%dx%d" % s: k for s, k in sizes.items()}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
