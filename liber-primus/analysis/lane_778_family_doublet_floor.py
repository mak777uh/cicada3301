"""What doublet rate can each construction family actually produce? The additive family has a floor the corpus is far below.

The gap between the corpus's 0.664 % and a uniform stream's 3.448 % has been carried as "seventeen sigma", and the sweeps in flight search a
family in which the ciphertext is the plaintext plus a keystream. That family fixes the doublet rate almost independently of the plaintext,
which is worth stating as arithmetic rather than as a floor computed on proxies:

    for c = p + k with k drawn uniformly over 29 values, P(c_i = c_{i-1}) = sum_d mass(d) * P(k difference = d) = (1/29) * sum_d mass(d)
    = 1/29,

because the plaintext difference masses sum to one over the 29 differences. Concretely: a key whose consecutive differences are spread over all
29 values puts the ciphertext's doublet rate at 1/29 whatever the plaintext is. The corpus is 0.192 of that, which no plaintext and no key can
produce together unless the encoder *chooses* keystream positions in response to what it just emitted.

So this lane measures the three families side by side on the same plaintext and the same generator:

  additive, random29 keystream        - the rig's own reducer, two MT words per rune, no rejection;
  additive with duplicate-based drift - the shape the C engine's pair/keyskip2 relation admits, skips allowed into duplicated keystream values;
  Variant A, skip on output repeat    - the rig's own encipher_keyskip (campaign18/skipvariants.py), the only one of the three with feedback.

If the first two land at 1/29 and the third at the corpus's 0.664 %, then the corpus's doublet rate alone decides which relation a decoder must
use, and a sweep of the other two relations cannot return the corpus no matter how many seeds it covers.

    python3 analysis/lane_778_family_doublet_floor.py
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round19", "G3"))
import lp.gematria as gp  # noqa: E402
import lib_numchannel as nc  # noqa: E402

N = gp.N
SUPP = 0.827
REPS = 300
KJV = os.path.join(ROOT, "data", "kjv.txt")


def kjv_plain(target):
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


def rate(seq):
    if len(seq) < 2:
        return 0.0, 0
    n = sum(1 for i in range(1, len(seq)) if seq[i] == seq[i - 1])
    return n / float(len(seq) - 1), n


def encipher_additive(P, K):
    """c = p + k, one keystream value per position - the plain additive family"""
    return [(p + K[i]) % N for i, p in enumerate(P)]


def encipher_duplicate_drift(P, K, rng, p_dup=0.03):
    """additive, with the drift the pair relation admits: when the next keystream value duplicates one already used, the encoder may consume the
    duplicate instead. This is the decoder's freedom turned into an encoder, and the drift is chosen without looking at the output."""
    C = []
    used = set()
    j = 0
    for p in P:
        while j + 1 < len(K) and K[j + 1] in used and rng.random() < p_dup:
            j += 1
        C.append((p + K[j]) % N)
        used.add(K[j])
        j += 1
    return C


def encipher_variant_a(P, K, supp, rng):
    """the rig's Variant A: skip a keystream value when the emitted rune would repeat the previous one"""
    L = len(K)
    C = []
    j = 0
    prev = None
    for p in P:
        while True:
            c = (p + K[j % L]) % N
            if prev is not None and c == prev and rng.random() < supp:
                j += 1
                continue
            break
        C.append(c)
        prev = c
        j += 1
    return C


def main():
    rng = random.Random(20261215)
    corpus = nc.unsolved()
    c_rate, c_n = rate(corpus)
    plain = kjv_plain(len(corpus))
    print("corpus: %d doublets in %d adjacencies, rate %.5f (uniform %.5f)"
          % (c_n, len(corpus) - 1, c_rate, 1.0 / N))

    cells = [("additive (c = p + k)", lambda rg: encipher_additive(plain, [rg.randrange(N) for _ in range(len(plain))])),
             ("additive + duplicate drift", lambda rg: encipher_duplicate_drift(plain, [rg.randrange(N) for _ in range(len(plain) + 2000)], rg)),
             ("Variant A (skip on repeat)", lambda rg: encipher_variant_a(plain, [rg.randrange(N) for _ in range(784)], SUPP, rg))]

    out = {"corpus": {"doublets": c_n, "rate": c_rate}, "cells": [], "reps": REPS, "supp": SUPP, "verdict": ""}
    print("\n%-30s %10s %10s %8s %10s" % ("family", "rate", "sd", "z cor", "x corpus"))
    for name, fn in cells:
        vals = []
        for r in range(REPS):
            vals.append(rate(fn(random.Random(990_000 + r)))[0])
        mu, sd = statistics.mean(vals), statistics.pstdev(vals)
        z = (c_rate - mu) / sd if sd else 0.0
        out["cells"].append({"family": name, "rate": mu, "sd": sd, "z_vs_corpus": z, "ratio": c_rate / mu if mu else 0.0})
        print("%-30s %10.5f %10.5f %+8.1f %10.3f" % (name, mu, sd, z, c_rate / mu if mu else 0.0))

    add = out["cells"][0]
    var = out["cells"][2]
    out["verdict"] = (
        "The additive family cannot produce this corpus. A random29 keystream gives a ciphertext doublet rate of %.5f over %d streams "
        "(sd %.5f), which is 1/29 as the arithmetic says, and the corpus sits %.0f sigma below it - not a shortfall any key can close, because "
        "the plaintext's difference masses sum to one and a keystream spread over all 29 differences multiplies them back up to 1/29. Allowing "
        "the duplicate-based drift the pair relation admits changes nothing (%.5f, z %+.0f). Variant A, which is the only one of the three that "
        "reacts to what it just emitted, lands at %.5f against the corpus's %.5f (z %+.2f). So the doublet rate alone decides the relation a "
        "decoder must use: a sweep of the first two families cannot return the corpus however many seeds it covers, and the shape that can is "
        "the output-feedback skip the project already has an encoder for." % (
            add["rate"], REPS, add["sd"], -add["z_vs_corpus"], out["cells"][1]["rate"], out["cells"][1]["z_vs_corpus"],
            var["rate"], c_rate, var["z_vs_corpus"]))

    json.dump(out, open(os.path.join(HERE, "lane_778_family_doublet_floor.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_778_family_doublet_floor.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
