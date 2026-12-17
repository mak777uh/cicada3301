"""Lane 949 - the typographic spacing channel: does the page carry anything beside the runes?

Two audits asked for the same thing in different words: the transcription throws
away everything but the runes, so if the author hid anything in the *setting* -
kerning, tracking, baseline shifts - it is in the page files and nowhere else.
Lane 935 established that the pages are Ghostscript renders of a digital
document, so there is no paper and no scanner: any spacing variation is the
typesetting program's, and a program either follows a kerning table (in which
case the spacing carries nothing) or it does not.

Until lane 948 there was no way to ask this, because asking it needs glyph
*identities* to condition on - spacing is a function of the pair, so the null is
"the gap depends on the left rune and the right rune and on nothing else".

What this lane measures, on every within-word adjacent rune pair of the body
pages:

1. the whitespace gap in columns between the two ink boxes, and the
   centre-to-centre advance, grouped by the ordered pair of rune identities;
2. how deterministic that table is - within-class standard deviation, and the
   share of pairs whose gap is off the class mode by more than the one-pixel
   quantisation the 128-level binarisation can explain;
3. whether anything is left over: the mutual information between the residual
   and the features a covert channel would plausibly use (position in word,
   word length, page, rune value, whether the next mark is a dot or a dash);
4. and the number that decides the question - the capacity in bits per rune that
   the leftover spacing could carry, against the log2 29 = 4.86 bits a uniform
   rune needs.

    python analysis/lane_949_spacing_channel.py --dir /path/to/jpg
"""

import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lane_942_glyph_reader as g
import lane_948_glyph_classifier as cls
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_949_spacing_channel.json")
RUNE_W, RUNE_H = 16, 100
GOOD_PAGE = 20
MIN_CLASS = 8
MAX_GAP = 25      # px: above this the reader has lost a word mark, not kearned a pair


def page_glyphs(path):
    img = np.asarray(Image.open(path).convert("L"))
    ink = img < g.INK
    words = []
    for r0, r1 in g.lines_of(ink):
        boxes, _ = g.glyph_boxes(ink, (r0, r1))
        cur, pending_mark = [], None
        for c0, c1, _ in boxes:
            bm = ink[r0:r1 + 1, c0:c1 + 1]
            rows = np.where(bm.any(axis=1))[0]
            h = int(rows.max() - rows.min() + 1) if rows.size else 0
            wide = (c1 - c0 + 1) > RUNE_W
            tall = h >= RUNE_H
            if wide or tall:
                cur.append({"c0": int(c0), "c1": int(c1), "bm": bm})
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
    return words


def entropy_bits(labels):
    if not len(labels):
        return 0.0
    _, counts = np.unique(np.asarray(labels), return_counts=True)
    p = counts / counts.sum()
    return float(-np.sum(p * np.log2(p)))


