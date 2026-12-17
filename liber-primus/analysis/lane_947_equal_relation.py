"""Lane 947 - the equal-relation test: do the printed repeats match the transcribed ones?

Lane 944 read the render's rune counts but classified a box as a rune by width
alone, which threw away every tall narrow rune - the Isa column, ᛁ - and counted
it as a word mark.  The height settles it, and it settles it cleanly: on the
render's body pages the boxes are three populations and nothing else -

    height  9-10 px    the dot          (a word mark)
    height 43-44 px    the dash         (a word mark)
    height 112-115 px  a rune           (including ᛁ, which is 8-12 px wide)

With that rule the counts stop drifting: render page 16 carries 267 runes where
the transcription's page 16 has 267, page 30 carries 263 where the transcription
has 263, page 37 carries 237 against 228.

That exactness is what makes the next test possible, and it needs no alphabet at
all.  A transcription says *which runes are equal*; the page says *which glyphs
are equal*.  Equality is a binary relation per adjacent pair, so the two can be
compared directly:

    predicted equal = corpus[i] == corpus[i+1]        (transcription)
    measured  equal = IoU(bitmap_i, bitmap_{i+1}) >= T   (page)

and the 2x2 table over every within-word adjacent pair on every body page is a
measurement of the transcription's repeat evidence that does not depend on
reading a single rune.  Lag 2 is carried as a control: the transcription predicts
equality at lag 2 at the chance rate, so a reader that invents twins will show it
there.

    python analysis/lane_947_equal_relation.py --dir /path/to/jpg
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
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_947_equal_relation.json")
THRESHOLDS = (0.70, 0.80, 0.86, 0.90, 0.94)
RUNE_W = 16          # px: wider than this is a rune whatever its height
RUNE_H = 100         # px: taller than this is a rune whatever its width


def page_words(path):
    """The page as words of runes: [(r0, r1, [bitmap, ...]), ...]."""
    img = np.asarray(Image.open(path).convert("L"))
    ink = img < g.INK
    words = []
    for line in g.lines_of(ink):
        r0, r1 = line
        boxes, _ = g.glyph_boxes(ink, line)
        cur = []
        for c0, c1, _ in boxes:
            bm = ink[r0:r1 + 1, c0:c1 + 1]
            rows = np.where(bm.any(axis=1))[0]
            h = int(rows.max() - rows.min() + 1) if rows.size else 0
            if (c1 - c0 + 1) > RUNE_W or h >= RUNE_H:
                cur.append((int(c0), int(c1), bm))
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
    return words


def corpus_pages_words():
    """The transcription's pages as words of rune indices, same canonical cut."""
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    out, total = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in cc.IDX:
                cur.append(cc.IDX[ch])
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
        flat = [x for w in words for x in w]
        if total + len(flat) > cc.CANON_RUNES:
            break
        out.append(words)
        total += len(flat)
    return out


