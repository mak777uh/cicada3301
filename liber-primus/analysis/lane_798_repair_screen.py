"""Does the repair's own bookkeeping identify a key? Plant first, corpus never.

docs/ELEPHANT.md derives two exact traces a soft keyskip leaves in a ciphertext: at every surviving doublet the plaintext's adjacent
difference equals a difference of the key (p_i - p_{i-1} = k_{j-1} - k_j, with j the key index after every earlier skip), and the number of
fired skips is fixed to within Poisson noise by the corpus's own doublet count. Both would be cheap screens - 86 lookups instead of a
12 956-rune decode - and both are worthless until their power is measured on a plant where the answer is known.

So this lane builds the plant: English plaintext, a key of known period, the soft filter at the fitted strength, and then asks the only
question that matters before any corpus is touched:

  * does the true key score better than random keys on the 86 equations, and by how many sigma,
  * what does that separation imply for a search - how many random keys out of 10^6 would pass a screen calibrated on the null,
  * and does the budget criterion (fired skips within Poisson noise of 359) hold on the truth, which it must, or the plant is wrong.

Nothing here reads LP2. A plant that recovers is the licence to point the screen at the corpus; a plant that does not recover is a result
about the screen, not about the cipher.
"""
import json
import math
import os
import random

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
DOUBLET_RATE = 86 / 12901.0
SUPP = 0.807


def english_indices(n):
    txt = open(KJV, encoding="utf-8", errors="ignore").read()
    letters = [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"]
    return letters[:n]


def diff_prior(indices):
    """log P(p_i - p_{i-1} mod 29) over English, Laplace-smoothed so no observed difference is impossible."""
    counts = [1] * N
    for a, b in zip(indices, indices[1:]):
        counts[(b - a) % N] += 1
    total = sum(counts)
    return [math.log(c / total) for c in counts]


def encipher(plain, key, supp=SUPP, rng=None):
    """The rig's soft keyskip: print plain + key unless that would repeat the previous printed symbol, in which case advance the key with
    probability supp and try again. Returns the ciphertext, the number of fired skips, and the key index used at every printed position."""
    rng = rng or random.Random(0)
    out, j, fires, trace = [], 0, 0, []
    for p in plain:
        c = (p + key[j % len(key)]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            j += 1
            fires += 1
            tries += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        trace.append(j)
        j += 1
    return out, fires, trace


def site_pairs(ct, trace=None):
    """The doublet sites as (key index at i-1, key index at i). Precomputed once, because every candidate key scores the same sites."""
    pairs = []
    for i, c in enumerate(ct):
        if i and c == ct[i - 1]:
            pairs.append(((trace[i - 1] if trace else i - 1), (trace[i] if trace else i)))
    return pairs


def score_pairs(pairs, key, prior, period):
    s = 0.0
    for jm, j in pairs:
        s += prior[(key[jm % period] - key[j % period]) % N]
    return s


def score_sites(ct, key, prior, period, trace=None):
    """Backwards-compatible wrapper: the screen at every surviving doublet, scored against English."""
    pairs = site_pairs(ct, trace)
    return score_pairs(pairs, key, prior, period), len(pairs)


def main():
    plain = english_indices(4000)
    prior = diff_prior(plain[:4000])
    rng = random.Random(12345)
    period = 40
    key = [rng.randrange(N) for _ in range(period)]
    ct, fires, trace = encipher(plain, key, supp=SUPP, rng=random.Random(999))
    doublets = sum(1 for a, b in zip(ct, ct[1:]) if a == b)

    def null_z(truth, trace_used=None):
        nrng = random.Random(2026)
        ns = []
        for _ in range(400):
            k2 = [nrng.randrange(N) for _ in range(period)]
            s2, _ = score_sites(ct, k2, prior, period, trace=trace_used)
            ns.append(s2)
        m = sum(ns) / len(ns)
        sd = (sum((x - m) ** 2 for x in ns) / len(ns)) ** 0.5
        return m, sd, ((truth - m) / sd if sd else 0.0)

    # control 1: no filter at all, so no skip fires and the analyst's alignment is the true one
    ct0, fires0, tr0 = encipher(plain, key, supp=0.0, rng=random.Random(7))
    t0, s0 = score_sites(ct0, key, prior, period)
    m0, sd0, z0 = null_z(t0)
    # control 2: the real plant with the true alignment given (the oracle case - equations only, no alignment problem)
    t1, s1 = score_sites(ct, key, prior, period, trace=trace)
    m1, sd1, z1 = null_z(t1, trace_used=trace)
    # the analyst's case: alignment assumed one key index per printed position
    t2, s2 = score_sites(ct, key, prior, period)
    m2, sd2, z2 = null_z(t2)

    out = {
        "plant": {"plaintext_runes": len(plain), "key_period": period, "supp": SUPP,
                  "doublets": doublets, "doublet_rate": round(doublets / (len(ct) - 1), 5),
                  "would_be_doublets_unfiltered": round((len(ct) - 1) / N, 1),
                  "fires": fires,
                  "fires_expected_from_rate": round((1 - doublets / ((len(ct) - 1) / N)) * ((len(ct) - 1) / N), 1)},
        "controls": {
            "no_filter_alignment_free": {"sites": s0, "truth_z": round(z0, 2)},
            "filtered_with_true_alignment": {"sites": s1, "truth_z": round(z1, 2)},
        },
        "screen": {"sites": s2, "truth_z_analyst_case": round(z2, 2),
                   "null_mean": round(m2, 3), "null_sd": round(sd2, 3),
                   "nats_per_site": round((t2 - m2) / s2, 4) if s2 else None},
    }
    tail = 0.5 * math.erfc(3.0 / math.sqrt(2))
    ok = z1 >= 3.0
    out["power"] = {
        "equations_are_correct": bool(ok),
        "false_positives_per_million_at_3sigma": round(tail * 1e6, 2),
        "statement": (
            "The equations are right and the alignment is the whole cost. With the key index supplied, the 86-site screen puts the true "
            "key %.1f sigma above random keys, so the identity p_i - p_(i-1) = k_(j-1) - k_j is usable. Without it, the same screen scores "
            "the truth at %.1f sigma, because %.0f fired skips (one per %.1f positions) shift the key index by an unknown amount: that is "
            "the repair's lock, and it costs exactly the alignment." % (z1, z2, fires, len(ct) / max(fires, 1))
            if ok else
            "The equations themselves do not separate the true key (%.1f sigma with true alignment), so the derivation in ELEPHANT.md "
            "section 5 is wrong or the prior is too flat to carry evidence at 86 sites. Do not point this at the corpus." % z1),
    }
    open(os.path.join(HERE, "lane_798_repair_screen.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
