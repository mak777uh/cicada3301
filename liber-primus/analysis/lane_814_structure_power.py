"""What excludes a transposition? Not the lag profile - the doublet rate, because the suppression is an adjacency property.

The community's negative list mixes two families and reads the same evidence against both:

  * repeat-creating structure - a fold pairs ct[i] with ct[2L-i], a periodic key aligns phases every p. Flatness has power against these, and for periodic
    structure the reach is about 57 symbols (K-STAT-41).
  * position-selecting structure - a 3-of-5 dot mask, a columnar read, a stride walk. These are permutations, and a permutation of an iid-uniform stream is
    iid-uniform, so no lag-based statistic can see them. This lane first tried to show that and found the lag profile as blind as expected
    (columnar width 5: max |z| 2.32; stride 3: 2.17).

The reason those are not therefore uncovered is that LP2 is *not* iid-uniform: its doublet rate is 0.667 per cent against 3.45 per cent for an iid stream,
because adjacent equalities were suppressed. Suppression is a property of adjacency, so any operation that breaks adjacency destroys the signature and the
doublet rate rises back towards 3.45 per cent. That makes the doublet rate the statistic with power over the whole selection-and-permutation family, and the
power is a dose-response: permute the order in blocks of size k and the fraction of original adjacencies that survive is (k-1)/k.

    python3 analysis/lane_814_structure_power.py
"""
import json
import os
import random

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
LEN = 12956
LAGS = (1, 2, 3, 4, 5, 8, 12, 20, 40)
CORPUS_RATE = 0.00667         # 86 doublets over 12 955 adjacent pairs
CORPUS_PAIRS = 12955


def iid(n, seed=1234):
    rng = random.Random(seed)
    return [rng.randrange(N) for _ in range(n)]


def suppressed(seq, supp=0.807, seed=7):
    """The corpus's own effect: a repeat of the previous symbol is redrawn with probability supp."""
    rng = random.Random(seed)
    out = []
    for p in seq:
        c = p
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            c = rng.randrange(N)
            tries += 1
        out.append(c)
    return out


def doublet_rate(seq):
    return sum(1 for a, b in zip(seq, seq[1:]) if a == b) / (len(seq) - 1)


def lag_z(seq, lag):
    pairs = list(zip(seq, seq[lag:]))
    n = len(pairs)
    same = sum(1 for a, b in pairs if a == b)
    q = same / n
    sd = (q * (1 - q) / n) ** 0.5
    return (q - 1 / N) / sd if sd else 0.0


def columnar(seq, width=5):
    """Read down the columns of a width-5 grid: a pure permutation of the positions, which is the point."""
    return [c for i in range(width) for c in seq[i::width]]


def stride(seq, step=3):
    return [c for i, c in enumerate(seq) if i % step == 0]


def block_permute(seq, k, seed=3):
    """Permute the order of blocks of size k: inside a block the adjacencies survive, the joins do not."""
    rng = random.Random(seed)
    blocks = [seq[i:i + k] for i in range(0, len(seq), k)]
    rng.shuffle(blocks)
    return [c for b in blocks for c in b]


def main():
    base = suppressed(iid(LEN))
    base_rate = doublet_rate(base)
    se = (CORPUS_RATE * (1 - CORPUS_RATE) / CORPUS_PAIRS) ** 0.5
    upper = CORPUS_RATE + 3 * se                       # what the corpus would allow at 3 sigma

    arms = {}
    for k in (LEN, 4000, 1000, 400, 100, 50, 20, 10, 4, 2, 1):
        seq = block_permute(base, k)
        rate = doublet_rate(seq)
        keep = (k - 1) / k
        arms[str(k)] = {"block": k, "adjacency_kept": round(keep, 4), "doublet_rate": round(rate, 5),
                        "excess_over_corpus_sigma": round((rate - CORPUS_RATE) / se, 1),
                        "visible": rate > upper}

    # What the corpus allows: the largest adjacency loss that keeps the doublet rate inside 3 sigma.
    # The largest adjacency loss the corpus tolerates at 3 sigma: walk down from the identity arm until the rate crosses.
    xs = sorted(((a["adjacency_kept"], a["doublet_rate"]) for a in arms.values()), reverse=True)
    allowed = xs[0][0]
    for (a0, r0), (a1, r1) in zip(xs, xs[1:]):
        if r0 <= upper <= r1:
            allowed = a0 + (a1 - a0) * (upper - r0) / (r1 - r0)
            break
        if r1 <= upper:
            allowed = a1

    named = {}
    for name, seq in (("columnar_width5", columnar(base, 5)), ("stride_3", stride(base, 3))):
        named[name] = {"runes": len(seq), "doublet_rate": round(doublet_rate(seq), 5),
                       "excess_over_corpus_sigma": round((doublet_rate(seq) - CORPUS_RATE) / se, 1),
                       "max_abs_lag_z": round(max(abs(lag_z(seq, lag)) for lag in LAGS), 2),
                       "at_lag": max(LAGS, key=lambda lag: abs(lag_z(seq, lag)))}

    out = {"generator": {"runes": LEN, "supp": 0.807, "baseline_doublet_rate": round(base_rate, 5)},
           "corpus": {"doublet_rate": CORPUS_RATE, "pairs": CORPUS_PAIRS, "sigma": round(se, 6), "three_sigma_upper": round(upper, 5)},
           "named_transforms": named,
           "dose_response": arms,
           "verdict": {}}
    out["verdict"] = {
        "statement": (
            "The lag profile is blind to the selection-and-permutation family, as arithmetic says it must be: a width-5 columnar read leaves max |z| over "
            "lags %s at %.2f and a stride-3 walk at %.2f, both inside noise. What excludes that family is the doublet rate, and the power comes from the "
            "suppression being an adjacency property: a full shuffle puts the rate at %.4f against the corpus's %.5f, which is %.0f sigma, and the dose "
            "response says the corpus tolerates a rate no higher than %.5f, so at most %.0f per cent of the original adjacencies may be destroyed. A "
            "fixed-phase dot mask, a columnar read and a stride walk all destroy essentially every one of them: the two named transforms sit at %.4f and "
            "%.4f, i.e. %.0f and %.0f sigma."
            % (list(LAGS), named["columnar_width5"]["max_abs_lag_z"], named["stride_3"]["max_abs_lag_z"],
               arms["1"]["doublet_rate"], CORPUS_RATE, arms["1"]["excess_over_corpus_sigma"], upper, 100 * (1 - allowed),
               named["columnar_width5"]["doublet_rate"], named["stride_3"]["doublet_rate"],
               named["columnar_width5"]["excess_over_corpus_sigma"], named["stride_3"]["excess_over_corpus_sigma"])),
        "what_it_settles": ("Which evidence excludes which family: flatness excludes repeat-creating structure out to about 57 symbols, and the doublet rate "
                            "excludes position-selecting structure because it destroys the adjacency that produced the deficit. It also gives the tolerable "
                            "amount of disorder, which is the number a structural hypothesis has to fit."),
        "caveat": ("The dose-response is measured on one generator with the corpus's suppression; the corpus bound uses 3 sigma on 12 955 pairs and treats "
                   "the 86 doublets as the only constraint, which is exactly the assumption the deficit-honesty work already rests on. Block permutation is "
                   "one way to lose adjacency, not the only one: a mask that keeps a fixed phase destroys all of it, so the bound is conservative for masks "
                   "and tight for a mildly disordered read."),
    }
    with open(os.path.join(HERE, "lane_814_structure_power.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
