"""Lane 942 - an instrument for reading the render, and the first measurement it makes: visual doublets per page.

The one check nobody has done on this corpus is glyph by glyph: the 86 adjacent repeats are the load-bearing evidence for the repair model, and they have
only ever been checked in the *transcription*. The renders cannot give a second capture - one lineage, `K-EXT-52` - but the single render is still
independent evidence about the *transcription*, and reading it needs an instrument that does not exist here yet. This lane builds the first half of it
and measures what it can measure without any alignment.

What it does on a page image, with no model of the text at all:

    1. binarise, and find text lines as runs of the row-ink profile
    2. inside each line, find glyph runs as runs of the column-ink profile, and separate merged pairs by the deepest column-profile minimum
    3. for each glyph, cut its bitmap and compare it with its right neighbour: two runs whose bitmaps coincide above a threshold are a *visual doublet*
    4. report glyphs per line, the width histogram, how many runs needed splitting - and the page's visual-doublet count

The last number is the one that matters: the transcription gives a per-page doublet count for every page of the corpus, and the render gives this. If the
two agree as multisets, the 86 are confirmed on the page files; if they do not, the transcription is wrong somewhere and the filter model moves.

    python analysis/lane_942_glyph_reader.py --image <page.jpg> [...]
    python analysis/lane_942_glyph_reader.py --image /tmp/lp_jpg/16.jpg --image /tmp/lp_jpg/55.jpg
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_942_glyph_reader.json")
INK = 128
MIN_LINE_INK = 2
MIN_RUN_WIDTH = 14
SPLIT_MIN_PROMINENCE = 0.06          # a cut needs a column at or below 6 % of the line height, and both halves >= MIN_RUN_WIDTH
SAME_GLYPH_IOU = 0.86


def runs(mask):
    """(start, end) pairs of True runs in a 1-D boolean array."""
    idx = np.where(mask)[0]
    if not len(idx):
        return []
    out, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i > p + 1:
            out.append((s, p))
            s = i
        p = i
    out.append((s, p))
    return out


def lines_of(ink):
    rows = ink.sum(axis=1)
    out = []
    for r0, r1 in runs(rows > MIN_LINE_INK):
        if r1 - r0 + 1 >= 20:
            out.append((r0, r1))
    return out


def glyph_boxes(ink, line):
    """Glyph boxes in one line, splitting runs at a deep column-profile minimum."""
    r0, r1 = line
    seg = ink[r0:r1 + 1]
    height = seg.shape[0]
    col = seg.sum(axis=0)
    boxes = []
    for c0, c1 in runs(col > 0):
        width = c1 - c0 + 1
        if width < MIN_RUN_WIDTH:
            boxes.append((c0, c1, 1))
            continue
        # split at interior minima that fall low enough to be a gap
        cuts = []
        for x in range(c0 + MIN_RUN_WIDTH, c1 - MIN_RUN_WIDTH + 1):
            v = col[x]
            if v <= SPLIT_MIN_PROMINENCE * height and v <= col[x - 1] and v <= col[x + 1]:
                if not cuts or x - cuts[-1] > MIN_RUN_WIDTH:
                    cuts.append(x)
        if not cuts:
            boxes.append((c0, c1, 1))
        else:
            prev = c0
            parts = 1
            for x in cuts + [c1 + 1]:
                boxes.append((prev, x - 1, 0))
                prev = x
                parts += 1
    return boxes, col


def iou(a, b):
    """IoU of two glyph bitmaps, aligned on their bounding boxes and resized to a common shape."""
    ha, wa = a.shape
    hb, wb = b.shape
    h, w = max(ha, hb), max(wa, wb)
    def pad(x):
        y = np.zeros((h, w), bool)
        y[:x.shape[0], :x.shape[1]] = x
        return y
    A, B = pad(a), pad(b)
    inter = (A & B).sum()
    union = (A | B).sum()
    return float(inter) / union if union else 0.0


def read_page(path):
    img = np.asarray(Image.open(path).convert("L"))
    ink = img < INK
    lines = lines_of(ink)
    per_line, glyphs, splits, widths = [], [], 0, []
    visual_doublets = []
    for li, line in enumerate(lines):
        r0, r1 = line
        boxes, _ = glyph_boxes(ink, line)
        n_split = sum(1 for b in boxes if b[2] == 0)
        splits += n_split
        per_line.append(len(boxes))
        bitmaps = []
        for c0, c1, whole in boxes:
            bm = ink[r0:r1 + 1, c0:c1 + 1]
            bitmaps.append(bm)
            widths.append(c1 - c0 + 1)
        glyphs.extend(bitmaps)
        for k in range(len(bitmaps) - 1):
            if abs(bitmaps[k].shape[1] - bitmaps[k + 1].shape[1]) > 6:
                continue
            v = iou(bitmaps[k], bitmaps[k + 1])
            if v >= SAME_GLYPH_IOU:
                visual_doublets.append({"line": li, "index": k, "iou": round(v, 3),
                                        "x": int(boxes[k][0]), "width": int(bitmaps[k].shape[1])})
    widths = np.asarray(widths)
    return {"image": os.path.basename(path), "lines": len(lines), "glyphs": int(widths.size),
            "glyphs_per_line": per_line, "split_runs": splits,
            "width_median": float(np.median(widths)), "width_p05": float(np.percentile(widths, 5)),
            "width_p95": float(np.percentile(widths, 95)),
            "visual_doublets": visual_doublets, "visual_doublet_count": len(visual_doublets)}


def main():
    paths = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--image"]
    if not paths:
        raise SystemExit("give at least one --image")
    out = {"pages": [read_page(p) for p in paths]}
    json.dump(out, open(OUT, "w"), indent=1)
    for r in out["pages"]:
        print("%-10s lines %2d, glyphs %4d, splits %3d, width median %.0f [p05 %.0f, p95 %.0f], visual doublets %d"
              % (r["image"], r["lines"], r["glyphs"], r["split_runs"], r["width_median"], r["width_p05"], r["width_p95"],
                 r["visual_doublet_count"]))
        print("           glyphs per line: %s" % r["glyphs_per_line"][:14])


if __name__ == "__main__":
    main()
