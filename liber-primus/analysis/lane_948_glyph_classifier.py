"""Lane 948 - a 29-class glyph classifier bootstrapped from the transcription, and what it reads.

Lane 947 established that a page of the 2014 drop is the transcription's page of
the same number, rune for rune, on nine pages with an exact count and on eight
more within nine runes.  That is enough to *train* a classifier without an
alphabet: the transcription says which rune each glyph of a matched page is, so
the glyphs themselves supply the prototypes, and the prototypes then read every
glyph on every page.

Two things come out of it, and neither is a key test:

1. How many shapes the page actually has, and how well each of the 29 runes is
   separated from the other 28 - including the one confusion the equal-relation
   test named, A against O at IoU 0.88 (`K-COR-102`).
2. A per-position comparison between the page and the transcription, which is
   the first measurement of the transcription's own error rate rather than of
   its repeat count.

The classifier is deliberately simple - nearest prototype by IoU on a 24x24
resampled bitmap - because the point is to measure agreement, not to build a
font recogniser.  Everything is trained and tested on the same pages, so the
accuracy it reports is an upper bound; the number that matters is the
*disagreement list*, which is inspectable one entry at a time.

    python analysis/lane_948_glyph_classifier.py --dir /path/to/jpg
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
OUT = os.path.join(HERE, "lane_948_glyph_classifier.json")
RUNE_W, RUNE_H = 16, 100
BOX = 24
GOOD_PAGE = 20      # rune-count agreement with the transcription, in runes


def norm(bm):
    img = Image.fromarray((bm.astype(np.uint8) * 255))
    img = img.resize((BOX, BOX), Image.BILINEAR)
    a = np.asarray(img, dtype=np.float32) / 255.0
    return a


def page_glyphs(path):
    img = np.asarray(Image.open(path).convert("L"))
    ink = img < g.INK
    words = []
    for r0, r1 in g.lines_of(ink):
        boxes, _ = g.glyph_boxes(ink, (r0, r1))
        cur = []
        for c0, c1, _ in boxes:
            bm = ink[r0:r1 + 1, c0:c1 + 1]
            rows = np.where(bm.any(axis=1))[0]
            h = int(rows.max() - rows.min() + 1) if rows.size else 0
            if (c1 - c0 + 1) > RUNE_W or h >= RUNE_H:
                cur.append({"c0": int(c0), "c1": int(c1), "bm": bm})
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
    return words


def corpus_pages_words():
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
            if i and j and D[i - 1, j - 1] + abs(a[i - 1] - b[j - 1]) < best:
                best, arg = D[i - 1, j - 1] + abs(a[i - 1] - b[j - 1]), 0
            if i and D[i - 1, j] + gap < best:
                best, arg = D[i - 1, j] + gap, 1
            if j and D[i, j - 1] + gap < best:
                best, arg = D[i, j - 1] + gap, 2
            D[i, j] = best
            B[i, j] = arg
    pairs, i, j = [], n, m
    while i or j:
        if i and j and B[i, j] == 0:
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and B[i, j] == 1:
            i -= 1
        else:
            j -= 1
    return list(reversed(pairs))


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

    pages, training = {}, []
    for f in files:
        pno = int(os.path.splitext(f)[0])
        if pno >= len(clen):
            continue
        w = page_glyphs(os.path.join(d, f))
        n = sum(len(x) for x in w)
        if n < 100:
            continue
        pages[pno] = w
        if abs(n - clen[pno]) > GOOD_PAGE:
            continue
        cwl = [len(x) for x in cw[pno]]
        rl = [len(x) for x in w]
        for ci, ri in align_words(cwl, rl):
            if cwl[ci] != rl[ri]:
                continue
            for rune, gl in zip(cw[pno][ci], w[ri]):
                training.append((rune, gl, pno))

    # held-out split by page: the classifier is trained on one half of the pages and scored on the other,
    # because a nearest-prototype reader trained and tested on the same glyphs measures nothing
    good_pages = sorted({p for _, _, p in training})
    fold_a = set(good_pages[0::2])
    fold_b = set(good_pages[1::2])

    def build(rows):
        acc = {r: [] for r in range(cc.N)}
        for rune, gl, _ in rows:
            acc[rune].append(norm(gl["bm"]))
        prot = {}
        for r, arrs in acc.items():
            if len(arrs) < 8:
                continue
            m = np.mean(np.stack(arrs), axis=0)
            prot[r] = (m >= 0.4).astype(np.float32)
        return prot

    prot = build(training)
    prot_held = build([t for t in training if t[2] in fold_a])
    print("prototypes built for %d of %d runes from %d aligned glyphs on %d pages" % (
        len(prot), cc.N, len(training), len({p for _, _, p in training})))
    missing = [cc.RUNES[r] for r in range(cc.N) if r not in prot]
    if missing:
        print("  runes with too few glyphs to build a prototype: %s" % "".join(missing))

    def classify(bm, table=None):
        a = norm(bm)
        best, arg = -1.0, None
        for r, p in (table or prot).items():
            inter = float(np.sum(a * p))
            union = float(np.sum(a) + np.sum(p) - inter)
            v = inter / union if union else 0.0
            if v > best:
                best, arg = v, r
        return arg, best

    # train-set agreement and a confusion table
    conf = np.zeros((cc.N, cc.N), dtype=np.int64)
    for rune, gl, _ in training:
        pred, _v = classify(gl["bm"])
        if pred is not None:
            conf[rune, pred] += 1
    agree = float(np.trace(conf)) / max(1, conf.sum())
    per_rune = {}
    for r in range(cc.N):
        tot = int(conf[r].sum())
        if tot:
            per_rune[cc.RUNES[r]] = {"n": tot, "recall": round(float(conf[r, r]) / tot, 3)}
    worst = sorted(per_rune.items(), key=lambda kv: kv[1]["recall"])[:6]

    # per-position comparison on the exactly-matching pages
    position_rows, mismatch_total, compared_total = [], 0, 0
    for pno, w in sorted(pages.items()):
        n = sum(len(x) for x in w)
        if n != clen[pno]:
            continue
        cwl = [len(x) for x in cw[pno]]
        rl = [len(x) for x in w]
        pairs = align_words(cwl, rl)
        mism = mm = 0
        for ci, ri in pairs:
            if cwl[ci] != rl[ri]:
                continue
            for k, (rune, gl) in enumerate(zip(cw[pno][ci], w[ri])):
                pred, _v = classify(gl["bm"])
                mm += 1
                if pred != rune:
                    mism += 1
                    position_rows.append({"page": pno, "word": ci, "index": k,
                                          "transcription": cc.RUNES[rune],
                                          "glyph_reads": cc.RUNES[pred] if pred is not None else None,
                                          "bitmap": [int(v) for v in (gl["c0"], gl["c1"])]})
        compared_total += mm
        mismatch_total += mism
        position_rows.append({"page": pno, "compared": mm, "mismatch": mism})

    # held-out scoring: train on fold A, score every glyph of fold B
    held_rows = [t for t in training if t[2] in fold_b]
    held_conf = np.zeros((cc.N, cc.N), dtype=np.int64)
    for rune, gl, _ in held_rows:
        pred, _v = classify(gl["bm"], prot_held)
        if pred is not None:
            held_conf[rune, pred] += 1
    held_agree = float(np.trace(held_conf)) / max(1, held_conf.sum())
    held_worst = {}
    for r in range(cc.N):
        tot = int(held_conf[r].sum())
        if tot >= 8:
            held_worst[cc.RUNES[r]] = {"n": tot, "recall": round(float(held_conf[r, r]) / tot, 3)}
    held_bad = sorted(held_worst.items(), key=lambda kv: kv[1]["recall"])[:6]

    res = {"lane": "948", "box": BOX, "good_page_tolerance": GOOD_PAGE,
           "held_out": {"train_pages": sorted(fold_a), "test_pages": sorted(fold_b),
                        "glyphs": len(held_rows), "agreement": round(held_agree, 4),
                        "per_rune": held_worst, "worst": dict(held_bad),
                        "confusion": held_conf.tolist()},
           "prototypes": len(prot), "training_glyphs": len(training),
           "train_agreement": round(agree, 4),
           "per_rune": per_rune, "worst_recall": {k: v for k, v in worst},
           "confusion": conf.tolist(),
           "positions": {"compared": compared_total, "mismatch": mismatch_total,
                         "rate": round(mismatch_total / compared_total, 5) if compared_total else None},
           "mismatches": position_rows}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    print("train agreement %.4f over %d glyphs" % (agree, len(training)))
    print("worst recall: %s" % ", ".join("%s %s n=%d recall %.3f" % (r, k, v["n"], v["recall"])
                                         for k, v in worst))
    print("positional comparison on the exactly matching pages: %d compared, %d mismatched (%.2f %%)" % (
        compared_total, mismatch_total, 100.0 * mismatch_total / max(1, compared_total)))
    rows = [r for r in position_rows if "compared" in r]
    for r in rows:
        print("  page %d: %d compared, %d mismatched" % (r["page"], r["compared"], r["mismatch"]))
    print("held-out (train pages %s, test pages %s): agreement %.4f over %d glyphs" % (
        sorted(fold_a), sorted(fold_b), held_agree, len(held_rows)))
    print("  worst held-out recall: %s" % ", ".join(
        "%s n=%d recall %.3f" % (k, v["n"], v["recall"]) for k, v in held_bad))
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
