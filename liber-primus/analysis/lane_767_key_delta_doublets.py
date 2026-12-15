"""Can a key's own difference pattern produce the corpus's doublet deficit, with no filter anywhere?

C20 tier 1 gave this project a fact it did not have before: the maker's tier-1 construction carries **no** doublet filter in either
direction - of its 51 double advances, none satisfies the strict condition, and at the 16 positions where a single step would have printed
a doublet, all 16 printed it. So on that tier, keys move and doublets are simply whatever comes out. If LP2 is the same maker with the same
convention, then LP2's 86 doublets in 12 955 adjacencies (0.664 %, against 3.45 % for a flat stream) may not need a filter either.

The arithmetic of that possibility is one line. With a periodic key of length L and c_i = (p_i + k_{i mod L}) mod 29, two neighbours are
equal exactly when

    p_i - p_{i+1}  ≡  k_{i+1} - k_i   (mod 29),

so the doublet rate is the average, over the L key differences, of how often the plaintext produces that same difference:

    rate(k) = (1/L) * sum_r  Pr[ delta_p = (k_{r+1} - k_r) mod 29 ]

A random key puts its differences wherever, so its expected rate is the plaintext's own average: 1/29 = 3.45 %. A *structured* key - a word
written in runes, repeated - puts every one of its L differences at a specific place, and if those places are differences the language rarely
produces, the ciphertext's doublet rate falls below 3.45 % with no suppression rule firing at all. The deficit would then be a fingerprint of
the key rather than of a filter.

What the lane therefore answers, in the order that keeps it honest:

  1. does the formula match simulation, on plaintext proxies large enough that bin noise cannot carry the conclusion;
  2. what is the **floor**: the lowest doublet rate any key of a given period can produce on that plaintext, which is the smallest average
     the key's differences can reach;
  3. is the corpus's 0.664 % above or below that floor - because a floor above the observation excludes key structure as the sole cause, and
     a floor below it hands back a screen: a candidate key whose differences predict far above 0.664 % is inconsistent with the corpus's
     only measured anomaly, at a cost of O(L) with no decryption.

Two proxies, because one is a small file and the other is not: the tier-1 reading (1 881 runes, the maker's own English, but strict-filtered,
so its zero-difference mass is empty) and a KJV transliteration (20 000 runes, ordinary prose, repeats included). The conclusion has to hold
on both, or it is a property of the proxy.
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "lib_numchannel"))
import lp.gematria as gp  # noqa: E402

N = gp.N
CORPUS_DOUBLETS = 86
CORPUS_ADJACENCIES = 12955
CORPUS_RATE = CORPUS_DOUBLETS / CORPUS_ADJACENCIES
TIER1 = os.path.join(HERE, "c20", "tier1_read_full.txt")
KJV = os.path.join(ROOT, "data", "kjv.txt")
PERIODS = (6, 8, 11, 13)


def tier1_proxy():
    return gp.runes_to_indices(open(TIER1, encoding="utf-8").read().strip())


def kjv_proxy(target=20000):
    out = []
    with open(KJV, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            for word in line.upper().split():
                word = "".join(ch for ch in word if "A" <= ch <= "Z")
                if word:
                    out.extend(gp.keyword_to_indices(word))
                if len(out) >= target:
                    return out[:target]
    return out


def delta_hist(seq):
    h = [0] * N
    for i in range(len(seq) - 1):
        h[(seq[i] - seq[i + 1]) % N] += 1
    return h, len(seq) - 1


def predicted_rate(key, hist, total):
    L = len(key)
    # c_i = c_{i+1}  iff  p_i - p_{i+1} == k_{i+1} - k_i, and the histogram is of (p_i - p_{i+1}),
    # so the key difference must be taken in the same direction. Getting this backwards is a
    # systematic error of order the asymmetry of the delta distribution, and it showed up as a 13 % bias.
    return sum(hist[(key[(r + 1) % L] - key[r]) % N] for r in range(L)) / (L * total)


def measure(plain, key):
    L = len(key)
    cipher = [(p + key[i % L]) % N for i, p in enumerate(plain)]
    d = sum(1 for i in range(len(cipher) - 1) if cipher[i] == cipher[i + 1])
    return d / max(1, len(cipher) - 1)


def analyse(name, plain, out):
    hist, total = delta_hist(plain)
    share = [h / total for h in hist]
    row = {"proxy": name, "runes": len(plain), "adjacencies": total,
           "max_delta_mass": max(share), "min_delta_mass": min(share),
           "rarest": sorted(range(N), key=lambda d: hist[d])[:5],
           "commonest": sorted(range(N), key=lambda d: -hist[d])[:5],
           "floors": {}, "validation": []}
    rng = random.Random(3301)
    for _ in range(8):
        key = [rng.randrange(N) for _ in range(8)]
        pred, meas = predicted_rate(key, hist, total), measure(plain, key)
        row["validation"].append({"predicted": pred, "measured": meas})
    errs = [abs(v["predicted"] - v["measured"]) / max(1e-12, v["measured"]) for v in row["validation"]]
    row["validation_max_rel_error"] = max(errs)
    row["validation_mean_rel_error"] = sum(errs) / len(errs)
    for L in PERIODS:
        row["floors"][L] = sum(sorted(hist)[:L]) / (L * total)   # the best any L-difference key can do
    row["floor_unbounded_period"] = min(share)                    # a long key can repeat one difference
    out["proxies"].append(row)
    print("%-10s runes %6d  delta mass %.4f..%.4f  formula err mean %.2f max %.2f"
          % (name, len(plain), min(share), max(share), row["validation_mean_rel_error"], row["validation_max_rel_error"]))
    print("           floors: " + ", ".join("L=%d %.4f" % (L, row["floors"][L]) for L in PERIODS)
          + "  |  long key %.4f" % row["floor_unbounded_period"])
    return row


def main():
    out = {"corpus_rate": CORPUS_RATE, "uniform_rate": 1.0 / N, "periods": list(PERIODS), "proxies": [], "verdict": ""}
    print("corpus: %d doublets in %d adjacencies = %.5f (uniform %.5f)\n"
          % (CORPUS_DOUBLETS, CORPUS_ADJACENCIES, CORPUS_RATE, 1.0 / N))
    t1 = analyse("tier-1", tier1_proxy(), out)
    k = analyse("kjv", kjv_proxy(), out)

    best_floor = min(min(r["floors"].values()) for r in out["proxies"])
    long_floor = min(r["floor_unbounded_period"] for r in out["proxies"])
    out["best_periodic_floor"] = best_floor
    out["best_long_key_floor"] = long_floor
    out["ratio_floor_to_corpus"] = best_floor / CORPUS_RATE
    validated = all(r["validation_mean_rel_error"] < 0.10 and r["validation_max_rel_error"] < 0.30 for r in out["proxies"])

    print("\nbest periodic floor %.5f, best long-key floor %.5f, corpus %.5f (floor is %.1fx the corpus)"
          % (best_floor, long_floor, CORPUS_RATE, best_floor / CORPUS_RATE))
    if best_floor > CORPUS_RATE:
        out["verdict"] = (
            "key structure alone cannot produce the corpus's deficit. The doublet rate of a periodic key is the average plaintext mass of "
            "its own adjacent differences, and no choice of differences reaches below %.5f on either proxy (%.1fx the corpus's %.5f, and a "
            "long key can do no better than %.5f). So the C20 tier-1 reading - no filter, doublets as they come - does not transfer to LP2 "
            "as a whole: whatever produces 86 doublets in 12 955 adjacencies must be a suppression rule, a plaintext with a flatter "
            "difference spectrum than any of these proxies, or a construction that is not a periodic additive cipher over 29 runes."
            % (best_floor, best_floor / CORPUS_RATE, CORPUS_RATE, long_floor))
        out["screen"] = (
            "what survives of the idea is a screen rather than an explanation: a candidate periodic key whose difference pattern predicts "
            "far above 0.664 %% is inconsistent with the corpus's only measured anomaly, at a cost of O(L) and no decryption")
    else:
        out["verdict"] = ("the floor is at or below the corpus rate (%.5f against %.5f) with the formula erring by %.2f on average, so "
                          "key structure stays a candidate - reported as unresolved rather than as an exclusion"
                          % (best_floor, CORPUS_RATE, sum(r["validation_mean_rel_error"] for r in out["proxies"]) / len(out["proxies"])))

    json.dump(out, open(os.path.join(HERE, "lane_767_key_delta_doublets.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_767_key_delta_doublets.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
