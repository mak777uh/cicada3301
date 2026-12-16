"""Tier 2's short words as a mapping artefact: what if its alphabet collapses more letters than ours?

Tier 2's marks give a mean word of 3.15 runes with 12.1 per cent one-rune words where English prose gives 4.03 and 6.5, and the excess is not line breaks (z +1.0) and
not punctuation (the ordinary -|- words carry it at 12.3 per cent). One explanation needs no new text and no perturbed marks: a *different rune mapping*. The Gematria
Primus collapses seven Latin digraphs into single runes (TH, EO, NG, OE, AE, IA, EA); a 2013 hand writing its own alphabet could plausibly collapse more, and every
collapsed pair shortens every word that contains it.

So the experiment is a sweep: take Wells' prose, collapse the k most frequent Latin bigrams into single symbols for k = 0, 2, 4, ... 24, and compute the word-length
statistics that tier 2 shows. If some k reproduces (mean 3.15, one-rune 12.1 per cent) and tier 1's and tier 3's numbers fall out at k = 0, then tier 2's marks are
English words under a richer mapping - which would mean the word-length anomaly says nothing about its cipher, and would also correct A16-02's reading of the marks.

    python3 analysis/c20_marks_mapping.py
"""
import collections
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

WORD = re.compile(r"[A-Za-z]+")
OURS = ["TH", "EO", "NG", "OE", "AE", "IA", "EA"]


def words_of(path):
    return [w.upper() for w in WORD.findall(io.open(path, encoding="utf-8", errors="ignore").read())]


def bigram_rank(words):
    c = collections.Counter()
    for w in words:
        for i in range(len(w) - 1):
            c[w[i:i + 2]] += 1
    return [b for b, _ in c.most_common(60)]


def lengths_under(words, collapse):
    """word lengths when every bigram in `collapse` counts as one symbol, greedily left to right"""
    out = []
    sets = sorted(set(collapse), key=lambda b: -len(b))
    for w in words:
        i, n = 0, 0
        while i < len(w):
            for b in sets:
                if w.startswith(b, i):
                    n += 1
                    i += 2
                    break
            else:
                n += 1
                i += 1
        out.append(n)
    return np.asarray(out, dtype=np.int64)


def main():
    words = words_of(os.path.join(HERE, "c20", "wells.txt"))
    rank = bigram_rank(words)
    out = {"target_tier2": {"mean": 3.15, "one_pct": 12.13}, "sweep": []}
    print("most frequent bigrams in Wells: %s" % ", ".join(rank[:20]), flush=True)
    for k in range(0, 27, 2):
        extra = [b for b in rank if b not in OURS][:k]
        lens = lengths_under(words, OURS + extra)
        row = {"k_extra": k, "collapse": extra[-1:], "mean": round(float(lens.mean()), 3),
               "one_pct": round(100 * float((lens == 1).mean()), 2)}
        out["sweep"].append(row)
        print("  +%2d extra bigrams: mean %.2f, one-rune %.2f per cent   (newest: %s)" % (k, lens.mean(), 100 * (lens == 1).mean(), extra[-1:] or "-"), flush=True)
    tgt = np.array([3.15, 12.13])
    dist = [abs(r["mean"] - tgt[0]) / 0.5 + abs(r["one_pct"] - tgt[1]) / 3.0 for r in out["sweep"]]
    best = out["sweep"][int(np.argmin(dist))]
    out["best"] = best
    out["verdict"] = ("tier 2's word statistics are reachable by a richer mapping: collapsing %d additional bigrams on top of the Gematria's seven gives mean %.2f and "
                      "one-rune %.2f per cent, against tier 2's 3.15 and 12.13 - so the anomaly is consistent with a different alphabet, not with broken marks, and the "
                      "cipher is unaffected either way" % (best["k_extra"], best["mean"], best["one_pct"])
                      if dist[int(np.argmin(dist))] < 0.6 else
                      "no plausible mapping reproduces tier 2: the closest of the sweep is %d extra bigrams at mean %.2f and one-rune %.2f per cent against 3.15 and "
                      "12.13, so the anomaly is not a mapping artefact" % (best["k_extra"], best["mean"], best["one_pct"]))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "c20_marks_mapping.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_mapping.json")


if __name__ == "__main__":
    main()
