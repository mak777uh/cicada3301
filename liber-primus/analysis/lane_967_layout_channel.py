"""Lane 967 - the layout channel: do the pages' own margins carry anything?

The map's decision rule (`WHAT-WE-KNOW` section 5b) says that once the bounded key
spaces close, activity moves off the ciphertext to the *container* - artwork, drop
caps, hint channels. The ledger has no record about the container's geometry: zero
entries mention indentation, zero mention the left margin, zero mention a pixel
channel. Lane 949 closed the *within-line* spacing channel (kerning only, 96 per
cent of pairs within a pixel of the pair mode), but nothing has measured the two
channels a typesetter actually controls at the page level:

    the left margin of each line   - a paragraph indent, or a code?
    the pitch between baselines    - constant leading, or a carrier?

Both are cheap on the renders this project already holds, and both have a decisive
shape: layout steganography makes a quantity take *many* values where typography
makes it take one or two. So the test is a distribution, not a hypothesis - count
the distinct values, their multiplicities and their spread, and see whether either
channel has room to carry anything at all.

    python analysis/lane_967_layout_channel.py [--pages N]
"""

import argparse
import collections
import json
import os
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_967_layout_channel.json")
INK = 128          # the renders are black text on white; 128 sits far above the antialiasing floor
GAP = 12           # rows of white that separate two text lines at 400 dpi


def page_files():
    for sub in ("lp_ext/jpg", "lp_full"):
        d = os.path.join(tempfile.gettempdir(), sub)
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.lower().endswith((".jpg", ".png")):
                    yield os.path.join(sub, name), os.path.join(d, name)


def lines_of(path):
    """(x_min, x_max, y_top, y_bottom) for every text line band on the page"""
    with Image.open(path) as im:
        a = np.asarray(im.convert("L"), dtype=np.uint8)
    ink = a < INK
    rows = ink.sum(axis=1)
    on = rows > 0
    bands, start = [], None
    blank = 0
    for y in range(len(on)):
        if on[y]:
            if start is None:
                start = y
            blank = 0
        elif start is not None:
            blank += 1
            if blank >= GAP:
                bands.append((start, y - blank))
                start = None
    if start is not None:
        bands.append((start, len(on) - 1))
    out = []
    for y0, y1 in bands:
        if y1 - y0 < 20:            # a rule, an ornament or a stray mark, not a text line
            continue
        cols = ink[y0:y1 + 1].sum(axis=0)
        x = np.nonzero(cols > 0)[0]
        if not len(x):
            continue
        out.append((int(x[0]), int(x[-1]), int(y0), int(y1)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=12)
    args = ap.parse_args()

    rows, agg = [], {"left": collections.Counter(), "pitch": collections.Counter(),
                     "right": collections.Counter(), "height": collections.Counter()}
    print("page               lines  modal left  left spread (continuation lines)  modal pitch  pitch mod modal")
    text_pages = 0
    for key, path in page_files():
        ls = lines_of(path)
        if len(ls) < 6:
            rows.append({"page": key, "lines": len(ls), "skipped": True})
            continue
        text_pages += 1
        lefts = [l[0] for l in ls]
        rights = [l[1] for l in ls]
        tops = [l[2] for l in ls]
        heights = [l[3] - l[2] for l in ls]
        pitches = [tops[i + 1] - tops[i] for i in range(len(tops) - 1)]
        mode_left = collections.Counter(lefts).most_common(1)[0][0]
        mode_pitch = collections.Counter(pitches).most_common(1)[0][0]
        # continuation lines: those that follow a line by one leading, so no paragraph space between
        cont = [lefts[i + 1] for i, p in enumerate(pitches) if abs(p - mode_pitch) <= 2]
        resid = [p - mode_pitch for p in pitches if p - mode_pitch > 2]
        for v in lefts:
            agg["left"][v] += 1
        for v in pitches:
            agg["pitch"][v] += 1
        for v in rights:
            agg["right"][v] += 1
        for v in heights:
            agg["height"][v] += 1
        rows.append({"page": key, "lines": len(ls), "mode_left": mode_left, "mode_pitch": mode_pitch,
                     "continuation_lefts": dict(collections.Counter(cont).most_common(5)),
                     "left_spread": [min(cont), max(cont)] if cont else None,
                     "extra_space_residues": dict(collections.Counter(resid).most_common(6))})
        print("  %-16s %4d  %6d      %-28s %6d      %s" % (
            key, len(ls), mode_left,
            ("%d..%d (%d lines)" % (min(cont), max(cont), len(cont))) if cont else "-",
            mode_pitch, dict(collections.Counter(resid).most_common(5))), flush=True)
    print("\ntext pages found: %d" % text_pages)

    left = agg["left"]
    pitch = agg["pitch"]
    spreads = [r["left_spread"] for r in rows if isinstance(r.get("left_spread"), list)]
    worst = max((b - a) for a, b in spreads) if spreads else None
    res = {"lane": "967", "pages": rows,
           "aggregate": {k: {"distinct": len(v), "top": v.most_common(8)} for k, v in agg.items()},
           "text_pages": text_pages,
           "worst_continuation_left_spread_px": worst,
           "pitch_looks_constant": bool(len(pitch) and (max(pitch.values()) / sum(pitch.values())) > 0.9)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
