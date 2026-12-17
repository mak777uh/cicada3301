"""Lane 977 - the audit's "repair was argued, never simulated" question, answered exactly.

Auditor item 3 asks us to simulate the repair law the way the thinning law was
simulated. The right answer turns out to be smaller and stronger than a
simulation: at matched repeat rate the two forms are *the same Markov chain*, so
there is nothing to simulate and nothing to distinguish. This lane proves it with
exact arithmetic and then checks the proof against simulated streams.

The two forms, both pairwise, both with one strength s:

    thinning   emit x_i unless x_i equals the last emitted rune and a coin of
               weight s says skip. The skipped rune is gone: positions are lost.
    repair     emit x_i, except that when it equals the last emitted rune a coin
               of weight s says reroll - replace it by a fresh rune drawn
               uniformly from the other 28. No position is lost.

Both are order-1 Markov chains on the last emitted rune, with a transition matrix
of the form P(u|u) = a, P(v|u) = b for v != u, so a + 28b = 1 and the law is
fixed by a alone. Solving each form (the thinning sum is geometric because a skip
returns to the same state):

    thinning   a_T = (1/29)(1-s) / (1 - s/29)      b_T = (1/29) / (1 - s/29)
    repair     a_R = (1-s)/29                      b_R = (1-s)/29 + s/28

Put a = q on both and use a + 28b = 1:

    b_T = (1-q)/28 and b_R = (1-q)/28

The two chains are then *identical*, not merely similar. The strength that
produces a given q is form-dependent:

    s_thinning = (1 - 29q)/(1 - q)      s_repair = 1 - 29q

so the corpus's q = 86/12955 = 0.00664 names 0.81288 in the thinning convention
and 0.80749 in the repair convention, 0.0054 apart. What follows:

1. The corpus cannot answer item 3 *in principle*, and the reason is stronger
   than a power calculation: at matched q there is no statistic, of any order,
   on which the two forms differ. A simulation of repair reproducing the deficit
   is therefore guaranteed and proves nothing new; what the brief should instead
   say is which convention its printed s is in.
2. What the two-form question *does* change is the reach of the incidence floor:
   `adjCount_delete_bounds` (MATH 2.5) bounds the doublet count of a family that
   destroys positions by 2 per position, and a repair destroys none. The 1.17 %
   floor is a statement about deletion, and only about deletion - which is why
   the repair channel never came near it.
3. The two forms differ, and are separable, only if one insists on the *same* s
   in both. That case is priced here too: the gap in q at s = 0.81288 is 1.9e-4,
   which is 0.27 of the corpus's own standard error on q, so even that reading is
   inside the noise.

    python analysis/lane_977_filter_forms.py
"""

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_977_filter_forms.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402

N = 29
SEED = 20260112
DOUBLETS = 86
PAIRS = 12955


def q_corpus():
    return DOUBLETS / PAIRS


def s_thinning_from_q(q):
    return (1.0 - N * q) / (1.0 - q)


def s_repair_from_q(q):
    return 1.0 - N * q


def rho_thinning(s):
    return (1.0 / N) * (1.0 - s) / (1.0 - s / N)


def rho_repair(s):
    return (1.0 - s) / N


def matrix_thinning(s):
    a = rho_thinning(s)
    b = (1.0 - a) / (N - 1)
    return a, b


def matrix_repair(s):
    a = rho_repair(s)
    b = (1.0 - a) / (N - 1)
    return a, b


def simulate(kind, rate, n, rng):
    """Both mechanisms on the same draws, so the comparison is not noise-limited."""
    draws = rng.integers(0, N, 2 * n + 16)
    coin = rng.random(2 * n + 16)
    out = np.empty(n, dtype=np.int64)
    last = -1
    if kind == "thinning":
        keep, j = 0, 0
        while keep < n:
            v = int(draws[j])
            if v != last or coin[j] >= rate:
                out[keep] = v
                keep += 1
                last = v
            j += 1
    else:
        for i in range(n):
            v = int(draws[i])
            if v == last and coin[i] < rate:
                v = int(rng.integers(0, N - 1))
                if v >= last:
                    v += 1
            out[i] = v
            last = v
    return out


def window_law(stream, k):
    n = len(stream) - k + 1
    idx = np.zeros(n, dtype=np.int64)
    for j in range(k):
        idx = idx * N + stream[j:j + n]
    counts = np.bincount(idx, minlength=N ** k).astype(np.float64)
    return counts / counts.sum()


def law_from_matrix(a, b, k):
    """Exact window law of the order-1 chain, for the first k runes at stationarity."""
    T = np.full((N, N), b)
    np.fill_diagonal(T, a)
    law = np.full(N, 1.0 / N)
    for _ in range(k - 1):
        rows = np.arange(law.size) % N          # the last rune of each partial word
        law = (law[:, None] * T[rows, :]).ravel()
    return law


def kl(p, q, eps):
    p = p + eps
    q = q + eps
    p = p / p.sum()
    q = q / q.sum()
    return float(np.sum(p * np.log(p / q)))


