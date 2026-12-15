"""Lane 828 - does the book's own null rune carry the deficit, or does the mechanism print nothing at all?

The last lane showed the deficit has to come from a mechanism acting on the printed stream, because an additive key
erases the plaintext's own double letters (03.jpg sits exactly at 1/29) and the corpus sits 3.6x below the book's own
substitution pages. There are two ways a mechanism can act on the printed stream, and they are arithmetically
different in one observable:

  insertion   the writer prints a null rune where a repeat would appear, so every suppressed repeat costs one extra
              symbol, and the null rune F must be over-represented by exactly the number of suppressions;
  rejection   the key advances and nothing is printed, so the visible stream is shorter and the marginal stays
              uniform - which is what the fire model says.

The corpus's suppressed repeats are ~359 (445 expected adjacent equal pairs at 1/29, 86 observed, K-STAT-41's fire
rate 0.807). So the two models predict F = 446 + 359 = 805 against F = 446, and the measured count decides between
them without any assumption about the key.

Measured here, on the 12 956-rune corpus and page by page: the count of each rune, the F count against 1/29, the
same for the page-level maximum, and the χ² of the unigram table, so the insertion model's prediction can be seen
to fail or to hold as a number rather than as an argument.

    python3 analysis/lane_828_f_rune_budget.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lane_277_master_gpos as m277   # noqa: E402

READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}
N = 29
F_INDEX = 0          # ᚠ
FIRES = 359          # K-STAT-41: 445 expected equal pairs at 1/29 minus 86 observed


def main():
    pages = []
    for n, txt in enumerate(m277.parse_master(), start=1):
        if n in READABLE:
            continue
        idx = [m277.IDX[c] for c in txt if c in m277.IDX]
        if idx:
            pages.append((n, idx))
    corpus = [x for _, idx in pages for x in idx]
    n = len(corpus)
    counts = np.bincount(np.asarray(corpus), minlength=N)
    f_obs = int(counts[F_INDEX])
    p0 = 1 / N
    exp = n * p0
    sd = (n * p0 * (1 - p0)) ** 0.5
    z = (f_obs - exp) / sd

    # the insertion model's prediction: one extra F for every suppressed repeat
    pred_insert = exp + FIRES
    z_insert = (f_obs - pred_insert) / sd

    chi2 = float(((counts - exp) ** 2 / exp).sum())
    # per-page F count, and the page-level spread that insertion would also have to respect
    per_page = []
    for nbr, idx in pages:
        c = np.bincount(np.asarray(idx), minlength=N)
        m = len(idx)
        e = m * p0
        s = (m * p0 * (1 - p0)) ** 0.5
        per_page.append({"page": nbr, "runes": m, "F": int(c[F_INDEX]), "expected": round(e, 1),
                         "z": round(float((c[F_INDEX] - e) / s), 2)})
    fz = sorted(r["z"] for r in per_page)
    print(f"corpus {n} runes, {len(pages)} pages")
    print(f"expected per rune {exp:.1f} +- {sd:.1f}")
    print(f"F (rune 0) measured {f_obs}: z {z:+.2f} against uniform")
    print(f"  insertion model would need {pred_insert:.0f} F: our count is z {z_insert:+.2f} against that")
    print(f"unigram chi-square {chi2:.2f} on {N-1} df")
    print(f"per-page F z: min {fz[0]:+.2f}, median {fz[len(fz)//2]:+.2f}, max {fz[-1]:+.2f}")
    print(f"pages with F above expectation by more than 2 sigma: {sum(1 for r in per_page if r['z'] > 2)} of {len(per_page)}")
    print()
    print("top of the unigram table:")
    order = np.argsort(-counts)
    for i in order[:5]:
        print(f"  index {int(i):2d}: {int(counts[i]):5d}  ({100*counts[i]/n:.3f} per cent, z "
              f"{(counts[i]-exp)/sd:+.2f})")

    out = {"corpus_runes": n, "pages": len(pages), "expected_per_rune": round(exp, 2), "sd": round(sd, 3),
           "F_observed": f_obs, "z_vs_uniform": round(float(z), 2),
           "insertion_prediction": round(pred_insert, 1), "z_vs_insertion": round(float(z_insert), 2),
           "chi2_unigram": round(chi2, 2), "df": N - 1, "fires_assumed": FIRES,
           "counts": [int(c) for c in counts], "per_page": per_page}
    p = os.path.join(HERE, "lane_828_f_rune_budget.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print("\nwrote", p)


if __name__ == "__main__":
    main()
