"""Is the corpus too even? A dispersion test that would expose a balance constraint in the encoder.

The object is a symmetric random walk with a zero-increment deficit (`K-INST-423`), and every test so far has been a test of *means*: is this
distribution flat, is that rate 1/29. A mean test cannot see an encoder that balances, because balancing leaves the mean exactly where it
should be and moves the *variance*. So the question here is not "is each page uniform" but "are the page-level departures from uniform the
size they should be".

If a page is a sample of 240 draws from a flat distribution, its chi-square against flat is a draw from chi-square with 28 degrees of freedom:
mean 28, variance 56. Summed over 55 pages that is 1540 +- 55. An encoder that deliberately kept each page even - a constraint, a balanced
alphabet, a deck-shuffle construction, any mechanism that avoids repeats - would drive that sum far *below* 1540 while leaving every
individual page looking uniform. Conversely an encoder that reused symbols would drive it above.

Three statistics, all computed per page and summed, each calibrated by simulating the model itself at the corpus's page lengths:

    unigram chi-square          sensitivity to a balance constraint on the symbols
    increment chi-square        the same on the differences, where the filter lives
    page-level variance of the unigram chi-square   sensitivity to heterogeneity between pages

The null is the model, not an idealisation of it: two hundred simulations of the burn filter at the fitted suppression with the corpus's own
page lengths, so the filter's own contribution to the increment statistic is inside the null rather than assumed away.

    python analysis/lane_923_dispersion.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_923_dispersion.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
S = 0.81287
RUNS = 200


def page_stats(pgs):
    uni, inc = [], []
    for pg in pgs:
        a = np.asarray(pg, dtype=np.int64)
        if len(a) < 30:
            continue
        cu = np.bincount(a, minlength=N).astype(float)
        e = cu.sum() / N
        uni.append(float(((cu - e) ** 2 / e).sum()))
        d = (a[1:] - a[:-1]) % N
        ci = np.bincount(d, minlength=N).astype(float)
        e2 = ci.sum() / N
        inc.append(float(((ci - e2) ** 2 / e2).sum()))
    return np.asarray(uni), np.asarray(inc)


def burn_pages(lens, s, rng):
    out = []
    for n in lens:
        key = rng.integers(0, N, size=n + 8 * n // 10 + 20)
        seq, j = [], 0
        for _ in range(n):
            p = int(rng.integers(0, N))
            c = int((p + key[j]) % N)
            while seq and c == seq[-1] and rng.random() < s:
                j += 1
                c = int((p + key[j]) % N)
            seq.append(c)
            j += 1
        out.append(seq)
    return out


def main():
    corpus, pages = load()
    lens = [len(p) for p in pages]
    u, i_ = page_stats(pages)
    obs = {"pages": int(len(u)), "unigram_sum": float(u.sum()), "unigram_var": float(u.var(ddof=1)),
           "increment_sum": float(i_.sum()), "increment_var": float(i_.var(ddof=1)),
           "unigram_mean_per_page": float(u.mean()), "increment_mean_per_page": float(i_.mean())}

    rng = np.random.default_rng(923)
    nu_s, ni_s, nuv, niv = [], [], [], []
    for _ in range(RUNS):
        sim = burn_pages(lens, S, rng)
        a, b = page_stats(sim)
        nu_s.append(a.sum()); ni_s.append(b.sum()); nuv.append(a.var(ddof=1)); niv.append(b.var(ddof=1))
    null = {}
    for name, arr in (("unigram_sum", nu_s), ("increment_sum", ni_s), ("unigram_var", nuv), ("increment_var", niv)):
        v = np.asarray(arr)
        key = name
        null[key] = {"mean": float(v.mean()), "sd": float(v.std()),
                     "z_observed": float((obs[key] - v.mean()) / v.std()) if v.std() > 0 else None,
                     "min": float(v.min()), "max": float(v.max())}

    # the same two sums under pure uniform draws, to show what the filter does to the increment statistic
    plain_null = []
    for _ in range(100):
        sim = [[int(x) for x in rng.integers(0, N, size=n)] for n in lens]
        a, b = page_stats(sim)
        plain_null.append((a.sum(), b.sum()))
    pn = np.asarray(plain_null)

    result = {"observed": obs,
              "null_model": null,
              "null_uniform_draws": {"unigram_sum_mean": float(pn[:, 0].mean()), "increment_sum_mean": float(pn[:, 1].mean())},
              "runs": RUNS, "s": S,
              "reading": "a sum far below the model's mean means the encoder kept pages even, which no mean test could see"}
    json.dump(result, open(OUT, "w"), indent=1)

    print("observed: unigram sum %.0f (mean/page %.2f, var %.0f), increment sum %.0f (mean/page %.2f), %d pages"
          % (obs["unigram_sum"], obs["unigram_mean_per_page"], obs["unigram_var"], obs["increment_sum"],
             obs["increment_mean_per_page"], obs["pages"]))
    print("model null: unigram %.0f +- %.0f, increment %.0f +- %.0f, unigram var %.0f +- %.0f, increment var %.0f +- %.0f"
          % (null["unigram_sum"]["mean"], null["unigram_sum"]["sd"], null["increment_sum"]["mean"],
             null["increment_sum"]["sd"], null["unigram_var"]["mean"], null["unigram_var"]["sd"],
             null["increment_var"]["mean"], null["increment_var"]["sd"]))
    print("z: unigram sum %+.2f, increment sum %+.2f, unigram var %+.2f, increment var %+.2f"
          % (null["unigram_sum"]["z_observed"], null["increment_sum"]["z_observed"],
             null["unigram_var"]["z_observed"], null["increment_var"]["z_observed"]))
    print("uniform draws without the filter: unigram %.0f, increment %.0f"
          % (pn[:, 0].mean(), pn[:, 1].mean()))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