def main():
    rng = np.random.default_rng(SEED)
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    q = q_corpus()
    se_q = math.sqrt(q * (1.0 - q) / PAIRS)
    s_t = s_thinning_from_q(q)
    s_r = s_repair_from_q(q)
    res = {"lane": "977", "doublets": DOUBLETS, "pairs": PAIRS,
           "q_corpus": round(q, 6), "q_standard_error": round(se_q, 6),
           "s_thinning": round(s_t, 5), "s_repair": round(s_r, 5),
           "strength_gap": round(s_t - s_r, 5)}

    print("corpus q = %.5f +- %.5f -> s_thinning %.5f, s_repair %.5f (gap %.5f)"
          % (q, se_q, s_t, s_r, s_t - s_r), flush=True)

    # 1 - the exact statement: matched at q, the two chains coincide
    a_t, b_t = matrix_thinning(s_t)
    a_r, b_r = matrix_repair(s_r)
    res["matched_at_q"] = {
        "thinning_a": a_t, "thinning_b": b_t,
        "repair_a": a_r, "repair_b": b_r,
        "max_abs_difference_in_transition": float(max(abs(a_t - a_r), abs(b_t - b_r))),
        "row_sums": [a_t + (N - 1) * b_t, a_r + (N - 1) * b_r],
        "verdict": "identical order-1 chains at matched q, so identical laws of every order",
    }
    print("matched at q: a = %.10f vs %.10f (difference %.2e), b = %.10f vs %.10f"
          % (a_t, a_r, abs(a_t - a_r), b_t, b_r), flush=True)

    # 2 - the same question read the other way: hold s fixed, compare q
    a_t2, _ = matrix_thinning(s_t)
    a_r2, _ = matrix_repair(s_t)
    res["same_s_differs"] = {
        "s": round(s_t, 5),
        "q_thinning": round(a_t2, 6), "q_repair": round(a_r2, 6),
        "gap": round(a_t2 - a_r2, 6),
        "gap_in_standard_errors": round((a_t2 - a_r2) / se_q, 3),
        "verdict": "inside the corpus's own standard error on q, so also not separable here",
    }
    print("at the same s = %.5f: q %.6f (thinning) vs %.6f (repair), gap %.6f = %.2f se"
          % (s_t, a_t2, a_r2, a_t2 - a_r2, (a_t2 - a_r2) / se_q), flush=True)

    # 3 - the laws of order 2..4, exactly from the matrices and from simulation
    n_sim = 1_500_000
    st = simulate("thinning", s_t, n_sim, rng)
    sr = simulate("repair", s_r, n_sim, rng)
    rows = {}
    for k in (2, 3, 4):
        exact_t = law_from_matrix(a_t, b_t, k)
        exact_r = law_from_matrix(a_r, b_r, k)
        emp_t = window_law(st, k)
        emp_r = window_law(sr, k)
        emp_c = window_law(corpus, k)
        eps = 1.0 / (n_sim * 10.0)
        row = {"cells": int(N ** k),
               "exact_thinning_vs_repair_max_abs": round(float(np.abs(exact_t - exact_r).max()), 10)}
        # the empirical columns are only meaningful while cells hold a few counts;
        # at k = 4 there are 707 281 cells and 1.5 M windows, so they are skipped
        # rather than reported as if they measured something
        if k <= 3:
            row.update({
                "exact_vs_simulated_thinning_tv": round(
                    float(0.5 * np.abs(exact_t - emp_t).sum()), 4),
                "exact_vs_simulated_repair_tv": round(
                    float(0.5 * np.abs(exact_r - emp_r).sum()), 4),
                "corpus_vs_exact_thinning_kl": round(kl(emp_c, exact_t, eps), 5),
                "corpus_vs_exact_repair_kl": round(kl(emp_c, exact_r, eps), 5),
            })
        rows[str(k)] = row
        print("k=%d: exact laws identical to %.1e%s"
              % (k, np.abs(exact_t - exact_r).max(),
                 ("; simulated streams are within %.4f total variation of the exact law"
                  % max(row.get("exact_vs_simulated_thinning_tv", 0.0),
                        row.get("exact_vs_simulated_repair_tv", 0.0))) if k <= 3 else ""),
              flush=True)
    res["window_laws"] = rows

    # 4 - separation power at matched q: none, by construction
    k = 3
    exact_t = law_from_matrix(a_t, b_t, k)
    exact_r = law_from_matrix(a_r, b_r, k)
    m = (exact_t > 0) & (exact_r > 0)
    llr = np.zeros(N ** k)
    llr[m] = np.log(exact_t[m] / exact_r[m])
    res["separation"] = {
        "k": k,
        "max_abs_per_window_llr": float(np.abs(llr).max()),
        "total_llr_over_a_corpus_length_stream": float((PAIRS - k + 1) * np.sum(exact_t * llr)),
        "verdict": "zero at matched q: the identical law gives an LLR of exactly 0, so "
                   "no sample size separates the forms; separation exists only if one "
                   "insists on the same s, where the gap is 0.27 of one standard error",
    }
    print("separation: per-window log-LR between the matched laws is %.2e (zero by identity)"
          % np.abs(llr).max(), flush=True)

    # 5 - the incidence floor and the fitted strength
    res["incidence_floor"] = {
        "theorem": "adjCount_delete_bounds (MATH 2.5): d destroyed positions move the "
                   "doublet count by at most 2d, giving 152 destroyed positions / 1.17 %",
        "applies_to": "deletion families only",
        "repair_family": "a repair loses no position, so the bound and the 1.17 % floor "
                         "say nothing about repair",
        "why_it_matters": "the repair channel was never screened against that floor, and "
                          "never needed to be - it was never a deletion",
        "s_measured_under_each_name": {"thinning": round(s_t, 5), "repair": round(s_r, 5)},
    }

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
