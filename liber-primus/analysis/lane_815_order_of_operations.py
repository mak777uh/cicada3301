"""Is the order of operations identifiable? If not, my 41-sigma claim on #33 excluded the structural family only as a *last* step.

The claim I posted: the doublet deficit excludes masks, columnar reads and strides at 35 to 41 sigma, while the lag profile cannot see them at all. That is
true of a stream that is permuted *after* it was suppressed. It is not obviously true of a stream that is permuted *before* the suppression, which is what a
puzzle would do - build the cipher, rearrange it, and let the printed order be whatever the arrangement produced, with the adjacent-equal suppression sitting
on the printed runes either way.

The four arms below answer it with the same generator and one variable, the order:

    suppress only                 the corpus-like reference
    suppress then permute         the case my claim covers, and the one that shows the 41 sigma
    permute then suppress         the case it may not cover: if this matches the reference, the evidence cannot see pre-suppression disorder
    mask then suppress            the dot-flower shape, applied before the thinning

If the last two match the reference within noise, then the honest statement is not "the structural family is excluded" but "the structural family is excluded
only as the last operation", which is a much smaller claim and the one the data support.

    python3 analysis/lane_815_order_of_operations.py
"""
import json
import os
import random

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
LEN = 12956
LAGS = (1, 2, 3, 4, 5, 8, 12, 20, 40)
CORPUS_RATE = 0.00667
CORPUS_PAIRS = 12955


def iid(n, seed=1234):
    rng = random.Random(seed)
    return [rng.randrange(N) for _ in range(n)]


def suppress(seq, supp=0.807, seed=7):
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


def block_permute(seq, k, seed=3):
    rng = random.Random(seed)
    blocks = [seq[i:i + k] for i in range(0, len(seq), k)]
    rng.shuffle(blocks)
    return [c for b in blocks for c in b]


def mask(seq, keep=(0, 1, 3)):
    return [c for i, c in enumerate(seq) if i % 5 in keep]


def rate(seq):
    return sum(1 for a, b in zip(seq, seq[1:]) if a == b) / (len(seq) - 1)


def lag_z(seq, lag):
    pairs = list(zip(seq, seq[lag:]))
    n = len(pairs)
    same = sum(1 for a, b in pairs if a == b)
    q = same / n
    sd = (q * (1 - q) / n) ** 0.5
    return (q - 1 / N) / sd if sd else 0.0


def main():
    base = iid(LEN)
    se = (CORPUS_RATE * (1 - CORPUS_RATE) / CORPUS_PAIRS) ** 0.5
    arms = {
        "suppress_only": suppress(base),
        "suppress_then_permute10": block_permute(suppress(base), 10),
        "permute10_then_suppress": suppress(block_permute(base, 10)),
        "permute1_then_suppress": suppress(block_permute(base, 1)),
        "mask_then_suppress": suppress(mask(base)),
    }
    out = {"generator": {"runes": LEN, "supp": 0.807}, "corpus": {"rate": CORPUS_RATE, "sigma": round(se, 6)}, "arms": {}}
    for name, seq in arms.items():
        out["arms"][name] = {"runes": len(seq), "doublet_rate": round(rate(seq), 5),
                             "sigma_vs_corpus": round((rate(seq) - CORPUS_RATE) / se, 1),
                             "max_abs_lag_z": round(max(abs(lag_z(seq, lag)) for lag in LAGS), 2)}
    ref = out["arms"]["suppress_only"]
    hidden = [out["arms"][k] for k in ("permute10_then_suppress", "permute1_then_suppress", "mask_then_suppress")]
    visible = out["arms"]["suppress_then_permute10"]
    indist = all(abs(a["sigma_vs_corpus"]) < 3 for a in hidden)
    out["verdict"] = {
        "statement": (
            "The order of operations decides whether the deficit can see disorder at all. With the permutation last, the doublet rate leaves the corpus's "
            "range at %.1f sigma; with the permutation first and the thinning second, the same disorder is invisible: %.5f, %.5f and %.5f against the "
            "reference's %.5f, i.e. %s sigma. So the exclusion I posted is a statement about the *last* operation on the printed runes, and not about the "
            "structural family in general - a construction that rearranges and then thins is untouched by every statistic this tree has."
            % (visible["sigma_vs_corpus"], hidden[0]["doublet_rate"], hidden[1]["doublet_rate"], hidden[2]["doublet_rate"], ref["doublet_rate"],
               ", ".join("%.1f" % a["sigma_vs_corpus"] for a in hidden))
            if indist else
            "The arms did not separate that way (%s), so the scope of the 41-sigma exclusion stands as posted."
            % {k: v["sigma_vs_corpus"] for k, v in out["arms"].items()}),
        "what_it_settles": ("Which exclusions the deficit actually buys: everything that happens after the thinning, and nothing that happens before it. That "
                            "narrows my own claim by a large factor and moves the pre-suppression family into the space that only a key hypothesis can test."),
        "caveat": ("The permutation is block-based on one generator; a permute-then-thin construction also has to be readable to matter, which is the readability "
                   "stage the other threads already impose. The point is about what the evidence can see, not about what a solver should assume."),
    }
    with open(os.path.join(HERE, "lane_815_order_of_operations.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
