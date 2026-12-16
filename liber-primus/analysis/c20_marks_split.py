"""Tier 2's marks against the register it should have: English prose split at random.

Measured on the same alphabet, Wells' prose has a mean word of 4.06 runes and 6.50 per cent one-rune words; the KJV has 3.73 and 2.51. Tier 1's printed marks are 4.18
and 6.0, and tier 3's are 4.08 and 4.2 - both what English prose gives, which is the first real evidence that the marks of this benchmark *are* the plaintext's words
and that A16-02's negative was about the shelf rather than the marks. Tier 2 is the outlier: 3.15 and 12.1, more words per rune than any of them.

A single-parameter model explains that shape without any new text: take English words and split a fraction q of them at a uniformly random internal position. Splitting
lengthens the count, shortens the mean, and creates one-rune stubs - exactly the three things tier 2 does. So q is fitted by chi-square over a grid, and the same fit
runs on tier 3 as a control, where q should come out at zero. If one q fits tier 2's whole histogram, the marks are English words that have been broken; if nothing
fits, tier 2's plaintext is not this register at all, which is its own answer.

    python3 analysis/c20_marks_split.py
"""
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
SEPS = set("-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^")
WORD = re.compile(r"[A-Za-z]+")
HI = 12


def eng_len(word):
    t, i, n = word.upper(), 0, 0
    while i < len(t):
        if t[i:i + 2] in DIG:
            n += 1
            i += 2
        elif t[i] in LET:
            n += 1
            i += 1
        else:
            i += 1
    return n


def printed_lengths(tier):
    raw = io.open(os.path.join(HERE, "c20", "tier%s.txt" % tier), encoding="utf-8").read()
    words, cur = [], []
    for ch in raw:
        if ch in cc.IDX:
            cur.append(ch)
        elif ch in SEPS:
            if cur:
                words.append(len(cur))
                cur = []
    if cur:
        words.append(len(cur))
    return np.asarray(words, dtype=np.int64)


def hist(lens):
    h = np.bincount(np.minimum(lens, HI), minlength=HI + 1)[1:HI + 1].astype(float)
    return h


def split_model(base, q, n, rng, reps=200):
    """the length histogram after splitting a fraction q of English words at a random internal point"""
    acc = np.zeros(HI, dtype=float)
    for _ in range(reps):
        pick = base[rng.integers(0, len(base), n * 2)]
        out = []
        for L in pick:
            if len(out) >= n:
                break
            if L >= 2 and rng.random() < q:
                cut = int(rng.integers(1, L))
                out.append(cut)
                out.append(L - cut)
            else:
                out.append(L)
        acc += hist(np.asarray(out[:n], dtype=np.int64))
    return acc / reps


def chi2(obs, exp):
    keep = exp > 3
    if keep.sum() < 3:
        return 1e9, 0
    o, e = obs[keep], exp[keep]
    e = e * o.sum() / e.sum()
    return float(((o - e) ** 2 / e).sum()), int(keep.sum()) - 1


def main():
    base = np.asarray([eng_len(w) for w in WORD.findall(io.open(os.path.join(HERE, "c20", "wells.txt"), encoding="utf-8", errors="ignore").read())])
    base = base[(base >= 1) & (base <= HI)]
    rng = np.random.default_rng(921)
    out = {"base_mean": round(float(base.mean()), 3), "base_one_pct": round(100 * float((base == 1).mean()), 2), "tiers": {}}
    print("base (Wells prose, same alphabet): %d words, mean %.2f, one-rune %.2f per cent" % (len(base), base.mean(), 100 * (base == 1).mean()), flush=True)

    for tier in ("2", "3"):
        lens = printed_lengths(tier)
        obs = hist(lens)
        best = {"chi2": 1e18}
        for q in np.arange(0.0, 0.75, 0.025):
            exp = split_model(base, float(q), len(lens), rng)
            c, df = chi2(obs, exp)
            if c < best["chi2"]:
                best = {"q": round(float(q), 3), "chi2": round(c, 1), "df": df,
                        "chi2_per_df": round(c / max(df, 1), 2),
                        "mean_expected": round(float((exp * np.arange(1, HI + 1)).sum() / exp.sum()), 3),
                        "one_pct_expected": round(100 * float(exp[0] / exp.sum()), 2)}
        out["tiers"][tier] = {"words": int(len(lens)), "mean": round(float(lens.mean()), 3),
                              "one_pct": round(100 * float((lens == 1).mean()), 2),
                              "hist": obs.astype(int).tolist(), "best_fit": best}
        print("tier %s: %d words, mean %.2f, one-rune %.2f per cent -> best fit q = %.3f (expected mean %.2f, one-rune %.2f), chi2 %.1f on %d df (%.2f per df)"
              % (tier, len(lens), lens.mean(), 100 * (lens == 1).mean(), best["q"], best["mean_expected"],
                 best["one_pct_expected"], best["chi2"], best["df"], best["chi2_per_df"]), flush=True)
        print("   histogram: %s" % obs.astype(int).tolist(), flush=True)

    t2 = out["tiers"]["2"]
    t3 = out["tiers"]["3"]
    out["verdict"] = ("tier 2's marks are English words cut apart: the single-parameter split model fits its whole histogram at q = %.3f with chi-square %.1f on %d df "
                      "(%.2f per df), while the same fit leaves tier 3 at q = %.3f - so the construction that produced tier 2 breaks words, and its plaintext is the "
                      "same register as the other two"
                      % (t2["best_fit"]["q"], t2["best_fit"]["chi2"], t2["best_fit"]["df"], t2["best_fit"]["chi2_per_df"], t3["best_fit"]["q"])
                      if t2["best_fit"]["chi2_per_df"] < 2.0 and t3["best_fit"]["q"] < 0.1 else
                      "the split model does not explain tier 2 (best q = %.3f at %.2f per df) even though the same fit leaves tier 3 alone at q = %.3f, so tier 2's "
                      "plaintext is a different register rather than broken English words"
                      % (t2["best_fit"]["q"], t2["best_fit"]["chi2_per_df"], t3["best_fit"]["q"]))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "c20_marks_split.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_split.json")


if __name__ == "__main__":
    main()
