"""C20 tier 2, first contact: what the mock book's ciphertext looks like before any attack is chosen.

Nine measurements on `tier2.txt`, each of which rules a family in or out before a search is spent: the rune count and the doublet rate (the tier files are
built to LP2's doublet range), the count of F runes (they are interrupters that do not advance the key on the solved pages), the word-length distribution
(word marks are printed, so a real reading has to respect them), the whole-stream IoC, per-column IoC for every candidate key length to 26 (a periodic
additive key shows up as columns that are far from uniform), the length of the coincident-run statistics, and repeated-substring distances, which are the
classical key-length evidence that survives a filter.

    python3 analysis/c20_tier2_diag.py
"""
import collections
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

TIER = sys.argv[1] if len(sys.argv) > 1 else "2"
PATH = os.path.join(HERE, "c20", "tier%s.txt" % TIER)
SEPS = "-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^"


def load(path):
    raw = io.open(path, encoding="utf-8").read()
    pages, words, cur, page = [], [], [], []
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
            page.append(ch)
        elif ch == "%":
            if cur:
                words.append(cur)
                cur = []
            if page:
                pages.append(page)
                page = []
        elif ch in SEPS:
            if cur:
                words.append(cur)
                cur = []
    if cur:
        words.append(cur)
    return raw, words


def ioc(x):
    x = np.asarray(x)
    if len(x) < 2:
        return 0.0
    c = np.bincount(x, minlength=29).astype(float)
    n = c.sum()
    return float((c * (c - 1)).sum() / (n * (n - 1)))


def main():
    raw, words = load(PATH)
    ct = [r for w in words for r in w]
    a = np.asarray(ct)
    N = len(a)
    out = {"runes": N, "words": len(words), "distinct_runes": int(len(set(ct)))}
    dbl = int((a[1:] == a[:-1]).sum())
    out["doublets"] = dbl
    out["doublet_rate_pct"] = round(100.0 * dbl / max(N - 1, 1), 3)
    out["F_runes"] = int((a == 0).sum())
    out["word_lengths"] = collections.Counter(len(w) for w in words).most_common(12)
    out["mean_word"] = round(float(np.mean([len(w) for w in words])), 3)
    out["ioc_total"] = round(ioc(a), 4)
    out["ioc_total_x29"] = round(29 * ioc(a), 4)
    print("%d runes in %d words, %d distinct runes, %d doublets (%.3f per cent), %d F runes"
          % (N, len(words), len(set(ct)), dbl, 100.0 * dbl / (N - 1), out["F_runes"]), flush=True)
    print("word lengths: mean %.2f, top %s" % (out["mean_word"], out["word_lengths"]), flush=True)
    print("IoC x29 = %.4f (uniform 1.0, English 1.8)" % out["ioc_total_x29"], flush=True)

    # per-column IoC, every candidate key length: a periodic additive key leaves columns non-uniform
    cols = {}
    for L in range(1, 27):
        v = np.mean([ioc(a[i::L]) for i in range(L)])
        cols[L] = round(float(v), 4)
    out["column_ioc_x29"] = {k: round(29 * v, 3) for k, v in cols.items()}
    best = sorted(cols.items(), key=lambda kv: -kv[1])[:6]
    print("mean column IoC x29, best lengths: %s" % [(L, round(29 * v, 3)) for L, v in best], flush=True)
    print("  L=1..12: %s" % [round(29 * cols[L], 3) for L in range(1, 13)], flush=True)

    # repeated substrings: distances are the classical key-length evidence
    pos = collections.defaultdict(list)
    for i in range(N - 3):
        pos[tuple(ct[i:i + 4])].append(i)
    gaps = collections.Counter()
    for k, ps in pos.items():
        if len(ps) > 1:
            for i in range(len(ps)):
                for j in range(i + 1, len(ps)):
                    gaps[ps[j] - ps[i]] += 1
    out["repeats4"] = int(sum(1 for ps in pos.values() if len(ps) > 1))
    out["top_gaps"] = gaps.most_common(12)
    print("repeated 4-grams: %d; most common distances %s" % (out["repeats4"], out["top_gaps"]), flush=True)

    # does the printed structure look LP2-like?
    out["raw_chars"] = len(raw)
    out["lines"] = raw.count("\n")
    out["page_marks"] = raw.count("%")
    with io.open(os.path.join(HERE, "c20_tier%s_diag.json" % TIER), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_tier%s_diag.json" % TIER)


if __name__ == "__main__":
    main()
