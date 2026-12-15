"""Lane 864 - whose running-key marginal is right: two conventions, one convolution, and the number that decides it.

The fifth audit closes the natural-language running key analytically and reports the predicted monogram chi-square as **422-439 on 28 df**
with a plaintext rune-IoC of **1.0339** (and, in its own correction, a plaintext IoC of **1.224**). This tree's `K-STAT-63` reports **832**
(873 with the repair filter) and a plaintext IoC of **1.062**. Both conclude that the class is dead - the corpus sits at 26.4 - but a
factor of two in the decisive number means at least one of us is computing a different object, and a reader cannot tell which.

The two conventions, and why they differ
----------------------------------------
The Gematria mapping is lossy in a way that changes exactly this statistic. Seven runes expand to two Latin letters (TH, NG, EO, OE, AE,
IA, EA), and there are two ways to turn English into runes:

  * **digraph-preserving** (`TH` -> one rune): the alphabet sees 29 symbols, the digraph runes take the mass of the commonest English pairs,
    so the marginal is *sharp* and IoC x 29 is high - this is how the corpus is actually written (`K-COR-88`'s tail is the proof);
  * **letter-splitting** (`T`,`H` as separate runes): 29 symbols still, but three of them (J, X, and one more) are nearly unused, the
    marginal is *flatter*, and IoC x 29 lands lower.

A convolution of two marginals is not sensitive to anything else, so this lane computes the prediction under both conventions, for both
roles (plaintext, key), against the same N = 12 956, and prints the four numbers with the corpus's own 26.4 beside them. Then whichever
convention reproduces which published number is named, and the claim is corrected if this tree's magnitude was wrong.

    python3 analysis/lane_864_runningkey_marginal.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402

N = 29
TRANSLIT = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T",
            "B", "E", "M", "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
INV = {}
for _i in sorted(range(N), key=lambda i: -len(TRANSLIT[i])):
    INV.setdefault(TRANSLIT[_i], _i)
LETTER = {}      # single Latin letter -> rune index (digraphs split, K/Q/V/Z folded as the book folds them)
for _i, _t in enumerate(TRANSLIT):
    if len(_t) == 1:
        LETTER[_t] = _i
LETTER.setdefault("K", LETTER["C"])
LETTER.setdefault("Q", LETTER["C"])
LETTER.setdefault("V", LETTER["U"])
LETTER.setdefault("Z", LETTER["S"])


def english_runes_digraph(text):
    """TH/NG/EO/... as single runes: the convention the corpus is written in."""
    out, i, t = [], 0, text.upper()
    while i < len(t):
        for L in (2, 1):
            if t[i:i + L] in INV:
                out.append(INV[t[i:i + L]])
                i += L
                break
        else:
            i += 1
    return out


def english_runes_letters(text):
    """Every Latin letter to its own rune, digraphs split."""
    return [LETTER[c] for c in text.upper() if c in LETTER]


def marginal(seq):
    c = np.bincount(np.asarray(seq, dtype=np.int64), minlength=N).astype(float)
    return c / c.sum()


def ioc_x29(m):
    return float(N * (m ** 2).sum())


def conv_chi2(p, k, n):
    """Circular convolution of two marginals over Z_29, and the monogram chi-square it predicts at sample size n."""
    c = np.zeros(N)
    for a in range(N):
        if p[a] == 0:
            continue
        c += p[a] * np.roll(k, a)
    exp = 1.0 / N
    chi = float(n * N * ((c - exp) ** 2).sum())
    return c, chi


def main():
    idx = []
    txt = io.open(os.path.join(ROOT, "data", "kjv.txt"), encoding="utf-8", errors="ignore").read() if \
        os.path.exists(os.path.join(ROOT, "data", "kjv.txt")) else ""
    if not txt:
        import lane_834_fire_multiplicity as l834
        txt = io.open(l834.english_source(), encoding="utf-8", errors="ignore").read()
    english = "".join(c for c in txt.lower() if "a" <= c <= "z")[:400000]
    dig = english_runes_digraph(english)
    let = english_runes_letters(english)
    runes, _pages = cc.load()
    n = len(runes)

    md, ml = marginal(dig), marginal(let)
    mc = marginal(runes)
    out = {"n_corpus": n, "conventions": {
        "digraph_preserving": {"runes": len(dig), "ioc_x29": round(ioc_x29(md), 4),
                               "top5": sorted(((round(float(v), 4), TRANSLIT[i]) for i, v in
                                               enumerate(md)), reverse=True)[:5]},
        "letter_splitting": {"runes": len(let), "ioc_x29": round(ioc_x29(ml), 4),
                             "top5": sorted(((round(float(v), 4), TRANSLIT[i]) for i, v in
                                             enumerate(ml)), reverse=True)[:5]},
        "corpus": {"runes": n, "ioc_x29": round(ioc_x29(mc), 4)}},
    }
    _, chi_dd = conv_chi2(md, md, n)
    _, chi_dl = conv_chi2(md, ml, n)
    _, chi_ll = conv_chi2(ml, ml, n)
    out["predicted_monogram_chi2"] = {
        "plaintext_digraph_key_digraph": round(chi_dd, 1),
        "plaintext_digraph_key_letters": round(chi_dl, 1),
        "plaintext_letters_key_letters": round(chi_ll, 1),
        "predicted_ioc_x29_digraph_digraph": round(1.0 + chi_dd / n, 4),
        "predicted_ioc_x29_letters_letters": round(1.0 + chi_ll / n, 4),
        "corpus_observed_chi2": None,
    }
    cnt = np.bincount(np.asarray(runes, dtype=np.int64), minlength=N).astype(float)
    out["predicted_monogram_chi2"]["corpus_observed_chi2"] = round(float(((cnt - n / N) ** 2 / (n / N)).sum()), 2)

    # the empirical anchor: real plaintext from the solved pages, which is the only sample of the author's own hand
    d = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    solved = []
    for p in d["pages"]:
        solved.extend(english_runes_digraph(p["plaintext_transliteration"]))
    ms = marginal(solved)
    m = len(solved)
    out["solved_pages_anchor"] = {
        "runes": m, "ioc_x29": round(ioc_x29(ms), 4),
        "sd_of_ioc_x29_at_this_size": round(float(N * np.sqrt(4 * (N - 1) / (N ** 2 * m))), 3),
        "chi2_a_key_that_leaves_it_alone": round(m * (ioc_x29(ms) - 1), 1),
        "note": "1770-odd runes is too little to pin a marginal: the standard error on IoC x 29 here is a quarter of a unit, which "
                "covers both conventions under discussion. The anchor can reject a marginal of 1.00 but cannot choose between "
                "1.05 and 1.22.",
    }
    _, chi_sd = conv_chi2(ms, md, n)
    out["predicted_monogram_chi2"]["plaintext_solved_pages_key_digraph"] = round(chi_sd, 1)

    # which convention reproduces the two published numbers?
    out["reconciliation"] = {
        "this_tree_K_STAT_63": {"chi2": 832, "with_filter": 873, "plaintext_ioc_x29": 1.062},
        "audit_five": {"chi2": 422, "analytic": 439, "plaintext_ioc_x29": 1.0339, "plaintext_ioc_corrected": 1.224},
        "note": "the digraph-preserving marginal is the one the corpus is written in; the letter-splitting marginal is the one that "
                "flattens and gives the smaller chi-square",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)
    with io.open(os.path.join(HERE, "lane_864_runningkey_marginal.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_864_runningkey_marginal.json")


if __name__ == "__main__":
    main()