def mutual_information(a, b):
    """MI in bits between two label sequences, plug-in."""
    a = np.asarray(a)
    b = np.asarray(b)
    if not len(a):
        return 0.0
    pairs = list(zip(a.tolist(), b.tolist()))
    n = len(pairs)
    from collections import Counter
    ca, cb, cab = Counter(a.tolist()), Counter(b.tolist()), Counter(pairs)
    mi = 0.0
    for (x, y), c in cab.items():
        pxy = c / n
        mi += pxy * math.log2(pxy / ((ca[x] / n) * (cb[y] / n)))
    return float(mi)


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
    cw = cls.corpus_pages_words()
    clen = [sum(len(w) for w in pg) for pg in cw]

    # pages and the transcription's labels, pair by pair through the word alignment
    raw = {}
    for f in files:
        pno = int(os.path.splitext(f)[0])
        if pno >= len(clen):
            continue
        w = page_glyphs(os.path.join(d, f))
        if sum(len(x) for x in w) < 100:
            continue
        raw[pno] = w

    training = []
    for pno, w in raw.items():
        n = sum(len(x) for x in w)
        if abs(n - clen[pno]) > GOOD_PAGE:
            continue
        cwl = [len(x) for x in cw[pno]]
        rl = [len(x) for x in w]
        for ci, ri in cls.align_words(cwl, rl):
            if cwl[ci] != rl[ri]:
                continue
            for rune, gl in zip(cw[pno][ci], w[ri]):
                training.append((rune, gl, pno))

    acc = {r: [] for r in range(cc.N)}
    for rune, gl, _ in training:
        acc[rune].append(cls.norm(gl["bm"]))
    prot = {}
    for r, arrs in acc.items():
        if len(arrs) < 8:
            continue
        prot[r] = (np.mean(np.stack(arrs), axis=0) >= 0.4).astype(np.float32)

    def classify(bm):
        a = cls.norm(bm)
        best, arg = -1.0, None
        for r, p in prot.items():
            inter = float(np.sum(a * p))
            union = float(np.sum(a) + np.sum(p) - inter)
            v = inter / union if union else 0.0
            if v > best:
                best, arg = v, r
        return arg

    # pairs
    rows = []
    for pno, w in sorted(raw.items()):
        for wi, word in enumerate(w):
            ids = [classify(gl["bm"]) for gl in word]
            for k in range(len(word) - 1):
                a, b = word[k], word[k + 1]
                touching = b["c0"] <= a["c1"] + 1
                rows.append({
                    "page": pno, "word": wi, "pos": k, "wlen": len(word),
                    "l": ids[k], "r": ids[k + 1],
                    "gap": int(b["c0"] - a["c1"] - 1),
                    "adv": int(round(((b["c0"] + b["c1"]) - (a["c0"] + a["c1"])) / 2.0)),
                    "touching": bool(touching),
                    "wstart": bool(k == 0), "wend": bool(k == len(word) - 2),
                })

    solid = [r for r in rows if not r["touching"] and 0 <= r["gap"] <= MAX_GAP
             and r["l"] is not None and r["r"] is not None]
    dropped = len(rows) - len(solid)
    print("adjacent within-word rune pairs: %d kept, %d dropped (touching boxes or a lost word mark)" % (
        len(solid), dropped))

    by_class = {}
    for r in solid:
        by_class.setdefault((r["l"], r["r"]), []).append(r["gap"])
    classes = {k: v for k, v in by_class.items() if len(v) >= MIN_CLASS}
    print("distinct ordered pairs: %d, of which %d have at least %d instances (%d pairs)" % (
        len(by_class), len(classes), MIN_CLASS, sum(len(v) for v in classes.values())))

    gaps = np.array([r["gap"] for r in solid])
    print("gap statistics: min %d max %d mean %.2f median %.1f mode %d" % (
        gaps.min(), gaps.max(), gaps.mean(), np.median(gaps), np.bincount(gaps - gaps.min()).argmax() + gaps.min()))

    within_sd, class_modes = {}, {}
    for k, v in classes.items():
        arr = np.asarray(v)
        mode = int(np.bincount(arr - arr.min()).argmax() + arr.min())
        class_modes[k] = mode
        within_sd[k] = float(arr.std())

    resid = np.array([r["gap"] - class_modes[(r["l"], r["r"])]
                      for r in solid if (r["l"], r["r"]) in classes])
    covered = [(r, r["gap"] - class_modes[(r["l"], r["r"])])
               for r in solid if (r["l"], r["r"]) in classes]
    resid = np.array([v for _, v in covered])
    off = int(np.sum(np.abs(resid) > 1))
    print("residual from the pair's modal gap over %d pairs: mean %.3f sd %.3f" % (
        resid.size, resid.mean(), resid.std()))
    print("  |residual| > 1 px (beyond binarisation jitter): %d of %d = %.3f" % (
        off, resid.size, off / max(1, resid.size)))
    print("  residual histogram: %s" % dict(zip(*[list(x) for x in np.unique(resid, return_counts=True)])))

    # the mode estimated on one half of the pages, applied to the other: this removes the
    # artefact where a mode estimated from the same pairs makes the residual look small
    held_out = {"compared": 0, "within_1px": 0, "exact": 0}
    half = {}
    for r in solid:
        if (r["l"], r["r"]) not in classes:
            continue
        half.setdefault((r["l"], r["r"], r["page"] % 2), []).append(r["gap"])
    for (l, rr, par), vals in list(half.items()):
        other = half.get((l, rr, 1 - par))
        if not other or len(other) < 5:
            continue
        omode = int(np.bincount(np.asarray(other) - min(other)).argmax() + min(other))
        for v in vals:
            held_out["compared"] += 1
            if abs(v - omode) <= 1:
                held_out["within_1px"] += 1
            if v == omode:
                held_out["exact"] += 1
    if held_out["compared"]:
        held_out["within_1px_fraction"] = round(held_out["within_1px"] / held_out["compared"], 4)
        held_out["exact_fraction"] = round(held_out["exact"] / held_out["compared"], 4)
    print("held-out mode (fitted on the other half of the pages): %d pairs, %.3f within 1 px, %.3f exact" % (
        held_out["compared"], held_out.get("within_1px_fraction", 0), held_out.get("exact_fraction", 0)))

    # what could a leftover spacing carry? mutual information against plausible carriers
    labels_pos = [min(r["pos"], 6) for r, _ in covered]
    labels_wlen = [min(r["wlen"], 10) for r, _ in covered]
    labels_page = [r["page"] for r, _ in covered]
    labels_rune = [r["l"] for r, _ in covered]
    labels_edge = [2 if r["wstart"] else 3 if r["wend"] else 0 for r, _ in covered]
    carriers = {"position_in_word": labels_pos, "word_length": labels_wlen,
                "page": labels_page, "left_rune": labels_rune,
                "word_edge": labels_edge}
    rng = np.random.default_rng(20130105)
    mi, mi_null = {}, {}
    for name, lab in carriers.items():
        v = mutual_information(resid.tolist(), lab)
        null = [mutual_information(resid.tolist(), rng.permutation(lab).tolist()) for _ in range(200)]
        mi[name] = round(v, 6)
        mi_null[name] = [round(float(np.mean(null)), 6), round(float(np.std(null)), 6)]

    # capacity: how many distinguishable spacing states beyond the pair mode
    states = len(np.unique(resid))
    cap_uniform = float(np.log2(states)) if states > 1 else 0.0
    cap_observed = entropy_bits(resid.tolist())
    print("residual states: %d, observed entropy %.4f bits, uniform bound over states log2 = %.4f" % (
        states, cap_observed, cap_uniform))
    print("mutual information of the residual with (observed against a 200-permutation null):")
    for k in mi:
        print("  %-16s %.4f bits, null %.4f +- %.4f" % (k, mi[k], mi_null[k][0], mi_null[k][1]))
    print("for scale: a uniform rune needs %.2f bits" % math.log2(29))

    res = {"lane": "949", "pairs": len(solid), "touching_excluded": dropped, "max_gap": MAX_GAP,
           "mi_null": mi_null,
           "pairs_per_class_min": MIN_CLASS, "classes": len(classes),
           "gap": {"min": int(gaps.min()), "max": int(gaps.max()), "mean": float(gaps.mean()),
                   "median": float(np.median(gaps)), "mode": int(np.bincount(gaps - gaps.min()).argmax() + gaps.min())},
           "held_out_mode": held_out,
           "residual": {"n": int(resid.size), "mean": float(resid.mean()), "sd": float(resid.std()),
                        "beyond_1px": off, "beyond_1px_fraction": off / max(1, resid.size),
                        "histogram": {int(k): int(v) for k, v in zip(*np.unique(resid, return_counts=True))}},
           "entropy_bits": {"observed": cap_observed, "states": states},
           "mutual_information_bits": mi,
           "class_table": [{"l": cc.RUNES[k[0]], "r": cc.RUNES[k[1]], "n": len(v),
                            "mode": class_modes[k], "sd": round(within_sd[k], 3)}
                           for k, v in sorted(classes.items(), key=lambda kv: -len(kv[1]))]}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
