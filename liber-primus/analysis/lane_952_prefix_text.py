"""Lane 952 - the 2 797-rune prefix, read as text for the first time.

The master is 15 933 runes and the unsolved corpus is its middle 12 956.  The
2 797 before it and the 180 after it have been carried in every record as an
unexplained remainder; `K-COR-96` established only that they are not the solved
pages' text.  Lane 951 then found that the pages carrying them were never read,
and that one of them - page 05 - spells the book's own known-plaintext formula in
runes: "SOME WISDOM THE PRIMES ARE SACRED...".

So the prefix is not a mystery any more, it is unexamined text.  This lane asks
the only question that matters for the queue: **how much of it is plaintext?**

Everything here is measurement, and the decisive one needs no instrument at all:
if a stretch is English written in runes, transliterating it by the alphabet
reads English.  Around that it computes, for the prefix, the suffix and the
corpus, the same four numbers the ledger already trusts:

    IoC x 29           1.0 additive/uniform, about 1.7 substitution, higher for prose
    doublet rate       the corpus's is 86/12 955 = 0.00664, English in runes ~0.03
    monogram chi2      flatness against uniform
    lag spectrum       the max over lags 2..64 of the equality autocorrelation

and it segments the prefix by a sliding IoC so that the plaintext/ciphertext
boundary is located rather than guessed.

    python analysis/lane_952_prefix_text.py
"""

import json
import os
import sys
import tempfile

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_952_prefix_text.json")
N = 29
LATIN = "futhorkhni jepzstbemlngd.oaei"      # display only; the alphabet is positional
NAMES = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO",
         "P", "Z", "S", "T", "B", "E", "M", "L", "NG", "OE", "D", "A", "AE",
         "Y", "IA", "IO"]


def master():
    cache = os.path.join(tempfile.gettempdir(), "lp_master_15933.txt")
    txt = open(cache, encoding="utf-8").read()
    return np.array([cc.IDX[c] for c in txt if c in cc.IDX], dtype=np.int64)


def stats(a, label):
    n = len(a)
    counts = np.bincount(a, minlength=N)
    ioc = float((counts * (counts - 1)).sum() / (n * (n - 1))) * N
    dbl = int((a[1:] == a[:-1]).sum())
    ch = float(((counts - n / N) ** 2 / (n / N)).sum())
    eq = (a[1:] == a[:-1]).astype(float)
    lags = []
    for k in range(2, 65):
        if len(eq) <= k:
            break
        lags.append(float(np.corrcoef(eq[:-k], eq[k:])[0, 1]))
    return {"label": label, "runes": n, "ioc_x29": round(ioc, 4),
            "doublets": dbl, "doublet_rate": round(dbl / (n - 1), 5),
            "monogram_chi2": round(ch, 1), "monogram_p": round(float(chi2.sf(ch, N - 1)), 3),
            "lag_max_2_64": round(float(np.max(lags)), 4) if lags else None}


def transliterate(a):
    return "".join(NAMES[i] for i in a)


def sliding_ioc(a, w=400, step=200):
    out = []
    for s in range(0, max(1, len(a) - w + 1), step):
        seg = a[s:s + w]
        counts = np.bincount(seg, minlength=N)
        n = len(seg)
        ioc = float((counts * (counts - 1)).sum() / (n * (n - 1))) * N
        out.append({"start": s, "end": s + w, "ioc_x29": round(ioc, 3)})
    return out


def main():
    m = master()
    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    o = corpus[:400]
    off = max(range(0, len(m) - len(o) + 1), key=lambda s: float((m[s:s + len(o)] == o).mean()))
    prefix = m[:off]
    suffix = m[off + len(corpus):]
    print("master %d; corpus at %d (%d runes); prefix %d; suffix %d" % (
        len(m), off, len(corpus), len(prefix), len(suffix)))

    rows = [stats(corpus, "corpus (unsolved)"), stats(prefix, "prefix"),
            stats(suffix, "suffix")]
    for r in rows:
        print("%-18s %5d runes  IoCx29 %.4f  doublets %4d (%.5f)  monogram chi2 %6.1f p %.3f  lagmax %s" % (
            r["label"], r["runes"], r["ioc_x29"], r["doublets"], r["doublet_rate"],
            r["monogram_chi2"], r["monogram_p"], r["lag_max_2_64"]))

    # where does plaintext stop and ciphertext start?
    prof = sliding_ioc(prefix)
    print("\nprefix in 400-rune windows (IoC x 29):")
    for r in prof:
        bar = "#" * int(max(0.0, (r["ioc_x29"] - 0.9) * 20))
        print("  %4d-%4d  %.3f  %s" % (r["start"], r["end"], r["ioc_x29"], bar))

    # the decisive test: transliterate the opening
    print("\nfirst 900 runes, transliterated (an English stretch reads as English):")
    text = transliterate(prefix[:900])
    for i in range(0, len(text), 150):
        print("   ", text[i:i + 150])

    res = {"lane": "952", "corpus_offset": int(off), "master_runes": int(len(m)),
           "stats": rows, "prefix_profile": prof,
           "transliteration_head": transliterate(prefix[:1200])}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
