"""The control that was already in the data: solved pages are the author's own habit, measured.

The LP2 verdict rests on one number - 86 adjacent repeats in 12 956 unsolved runes (0.67 %) where a memoryless rune stream would
carry about 3.45 %. The repository explains that as an output-side anti-doublet filter applied to the ciphertext of pages 0-54.

There is an alternative that would void the verdict if it were true: the deficit might be a property of the *book* rather than of
the cipher - the author's hand, the font, or the transcription - and all three are shared by every page. The 2026-12 impact note
points out that this is testable inside the data, because some pages are solved by a pure shift (ciphertext = plaintext + const),
where the ciphertext's adjacent repeats ARE the plaintext's. Those pages therefore measure the author's own habit, same hand, same
font, same transcription pipeline.

This lane recomputes it here: per-page doublet counts and rates with Wilson intervals, the shift pool against the unsolved stream
with exact binomial tails, and two calibrations the note derives from it - the repeat-preserving floor and how far the data can
actually identify a suppression factor. Nothing is copied from the note; every number is recomputed from the corpus in this tree.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
from lp import corpus  # noqa: E402
from lp import gematria as gp  # noqa: E402


def gp_runes_to_indices(text):
    return gp.runes_to_indices(text)
import lib_numchannel as nc  # noqa: E402

Z = 1.959963984540054


def doublets(page):
    return sum(1 for a, b in zip(page, page[1:]) if a == b), max(0, len(page) - 1)


def wilson(k, n, z=Z):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def binom_tail_ge(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p), summed in log space so large n cannot overflow"""
    if k <= 0:
        return 1.0
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log1p(-p)
            for i in range(k, n + 1)]
    m = max(logs)
    return min(1.0, math.exp(m) * sum(math.exp(x - m) for x in logs))


def binom_tail_le(k, n, p):
    if k >= n:
        return 1.0
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log1p(-p)
            for i in range(0, k + 1)]
    m = max(logs)
    return min(1.0, math.exp(m) * sum(math.exp(x - m) for x in logs))


def main():
    solved = json.load(open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))["pages"]
    rows = []
    shift_pool = [0, 0]
    all_pool = [0, 0]
    for page in solved:
        label = page["page_label"]
        rec = corpus.page_by_label(label)
        if rec is None:
            print("  page not found in corpus: %s" % label)
            continue
        idx = gp_runes_to_indices(rec["runes"])
        k, n = doublets(idx)
        lo, hi = wilson(k, n)
        rows.append({"page": label, "method": page["method"], "runes": len(idx), "pairs": n, "doublets": k,
                     "rate_pct": 100.0 * k / n if n else 0.0, "ci95_pct": [100 * lo, 100 * hi]})
        all_pool[0] += k
        all_pool[1] += n
        if "shift" in (page["method"] or "").lower():
            shift_pool[0] += k
            shift_pool[1] += n
        print("%-18s %-22s pairs %4d  doublets %2d  %5.2f %%  CI95 [%.2f, %.2f]"
              % (label, page["method"], n, k, 100.0 * k / n, 100 * lo, 100 * hi))

    unsolved = nc.unsolved()
    ku, nu = doublets(unsolved)
    print("\nunsolved 0-54: %d runes, %d pairs, %d doublets, %.3f %% (CI95 %.3f-%.3f)"
          % (len(unsolved), nu, ku, 100.0 * ku / nu, *[100 * x for x in wilson(ku, nu)]))
    p_unsolved = ku / nu

    out = {"pages": rows, "unsolved": {"pairs": nu, "doublets": ku, "rate_pct": 100.0 * ku / nu,
                                       "ci95_pct": [100 * x for x in wilson(ku, nu)]}}

    # ALT: the solved pages carry the same suppression, so their repeat rate should equal the unsolved rate
    for name, (k, n) in (("shift_pool", shift_pool), ("all_solved", all_pool)):
        expected = p_unsolved * n
        p_alt = binom_tail_ge(k, n, p_unsolved)
        lo, hi = wilson(k, n)
        out[name] = {"pairs": n, "doublets": k, "rate_pct": 100.0 * k / n, "ci95_pct": [100 * lo, 100 * hi],
                     "expected_under_alt": expected, "p_value_alt": p_alt}
        print("%s: %d/%d = %.2f %% [%.2f, %.2f]; ALT predicts %.1f doubles -> P(X>=%d) = %.2e"
              % (name, k, n, 100.0 * k / n, 100 * lo, 100 * hi, expected, k, p_alt))

    # the author-calibrated floor for any repeat-preserving construction
    author = shift_pool[0] / shift_pool[1]
    expected_floor = author * nu
    p_floor = binom_tail_le(ku, nu, author)
    out["repeat_preserving_floor"] = {"author_rate_pct": 100 * author, "expected_doublets_in_12956": expected_floor,
                                      "observed": ku, "p_value": p_floor}
    print("\nrepeat-preserving floor: author rate %.2f %% -> %.0f expected doubles in the unsolved stream; observed %d, "
          "P(X<=%d) = %.2e" % (100 * author, expected_floor, ku, ku, p_floor))

    # identifiability of a suppression factor k relative to the author's own rate
    table = []
    for kf in (1.0, 1.5, 2.0, 2.5, 3.0, 3.6, 4.0, 5.0):
        p = author / kf
        prob = binom_tail_le(ku, nu, p)
        table.append({"factor": kf, "implied_rate_pct": 100 * p, "p_observe_86_or_fewer": prob})
        print("  suppression x%.1f -> %.3f %%  P(X<=86) = %.3g" % (kf, 100 * p, prob))
    out["suppression_identifiability"] = table
    json.dump(out, open(os.path.join(HERE, "lane_748_solved_control.json"), "w"), indent=1)
    print("\nwrote lane_748_solved_control.json")


if __name__ == "__main__":
    main()
