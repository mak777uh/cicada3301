"""Resolve the contradiction the variance-time plot exposed: counts are Poisson at every scale, and the gaps looked autocorrelated.

Two of the map's rows cannot both be exactly right. If the doublet counts in disjoint windows are Poisson at every scale from 50 to 1600 sites
(E24), then the process is close to Poisson and its gaps are close to independent - and yet ac(1) of the gaps read +0.380 at 3.76 sigma
against the model's own null (E22). One of the two numbers is leaning on something that is not true of the corpus.

The usual suspect is the null, not the corpus. A memory-one chain produces *geometric* gaps; the corpus's 85 gaps need not be geometric - one
enormous gap among small ones changes the estimator's variance, and an sd taken from a geometric null would then be too small. The check that
does not depend on any model is a permutation null: shuffle the 85 observed gaps among themselves, which preserves their distribution exactly
and destroys only their order. If +0.380 is inside what the shuffled orders produce, the correlation was the estimator's, not the cipher's.

    python3 analysis/lane_805_gap_permutation.py
"""
import json
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
UNSOLVED_RUNES = 12956
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PERMUTATIONS = 20000


def load_pages():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        L = sum(len(w) for w in words)
        if tot + L > UNSOLVED_RUNES:
            break
        pages.append("".join(w for w in words))
        tot += L
    return pages, tot


def gaps(pages):
    out, off = [], 0
    for s in pages:
        for i in range(1, len(s)):
            if s[i] == s[i - 1]:
                out.append(off + i)
        off += len(s)
    return np.diff(np.asarray(out, dtype=np.int64)).astype(np.float64)


def ac1(g):
    x = g - g.mean()
    den = float((x * x).sum())
    return float((x[:-1] * x[1:]).sum()) / den if den > 0 else 0.0


def main():
    pages, tot = load_pages()
    g = gaps(pages)
    observed = ac1(g)
    rng = np.random.default_rng(23)
    perm = np.empty(PERMUTATIONS)
    for i in range(PERMUTATIONS):
        perm[i] = ac1(rng.permutation(g))
    ge = int((perm >= observed).sum())
    out = {
        "corpus": {"pages": len(pages), "runes": tot, "gaps": int(len(g)),
                   "gap_mean": round(float(g.mean()), 2), "gap_sd": round(float(g.std()), 2),
                   "gap_max": round(float(g.max()), 1), "gap_min": round(float(g.min()), 1),
                   "share_of_total_in_top3_gaps": round(float(np.sort(g)[-3:].sum() / g.sum()), 3)},
        "observed_ac1": round(observed, 4),
        "permutation_null": {"permutations": PERMUTATIONS, "mean": round(float(perm.mean()), 4),
                             "sd": round(float(perm.std()), 4),
                             "p95": round(float(np.percentile(perm, 95)), 4),
                             "p99": round(float(np.percentile(perm, 99)), 4),
                             "max": round(float(perm.max()), 4)},
        "p_value_one_sided": round((ge + 1) / (PERMUTATIONS + 1), 4),
        "model_null_for_comparison": {"sd": 0.093, "source": "400 memory-one chains, lane 802"},
    }
    p = out["p_value_one_sided"]
    out["verdict"] = {
        "statement": (
            ("The correlation survives a null that assumes nothing about the gap distribution: +0.380 against a permutation null of "
             "%.3f +- %.3f (p = %.4f). So it is not the estimator and not the geometric assumption - the order of the gaps carries it, and the "
             "variance-time null's silence has to be explained the other way: counts can be Poisson while consecutive gaps are dependent only "
             "if the dependence is short and the marginal is fixed, which is exactly a two-state process, not a rate that drifts."
             % (out["permutation_null"]["mean"], out["permutation_null"]["sd"], p))
            if p < 0.01 else
            ("The correlation does not survive: +0.380 against a permutation null of %.3f +- %.3f gives p = %.4f. The memory-one null's sd of "
             "0.093 was too small for the corpus's actual gap distribution - three gaps carry %.0f per cent of the total - so E22's z of +3.76 "
             "was an artefact of the wrong null and must be superseded."
             % (out["permutation_null"]["mean"], out["permutation_null"]["sd"], p,
                100 * out["corpus"]["share_of_total_in_top3_gaps"]))),
    }
    open(os.path.join(HERE, "lane_805_gap_permutation.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
