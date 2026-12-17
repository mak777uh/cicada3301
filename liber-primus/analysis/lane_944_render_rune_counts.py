"""Lane 944 - read every onion render page, separate runes from word marks, and pair pages.

Lane 942 built a glyph reader that reads a page without any text model, and it
reported 331 glyphs on render page 16.  That number blocked the check the two
audits asked for: 331 is above the longest page of the transcription (277), so
no render page could be matched to a corpus page by length, and the 86 adjacent
repeats could not be verified on the files.

The block was an artefact of the box list, and this lane measures it.  On page 16
the glyph widths are not one population but two, with nothing in between:

    8-12 px     73 boxes     (the word marks: the dot and the dash)
    32-60 px   237 boxes     (the runes)
    60-400 px   21 boxes     (the tall or wide runes, and line-leading marks)

Counting the runes only, page 16 carries 258 glyphs - inside the transcription's
page-length range (66-277, mean 235.6), not outside it.  So the reader was right
and the comparison was wrong: the page count that must be matched to a corpus
page is the wide-glyph count, not the total.

What this lane then does, over all 58 pages of the 2014 onion set:

1. counts wide glyphs (runes) and narrow glyphs (word marks) per page, and the
   number of lines, so the transcription's page lengths have something to be
   matched against that is measured the same way;
2. counts visual doublets - two neighbouring runes whose bitmaps reach IoU 0.86 -
   which is the quantity the 86 transcription doublets are supposed to be;
3. pairs render pages to corpus pages by dynamic programming on the rune counts
   (a monotone alignment, gaps allowed on both sides), which needs no page
   numbering - the render's numbering is not the transcription's (`K-COR-94`);
4. reports, for every paired page, the transcription's doublet count beside the
   render's visual-doublet count.  That is the check neither audit could run and
   that every downstream lane assumed.

    python analysis/lane_944_render_rune_counts.py --dir /path/to/jpg
"""

import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lane_942_glyph_reader as g
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_944_render_rune_counts.json")
NARROW = 16          # px: everything at or below this is a word mark, not a rune
SAME = 0.86          # IoU at which two neighbouring runes are one glyph drawn twice


def read(path):
    img = np.asarray(Image.open(path).convert("L"))
    ink = img < g.INK
    lines = g.lines_of(ink)
    wide, narrow, splits = 0, 0, 0
    per_line = []
    doublets = []
    for li, line in enumerate(lines):
        r0, r1 = line
        boxes, _ = g.glyph_boxes(ink, line)
        widths = [c1 - c0 + 1 for c0, c1, _ in boxes]
        splits += sum(1 for b in boxes if b[2] == 0)
        w_idx = [k for k, w in enumerate(widths) if w > NARROW]
        n_idx = [k for k, w in enumerate(widths) if w <= NARROW]
        wide += len(w_idx)
        narrow += len(n_idx)
        per_line.append(len(w_idx))
        for a, b in zip(w_idx, w_idx[1:]):
            if b - a != 1:            # a word mark sits between them: not a doublet
                continue
            if boxes[a][2] == 0 or boxes[b][2] == 0:
                continue              # a box the reader itself cut: its halves are twins
            c0a, c1a, _ = boxes[a]
            c0b, c1b, _ = boxes[b]
            if abs((c1a - c0a) - (c1b - c0b)) > 6:
                continue
            a_bm = ink[r0:r1 + 1, c0a:c1a + 1]
            b_bm = ink[r0:r1 + 1, c0b:c1b + 1]
            v = g.iou(a_bm, b_bm)
            if v >= SAME:
                doublets.append({"line": li, "iou": round(float(v), 3),
                                 "x": int(c0a), "width": int(c1a - c0a + 1)})
    return {"image": os.path.basename(path), "lines": len(lines),
            "runes": wide, "marks": narrow, "boxes": wide + narrow,
            "runes_per_line": per_line, "split_runs": splits,
            "visual_doublets": doublets, "visual_doublet_count": len(doublets)}


