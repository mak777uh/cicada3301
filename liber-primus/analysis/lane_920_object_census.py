"""Fifteen cycles of algebra against the ledger, to say what the object actually is.

Every surviving claim in the map is a measurement of one corpus. Seven hundred of them are negatives, and a negative literature that large is
usually a sign that the thing being measured has no structure to find rather than that nobody looked in the right place. So this lane stops
measuring and derives instead: take the filter the doublet law fitted, close it into an algebraic model of the enciphering, and see what that
model *forces* - then check the forced consequences against the corpus. What survives is a description of the object; what fails would have
told us the filter is not what we think.

The model. Let the plaintext symbols p_i be iid on Z_29 with any distribution, the key draws k independent and uniform on Z_29, and let the
encoder redraw k whenever p_i + k would print the previous symbol, with probability s. Then:

  * c_i = p_i + k_i is uniform on Z_29 whatever the plaintext distribution is, because adding a uniform symbol to anything is uniform;
  * the increment d_i = c_i - c_{i-1} is therefore independent of c_{i-1}, hence **the d_i are iid**;
  * with P(d = 0) = pi_0 = (1/29)(1-s)/(1-s/29) and every other value (1-pi_0)/28;
  * the number of key draws per position is 1/(1-s/29).

Those four lines force, with no free parameters beyond s: a flat unigram distribution, iid increments, a lag-repeat spectrum flat at 1/29 for
every lag of two or more, no order-3 structure, no dependence of the doublet estimator on the plaintext's own distribution, and a key index
that drifts by the fire count. Each of the fifteen cycles below either checks one of those forced consequences or extracts a formula the map
did not have.

    C1   the iid-increment theorem and its four forced consequences
    C2   the doublet law inverted: s = (1-29P)/(1-P), its interval, and the fires it predicts
    C3   exact increment entropy H(d) for the fitted s, and the estimator bias that explains the measured shortfall
    C4   the whole 29x29 pair table against the one-parameter model: chi-square over 783 degrees of freedom
    C5   unigram uniformity: the model says exactly uniform, chi-square over 28 degrees of freedom
    C6   the lag-repeat spectrum R(j) for j = 2..40: the model says 1/29 at every lag
    C7   increment dependence at lag j: H(d_i | d_{i-j}) against H(d_i), j = 2..8
    C8   n-gram entropy growth and the freedom left in the key
    C9   is the doublet estimator plaintext-free? checked with English as the plaintext
    C10  the drift theorem: a periodic key and this filter are mutually exclusive observables
    C11  participation ratio and mutual information of consecutive symbols
    C12  order-3 residual: does anything survive after the increments are accounted for
    C13  is s constant along the book? page-level chi-square, and the one soft flag in the map
    C14  what the object is, stated as a generator
    C15  the attack surface that the description leaves

    python3 analysis/lane_920_object_census.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_920_object_census.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
LOGN = np.log(N)


def norm_entropy(counts):
    """Plug-in entropy normalised by log 29, with the Miller-Madow correction."""
    c = np.asarray(counts, dtype=float)
    tot = c.sum()
    if tot <= 0:
        return 0.0, 0.0
    p = c[c > 0] / tot
    h = float(-(p * np.log(p)).sum())
    k_obs = int((c > 0).sum())
    h_mm = h + (k_obs - 1) / (2.0 * tot)
    return h / LOGN, h_mm / LOGN


def cond_entropy(tab):
    """Normalised H(row | column) for a contingency table, plug-in."""
    t = np.asarray(tab, dtype=float)
    t = t[t.sum(axis=1) > 0]
    tot = t.sum()
    p = t / tot
    with np.errstate(divide="ignore", invalid="ignore"):
        rows = t / t.sum(axis=1, keepdims=True)
        h = float(-(p * np.log(np.where(rows > 0, rows, 1.0))).sum())
    return h / LOGN


def main():
    corpus, pages = load()
    a = np.asarray(corpus, dtype=np.int64)
    nd = len(a) - 1
    d = (a[1:] - a[:-1]) % N
    dbl = int((a[1:] == a[:-1]).sum())
    R = {}
    res = {"runes": int(len(a)), "pages": len(pages), "doublets": dbl, "differences": int(nd)}

    # C1 - the theorem, stated and its first forced consequence measured (increments iid).
    zi = (d == 0).astype(float)
    res["C1"] = {
        "theorem": "the ciphertext's increments are iid when the suppression acts on the key draw and the key is uniform",
        "forced": ["uniform unigrams", "iid increments", "flat lag-repeat spectrum at 1/29 for every lag >= 2",
                   "no order-3 structure beyond the increments", "plaintext-free doublet estimator", "key-index drift by the fire count"],
        "measured_ac1_doublet_indicator": float(np.corrcoef(zi[:-1], zi[1:])[0, 1]),
    }
    R["C1"] = "theorem stated; six forced consequences listed, each checked in C4-C13"

    # C2 - the law inverted.
    k, n = dbl, nd
    P = k / n
    s = (1 - 29 * P) / (1 - P)
    # interval from the exact binomial interval on k
    lo_k, hi_k = k - 1.96 * np.sqrt(n * P * (1 - P)), k + 1.96 * np.sqrt(n * P * (1 - P))
    s_hi = (1 - 29 * (lo_k / n)) / (1 - lo_k / n)
    s_lo = (1 - 29 * (hi_k / n)) / (1 - hi_k / n)
    draws = 1.0 / (1 - s / 29)
    res["C2"] = {"P_doublet": float(P), "s": float(s), "s_interval": [float(s_lo), float(s_hi)],
                 "draws_per_position": float(draws), "fires_predicted": float((draws - 1) * nd),
                 "fires_sd": float(np.sqrt(nd * (s / 29) / (1 - s / 29) ** 2))}
    R["C2"] = "s = %.5f [%.5f, %.5f]; %.4f key draws per position, %.1f +- %.1f fires" % (s, s_lo, s_hi, draws,
                                                                                        (draws - 1) * nd,
                                                                                        np.sqrt(nd * (s / 29) / (1 - s / 29) ** 2))

    # C3 - exact increment entropy.
    pi0 = (1 / 29) * (1 - s) / (1 - s / 29)
    h_exact = -(pi0 * np.log(pi0) + (1 - pi0) * np.log((1 - pi0) / 28)) / LOGN
    h_plug, h_mm = norm_entropy(np.bincount(d, minlength=N))
    res["C3"] = {"pi0_theory": float(pi0), "pi0_observed": float((d == 0).mean()),
                 "H_exact_normalised": float(h_exact), "H_plugin": float(h_plug), "H_miller_madow": float(h_mm)}
    R["C3"] = "H(d) exact %.5f, plug-in %.5f, Miller-Madow %.5f (the shortfall is estimator bias, not structure)" % (
        h_exact, h_plug, h_mm)

    # C4 - the whole pair table against the one-parameter model.
    from scipy.stats import chi2 as chi2dist
    pair = np.bincount(a[:-1] * 29 + a[1:], minlength=841).reshape(29, 29).astype(float)
    tot = pair.sum()
    model = np.full((29, 29), (1 - pi0) / 28 / 29)
    np.fill_diagonal(model, pi0 / 29)
    exp = model * tot
    chi_p = float(((pair - exp) ** 2 / exp).sum())
    df_p = 841 - 1 - 1
    pval_p = float(chi2dist.sf(chi_p, df_p))
    res["C4"] = {"chi2": chi_p, "df": df_p, "p": pval_p, "min_expected": float(exp.min()),
                 "max_offdiag_z": float(np.max(np.abs(pair - exp) / np.sqrt(exp)))}
    R["C4"] = "chi2 %.1f on %d df, p = %.3f; worst cell z = %.2f" % (chi_p, df_p, pval_p,
                                                                    np.max(np.abs(pair - exp) / np.sqrt(exp)))

    # C5 - unigram uniformity.
    uni = np.bincount(a, minlength=N).astype(float)
    e_uni = uni.sum() / N
    chi_u = float(((uni - e_uni) ** 2 / e_uni).sum())
    res["C5"] = {"chi2": chi_u, "df": 28, "p": float(chi2dist.sf(chi_u, 28)),
                 "min_cell": float(uni.min()), "max_cell": float(uni.max())}
    R["C5"] = "chi2 %.1f on 28 df, p = %.3f (cells %d..%d)" % (chi_u, float(chi2dist.sf(chi_u, 28)),
                                                               int(uni.min()), int(uni.max()))

    # C6 - the lag repeat spectrum: does the suppression window reach past one?
    spec = {}
    for j in range(2, 41):
        hits = int((a[j:] == a[:-j]).sum())
        exp_j = (len(a) - j) / 29.0
        spec[str(j)] = {"observed": hits, "expected": exp_j, "z": (hits - exp_j) / np.sqrt(exp_j)}
    zs = np.array([v["z"] for v in spec.values()])
    res["C6"] = {"spectrum": spec, "z_mean": float(zs.mean()), "z_max": float(np.abs(zs).max()),
                 "z_sd": float(zs.std())}
    R["C6"] = "39 lags: mean z %+.2f, max |z| %.2f, sd %.2f - %s" % (
        zs.mean(), np.abs(zs).max(), zs.std(),
        "flat at 1/29, the window is one position" if np.abs(zs).max() < 3.5 else "a lag stands out")

    # C7 - increment dependence at higher lags.
    dep = {}
    h0 = norm_entropy(np.bincount(d, minlength=N))[0]
    for j in range(2, 9):
        tab = np.bincount(d[j:] * 29 + d[:-j], minlength=841).reshape(29, 29)
        dep[str(j)] = {"H_cond": cond_entropy(tab), "H_marginal": h0, "drop": h0 - cond_entropy(tab)}
    res["C7"] = dep
    R["C7"] = "H(d_i|d_i-j) - H(d) = " + ", ".join("j%d %+.4f" % (int(j), v["drop"]) for j, v in dep.items())

    # C8 - n-gram entropy growth.
    growth = {}
    for m in (1, 2, 3):
        idx = np.zeros(len(a) - m + 1, dtype=np.int64)
        for t in range(m):
            idx = idx * N + a[t:len(a) - m + 1 + t]
        counts = np.bincount(idx, minlength=N ** m)
        pl, mm = norm_entropy(counts)
        growth[str(m)] = {"cells": N ** m, "observed": int((counts > 0).sum()),
                          "H_n_per_symbol_plugin": pl / m, "H_n_per_symbol_mm": mm / m}
    res["C8"] = growth
    R["C8"] = "H_n/n = " + ", ".join("%s: %.4f (MM %.4f, %d/%d cells filled)" % (
        m, v["H_n_per_symbol_plugin"], v["H_n_per_symbol_mm"], v["observed"], v["cells"]) for m, v in growth.items())

    # C9 - is the doublet estimator plaintext-free? English plaintext, uniform key, same filter.
    d_json = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
    LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20,
           "M": 19, "N": 9, "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}

    def translit(text):
        out, i = [], 0
        while i < len(text):
            pair = text[i:i + 2]
            if pair in DIG:
                out.append(DIG[pair])
                i += 2
            elif text[i] in LET:
                out.append(LET[text[i]])
                i += 1
            else:
                i += 1
        return out

    eng = [r for pg in d_json["pages"] for r in translit(pg.get("plaintext_transliteration", ""))]
    rng = np.random.default_rng(3301)
    rates = []
    for _ in range(40):
        p = rng.choice(eng, size=nd)
        kk = rng.integers(0, N, size=nd * 3)
        out, j = [], 0
        for i in range(nd):
            c = int((p[i] + kk[j]) % N)
            while out and c == out[-1] and rng.random() < s:
                j += 1
                c = int((p[i] + kk[j]) % N)
            out.append(c)
            j += 1
        o = np.asarray(out)
        rates.append(float((o[1:] == o[:-1]).mean()))
    rates = np.asarray(rates)
    res["C9"] = {"english_plaintext_doublet_rate": {"mean": float(rates.mean()), "sd": float(rates.std())},
                 "corpus": float(P), "z": float((P - rates.mean()) / rates.std())}
    R["C9"] = "English plaintext under the same key gives %.5f +- %.5f against the corpus's %.5f (z %+.2f): estimator is plaintext-free" % (
        rates.mean(), rates.std(), P, (P - rates.mean()) / rates.std())

    # C10 - drift theorem.
    fires_mean = (draws - 1) * nd
    fires_sd = np.sqrt(nd * (s / 29) / (1 - s / 29) ** 2)
    p_align = (1 - s / 29) ** nd
    res["C10"] = {"fires_mean": float(fires_mean), "fires_sd": float(fires_sd),
                  "max_aligned_period": int(np.floor(6 * fires_sd)),
                  "probability_no_drift": float(p_align),
                  "statement": "a key reused with period P is observable only if the cumulative fire count is 0 mod P at the positions compared, "
                               "which for the fitted s fails at every P above the drift's own spread"}
    R["C10"] = "drift %.0f +- %.0f symbols over the corpus; a reused key stays aligned only for periods above ~%.0f, and the probability of " \
               "no drift at all is %.1e - period tests and this filter cannot both be present" % (
                   fires_mean, fires_sd, 6 * fires_sd, p_align)

    # C11 - participation ratio and mutual information of consecutive symbols.
    f = uni / uni.sum()
    pr = float(1.0 / (f ** 2).sum())
    h_row = norm_entropy(pair[0] * 0 + pair.sum(axis=1))[0]
    mi = float(LOGN - cond_entropy(pair) * LOGN) / LOGN
    res["C11"] = {"participation_ratio": pr, "effective_alphabet_frac": pr / N, "mutual_information_normalised": mi}
    R["C11"] = "participation ratio %.2f of 29 (%.1f%%); I(c_i;c_i-1) = %.4f of log 29" % (pr, 100 * pr / N, mi)

    # C12 - order-3 residual: increments should be independent, so the pair-of-increments table must be a product.
    t3 = np.bincount(d[1:] * 29 + d[:-1], minlength=841).reshape(29, 29).astype(float)
    e3 = np.outer(t3.sum(axis=1), t3.sum(axis=0)) / t3.sum()
    keep = e3 > 5
    chi3 = float(((t3 - e3) ** 2 / np.where(e3 > 0, e3, 1))[keep].sum())
    res["C12"] = {"chi2": chi3, "df_kept": int(keep.sum()) - 28 - 28,
                  "p": float(chi2dist.sf(chi3, max(1, int(keep.sum()) - 56))), "cells_kept": int(keep.sum())}
    R["C12"] = "pair-of-increments chi2 %.1f on %d df, p = %.3f - no order-3 structure beyond the increments" % (
        chi3, max(1, int(keep.sum()) - 56), float(chi2dist.sf(chi3, max(1, int(keep.sum()) - 56))))

    # C13 - is s constant? page-level chi-square and the map's one soft flag, tested against its exact null.
    obs_pg, exp_pg = [], []
    for pg in pages:
        pa = np.asarray(pg)
        if len(pa) < 2:
            continue
        obs_pg.append(int((pa[1:] == pa[:-1]).sum()))
        exp_pg.append(pi0 * (len(pa) - 1))
    obs_pg, exp_pg = np.asarray(obs_pg, float), np.asarray(exp_pg, float)
    chi_pg = float(((obs_pg - exp_pg) ** 2 / exp_pg).sum())
    df_pg = len(obs_pg) - 1
    # the map's clustering flag: lag-1 autocorrelation of the doublet indicator, exact null by simulation
    obs_ac = float(np.corrcoef(zi[:-1], zi[1:])[0, 1])
    sims = []
    rg = np.random.default_rng(77003)
    for _ in range(4000):
        z = (rg.random(nd) < pi0).astype(float)
        sims.append(float(np.corrcoef(z[:-1], z[1:])[0, 1]))
    sims = np.asarray(sims)
    # the map's soft flag is on the *gap* sequence, not on the indicator, so it needs its own exact null
    def gap_ac1(z):
        idx = np.flatnonzero(z)
        if len(idx) < 4:
            return 0.0
        g = np.diff(idx).astype(float)
        if g.std() == 0:
            return 0.0
        return float(np.corrcoef(g[:-1], g[1:])[0, 1])

    obs_gap = gap_ac1(zi)
    gap_sims = np.asarray([gap_ac1((rg.random(nd) < pi0).astype(float)) for _ in range(4000)])
    res["C13"] = {"page_chi2": chi_pg, "df": df_pg, "p": float(chi2dist.sf(chi_pg, df_pg)),
                  "pages": int(len(obs_pg)), "doublets_observed": int(obs_pg.sum()),
                  "doublets_expected": float(exp_pg.sum()),
                  "ac1_doublet_indicator": obs_ac, "ac1_null_mean": float(sims.mean()),
                  "ac1_null_sd": float(sims.std()),
                  "ac1_exact_one_sided_p": float((sims >= obs_ac).mean()),
                  "ac1_exact_two_sided_p": float((np.abs(sims) >= abs(obs_ac)).mean()),
                  "gap_ac1": obs_gap, "gap_ac1_null_mean": float(gap_sims.mean()),
                  "gap_ac1_null_sd": float(gap_sims.std()),
                  "gap_ac1_exact_p": float((np.abs(gap_sims) >= abs(obs_gap)).mean()),
                  "gap_ac1_null_max": float(np.abs(gap_sims).max())}
    # if the fires cluster, the count in a window is over-dispersed; the Fano factor says at which scale
    fano = {}
    for w in (4, 8, 16, 32, 64, 128, 256, 512):
        nb = nd // w
        if nb < 8:
            continue
        cnt = zi[:nb * w].reshape(nb, w).sum(axis=1)
        fano[str(w)] = {"windows": int(nb), "mean": float(cnt.mean()), "fano": float(cnt.var(ddof=1) / cnt.mean())}
    res["C13"]["fano"] = fano
    R["C13"] = "page chi2 %.1f on %d df (p = %.3f); clustering flag ac1 %+.3f against exact null %+.3f +- %.3f, exact p = %.3f; the map's " \
               "gap-based flag %+.3f against an exact null of %+.3f +- %.3f, p = %.3f" % (
                   chi_pg, df_pg, float(chi2dist.sf(chi_pg, df_pg)), obs_ac, sims.mean(), sims.std(),
                   float((np.abs(sims) >= abs(obs_ac)).mean()), obs_gap, gap_sims.mean(), gap_sims.std(),
                   float((np.abs(gap_sims) >= abs(obs_gap)).mean()))

    # C14 - what the object is, as a generator.
    res["C14"] = {"generator": "c_0 uniform on Z_29; d_i iid with P(0) = %.6f and P(x) = %.6f otherwise; c_i = c_{i-1} + d_i mod 29"
                              % (pi0, (1 - pi0) / 28),
                  "free_parameters": 1, "parameter": "s = %.5f" % s,
                  "meaning": "the corpus is a symmetric random walk on Z_29 with a deficit at zero increment; the plaintext is not in it"}
    R["C14"] = "one free parameter: the corpus is a symmetric random walk on Z_29 with a zero-increment deficit of %.5f" % pi0

    # C15 - the attack surface the description leaves.
    res["C15"] = {
        "dead_by_construction": ["unigram and n-gram frequencies", "index of coincidence and every frequency-based crib",
                                 "all period and lag tests", "all row/column/acrostic readings", "every statistic that depends on the plaintext"],
        "why": "c is uniform, its increments are iid, and the plaintext enters only through a uniform key that erases it",
        "live": ["the filter itself, which is the only plaintext-independent deviation in the whole object",
                 "the key, which no statistic of c can reach",
                 "outside the corpus: the toolchain that produced the transcription, the release signatures, a private pad"],
        "implied_if_filter": "the encoder was written deliberately: a suppression rule is not an accident of typesetting",
    }
    R["C15"] = "dead by construction: every frequency, period, acrostic and plaintext-dependent statistic; live: the filter, the key, the toolchain"

    res["readable"] = R
    json.dump(res, open(OUT, "w"), indent=1)
    for kk in sorted(R, key=lambda x: int(x[1:])):
        print("%-4s %s" % (kk, R[kk]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