def align_words(a, b, gap=1.2):
    """monotone alignment of two word-length sequences (absolute difference)."""
    n, m = len(a), len(b)
    INF = float("inf")
    D = np.full((n + 1, m + 1), INF)
    B = np.zeros((n + 1, m + 1), dtype=np.int8)
    D[0, 0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if not i and not j:
                continue
            best, arg = INF, 0
            if i and j:
                c = D[i - 1, j - 1] + abs(a[i - 1] - b[j - 1])
                if c < best:
                    best, arg = c, 0
            if i and D[i - 1, j] + gap < best:
                best, arg = D[i - 1, j] + gap, 1
            if j and D[i, j - 1] + gap < best:
                best, arg = D[i, j - 1] + gap, 2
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
    cw = corpus_pages_words()
    clen = [sum(len(w) for w in pg) for pg in cw]

    pages, tables = [], {t: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for t in THRESHOLDS}
    clean = {t: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for t in THRESHOLDS}
    ctrl = {t: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for t in THRESHOLDS}
    disagreements = []
    touching_pairs = 0

    for f in files:
        pno = int(os.path.splitext(f)[0])
        w = page_words(os.path.join(d, f))
        n = sum(len(x) for x in w)
        pages.append({"page": pno, "runes": n, "words": len(w),
                      "corpus_runes": clen[pno] if pno < len(clen) else None})
        if n < 100 or pno >= len(clen):
            continue
        cp = cw[pno]
        rl = [len(x) for x in w]
        cwl = [len(x) for x in cp]
        pairs, _ = align_words(cwl, rl)
        for ci, ri in pairs:
            if cwl[ci] != rl[ri]:
                continue
            cword, rword = cp[ci], w[ri]
            for k in range(len(cword) - 1):
                pred = cword[k] == cword[k + 1]
                b0, b1 = rword[k], rword[k + 1]
                touching = b1[0] <= b0[1] + 1
                v = g.iou(b0[2], b1[2])
                if touching:
                    touching_pairs += 1
                for t in THRESHOLDS:
                    got = v >= t
                    cell = "tp" if (pred and got) else "fn" if pred else "fp" if got else "tn"
                    tables[t][cell] += 1
                    if not touching:
                        clean[t][cell] += 1
                    if pred != got and t == 0.86:
                        disagreements.append({"page": pno, "word": ci, "index": k,
                                              "predicted": bool(pred), "iou": round(float(v), 3),
                                              "touching": bool(touching),
                                              "runes": [int(cword[k]), int(cword[k + 1])]})
            for k in range(len(cword) - 2):
                pred = cword[k] == cword[k + 2]
                v = g.iou(rword[k][2], rword[k + 2][2])
                for t in THRESHOLDS:
                    got = v >= t
                    cell = "tp" if (pred and got) else "fn" if pred else "fp" if got else "tn"
                    ctrl[t][cell] += 1

    def rates(tb):
        out = {}
        for t in THRESHOLDS:
            c = tb[t]
            n_pos = c["tp"] + c["fn"]
            n_neg = c["tn"] + c["fp"]
            out["%.2f" % t] = {"tp": c["tp"], "fp": c["fp"], "fn": c["fn"], "tn": c["tn"],
                               "sensitivity": round(c["tp"] / n_pos, 4) if n_pos else None,
                               "false_positive_rate": round(c["fp"] / n_neg, 4) if n_neg else None,
                               "n_pos": n_pos, "n_neg": n_neg}
        return out

    res = {"lane": "947", "rune_width_px": RUNE_W, "rune_height_px": RUNE_H,
           "pages": pages, "adjacent": rates(tables), "adjacent_whitespace": rates(clean),
           "lag2_control": rates(ctrl), "touching_pairs": touching_pairs,
           "disagreements_at_086": disagreements}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")

    exact = [p for p in pages if p["corpus_runes"] == p["runes"] and p["runes"] >= 100]
    print("pages read: %d, of which exact rune-count matches to the transcription: %d" % (len(pages), len(exact)))
    print("  %s" % ", ".join("%d(%d/%d)" % (p["page"], p["runes"], p["corpus_runes"]) for p in exact[:12]))
    print("adjacent within-word pairs, transcription vs page:")
    for t in THRESHOLDS:
        c = res["adjacent"]["%.2f" % t]
        print("  IoU>=%.2f  tp %4d fp %3d fn %3d tn %5d | sensitivity %.3f  false-positive %.4f" % (
            t, c["tp"], c["fp"], c["fn"], c["tn"], c["sensitivity"], c["false_positive_rate"]))
    print("  %d of those pairs are boxes the reader cut out of one continuous ink run (no whitespace" % touching_pairs)
    print("  between them); excluding them, which is the reliable set:")
    for t in THRESHOLDS:
        c = res["adjacent_whitespace"]["%.2f" % t]
        print("  IoU>=%.2f  tp %4d fp %3d fn %3d tn %5d | sensitivity %.3f  false-positive %.4f" % (
            t, c["tp"], c["fp"], c["fn"], c["tn"], c["sensitivity"], c["false_positive_rate"]))
    print("lag-2 control (chance equality, so almost all negatives):")
    for t in (0.86,):
        c = res["lag2_control"]["%.2f" % t]
        print("  IoU>=%.2f  tp %4d fp %3d fn %3d tn %5d | false-positive %.4f" % (
            t, c["tp"], c["fp"], c["fn"], c["tn"], c["false_positive_rate"]))
    print("disagreements at IoU 0.86: %d" % len(disagreements))
    for d_ in disagreements[:12]:
        print("  page %d word %d pos %d predicted %s iou %.3f runes %s" % (
            d_["page"], d_["word"], d_["index"], d_["predicted"], d_["iou"], d_["runes"]))
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
