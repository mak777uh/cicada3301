"""Does the deletion mechanism produce the corpus's doublet deficit - or does it work against it?

The corpus has 86 doublets in 12 955 adjacencies (0.664 %) where a language with 29 equally likely runes would carry 1/29 = 3.45 %, and that
-17 sigma deficit is the only broken symmetry anyone has measured here. It is also the reason the deletion constructions are still standing:
V-DELETE and V-SILENT hide what they do not print, so a plaintext longer than the ciphertext is one way to explain a ciphertext that looks
flatter than language.

This lane asks the question in the one direction that costs nothing to answer. Whatever the filter does, deletion has a mechanical side
effect that can be counted without any key, any decode, or any statistics beyond an adjacency: if rune i is deleted, then i-1 and i+1 become
neighbours in the output, so a deletion between two equal runes prints a doublet that the filter had removed. Deletion therefore manufactures
doublets. The question is how many, and whether the number is compatible with 0.664 %.

The answer is a constraint on the mechanism rather than on the decoder, and it is measured rather than argued:

  * a strict-filtered plaintext (no adjacent repeats) with no deletion prints no doublets, by construction - the control
  * the same plaintext with deletion at the fitted 0.187 prints doublets at a rate the lane measures
  * the rate is compared with the corpus's 0.664 %, and the corpus rate is inverted to the deletion rate that would explain it

If deletion at any plausible rate prints fewer doublets than 0.664 %, deletion is compatible with the deficit and stays a candidate mechanism.
If it prints more - which the mechanics suggest it will - then deletion is not the cause of the corpus's only anomaly, and the constructions
that survive do so despite the deficit rather than because of it. Either way the conclusion is about the mechanism, which is what the plan's
top item presumes.

The fixture discipline is the one lane 759 learned the hard way: the plant is reconstructed and checked before anything is measured, and the
check is reported even when it passes.
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis", "campaign18_skip"))
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
PLANTS = 200
LENGTH = 12000                       # the unsolved corpus is 12 956 runes
RATES = (0.0, 0.05, 0.10, 0.187, 0.30, 0.50)
HIDE_MAX = 2
CORPUS_DOUBLETS = 86
CORPUS_ADJACENCIES = 12955
PLAIN = ("WELCOMEPILGRIMTOTHEGREATJOURNEYTOWARDTHEENDOFALLTHINGSITISNOTANEASYTRIPBUT"
         "FORTHOSEWHOFINDTHEIRWAYHEREITISANECESSARYONEALONGTHEWAYYOUWILLFINDANENDTOYOURSEARCH"
         "ANDTHENYOUWILLFINDTHEBEGINNINGOFANOTHERJOURNEYWHICHYOUMAYNOTEXPECTBUTMUSTTAKE")


def plaintext(length, seed):
    """a long strict-filtered plaintext: no adjacent repeats, which is what the filter guarantees before encryption"""
    r = random.Random(seed)
    base = gp.keyword_to_indices(PLAIN)
    out = []
    while len(out) < length:
        p = base[len(out) % len(base)] if out else r.randrange(N)
        if out and p == out[-1]:
            p = (p + 1 + r.randrange(N - 1)) % N      # a resample that cannot repeat, so the walk stays strict
        out.append(p)
    return out


def printed_with_deletion(P, rate, seed):
    """V-DELETE: each rune may be suppressed up to HIDE_MAX times in a row; the survivors are what reaches the reader"""
    r = random.Random(seed)
    out, hidden = [], 0
    for p in P:
        if hidden < HIDE_MAX and r.random() < rate:
            hidden += 1
            continue
        out.append(p)
        hidden = 0
    return out


def doublets(seq):
    return sum(1 for i in range(1, len(seq)) if seq[i] == seq[i - 1])


def main():
    out = {"plants": PLANTS, "length": LENGTH, "rates": list(RATES), "hide_max": HIDE_MAX,
           "corpus_doublet_rate": CORPUS_DOUBLETS / CORPUS_ADJACENCIES, "rows": [], "fixture": {}}

    # fixture: the control must be exactly zero, and the plant's own plaintext must be strict
    P0 = plaintext(LENGTH, 1)
    strict_ok = all(P0[i] != P0[i - 1] for i in range(1, len(P0)))
    ctrl = printed_with_deletion(P0, 0.0, 1)
    out["fixture"] = {"plaintext_is_strict": strict_ok, "control_doublets": doublets(ctrl),
                      "control_matches_plaintext": ctrl == P0}
    print("fixture: plaintext strict %s, control doublets %d, control equals plaintext %s"
          % (strict_ok, doublets(ctrl), ctrl == P0))
    if not strict_ok or doublets(ctrl) != 0 or ctrl != P0:
        print("RED: the control does not hold; nothing below would be about deletion")
        return 1

    print("\n%-6s %12s %12s %12s %10s" % ("rate", "printed", "doublets", "rate %", "per 12955"))
    for rate in RATES:
        rates_, lens, counts = [], [], []
        for s in range(PLANTS if rate else 1):
            P = plaintext(LENGTH, 100 + s)
            C = printed_with_deletion(P, rate, 5000 + s)
            d = doublets(C)
            counts.append(d)
            lens.append(len(C))
            rates_.append(d / max(1, len(C) - 1))
        row = {"delete_rate": rate, "printed_mean": statistics.mean(lens),
               "doublet_rate": statistics.mean(rates_), "doublet_rate_sd": statistics.pstdev(rates_) if len(rates_) > 1 else 0.0,
               "doublets_per_12955": statistics.mean(rates_) * CORPUS_ADJACENCIES}
        out["rows"].append(row)
        print("%-6.3f %12.1f %12.2f %11.3f%% %10.1f"
              % (rate, row["printed_mean"], statistics.mean(counts), 100 * row["doublet_rate"], row["doublets_per_12955"]))

    fitted = next(r for r in out["rows"] if abs(r["delete_rate"] - 0.187) < 1e-9)
    observed = CORPUS_DOUBLETS / CORPUS_ADJACENCIES
    out["fitted_187"] = fitted
    out["ratio_to_observed"] = fitted["doublet_rate"] / observed

    # the inversion: what deletion rate would print 0.664 % doublets from a strict plaintext?
    grid = [(r["delete_rate"], r["doublet_rate"]) for r in out["rows"] if r["delete_rate"] > 0]
    below = [g for g in grid if g[1] <= observed]
    out["rate_that_would_match_corpus"] = below[-1][0] if below else None
    out["monotone"] = all(grid[i][1] <= grid[i + 1][1] for i in range(len(grid) - 1))

    if fitted["doublet_rate"] > observed:
        out["verdict"] = (
            "deletion works against the deficit: a strict-filtered plaintext with deletion at the fitted 0.187 prints %.3f %% doublets, "
            "%.1f times the corpus's %.3f %%, so the constructions that survive do so despite the corpus's only anomaly and cannot be its "
            "explanation. The deficit must come from the filter or from the ciphertext's own numbers, and a deletion decoder inherits the "
            "excess rather than being validated by the deficit." % (100 * fitted["doublet_rate"],
                                                                     fitted["doublet_rate"] / observed, 100 * observed))
    else:
        out["verdict"] = (
            "deletion is compatible with the deficit: at the fitted 0.187 it prints %.3f %% doublets against the corpus's %.3f %%, so a "
            "deletion mechanism does not have to be excluded by the count and the decoder lane is not contradicted by the anomaly"
            % (100 * fitted["doublet_rate"], 100 * observed))

    json.dump(out, open(os.path.join(HERE, "lane_760_deletion_doublets.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_760_deletion_doublets.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