def align(corpus_len, render_runes, gap_pen=12.0):
    """monotone alignment of two length sequences, absolute difference cost."""
    n, m = len(corpus_len), len(render_runes)
    INF = float("inf")
    D = np.full((n + 1, m + 1), INF)
    B = np.zeros((n + 1, m + 1), dtype=np.int8)      # 0 diag, 1 up, 2 left
    D[0, 0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0 and j == 0:
                continue
            best, arg = INF, 0
            if i and j:
                c = D[i - 1, j - 1] + abs(corpus_len[i - 1] - render_runes[j - 1])
                if c < best:
                    best, arg = c, 0
            if i:
                c = D[i - 1, j] + gap_pen
                if c < best:
                    best, arg = c, 1
            if j:
                c = D[i, j - 1] + gap_pen
                if c < best:
                    best, arg = c, 2
            D[i, j] = best
            B[i, j] = arg
    pairs, i, j = [], n, m
    while i or j:
        if i and j and B[i, j] == 0:
            pairs.append((i - 1, j - 1))
            i -= 1
            j -= 1
        elif i and B[i, j] == 1:
            i -= 1
        else:
            j -= 1
    return list(reversed(pairs)), float(D[n, m])


def main(argv):
    d = None
    for k, a in enumerate(argv):
        if a == "--dir":
            d = argv[k + 1]
    if d is None:
        print(__doc__)
        return 2

    files = sorted((f for f in os.listdir(d) if f.lower().endswith(".jpg")),
                   key=lambda f: int(os.path.splitext(f)[0]))
    pages = [read(os.path.join(d, f)) for f in files]

    runes, cpages = cc.load()
    clen = [len(p) for p in cpages]
    cdt = []
    for p in cpages:
        x = np.asarray(p, dtype=np.int64)
        cdt.append(int((x[1:] == x[:-1]).sum()))

    pairs, cost = align(clen, [p["runes"] for p in pages])

    rows = []
    for ci, ri in pairs:
        rows.append({"corpus_page": ci, "corpus_runes": clen[ci], "corpus_doublets": cdt[ci],
                     "render_page": int(os.path.splitext(pages[ri]["image"])[0]),
                     "render_runes": pages[ri]["runes"],
                     "render_doublets": pages[ri]["visual_doublet_count"],
                     "diff_runes": pages[ri]["runes"] - clen[ci]})

    res = {"lane": "944", "narrow_px": NARROW, "same_iou": SAME,
           "render_pages": pages, "corpus_page_lengths": clen,
           "corpus_page_doublets": cdt,
           "alignment": {"cost": cost, "pairs": rows,
                         "mean_abs_diff": float(np.mean([abs(r["diff_runes"]) for r in rows])) if rows else None},
           "totals": {"render_runes": sum(p["runes"] for p in pages),
                      "render_marks": sum(p["marks"] for p in pages),
                      "render_boxes": sum(p["boxes"] for p in pages),
                      "render_visual_doublets": sum(p["visual_doublet_count"] for p in pages),
                      "corpus_runes": len(runes), "corpus_doublets": int(sum(cdt))}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")

    print("render: %d pages, %d boxes = %d runes + %d marks" % (
        len(pages), res["totals"]["render_boxes"], res["totals"]["render_runes"],
        res["totals"]["render_marks"]))
    print("corpus: %d pages, %d runes, %d doublets" % (len(clen), len(runes), sum(cdt)))
    print("alignment cost %.1f, mean |diff| per pair %.1f" % (cost, res["alignment"]["mean_abs_diff"]))
    print(" p%-3s %5s %4s | %4s %5s %4s | %4s" % ("c", "runes", "dbl", "rend", "runes", "dbl", "diff"))
    for r in rows:
        print(" %-3d %5d %4d | %4d %5d %4d | %+4d" % (
            r["corpus_page"], r["corpus_runes"], r["corpus_doublets"],
            r["render_page"], r["render_runes"], r["render_doublets"], r["diff_runes"]))
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
