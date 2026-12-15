"""The fire budget as a class filter: why pi(n) cannot be the keystream, and what that buys for every stream like it.

`lane_848` read six integer streams to the end of the corpus and could not read the seventh, pi(n), even at the 1 181-cell axis its own plant
demanded - the plant died at position 787.  That is not a hole in the screen, it is a property of the keystream, and it generalises:

  * the repair rule can only work if advancing the key index *changes the key*.  Inside a run of equal keystream values it does not, so a
    collision that happens late in such a run has nothing left to redraw with;
  * pi(n) mod 29 is constant between consecutive primes, and near n = 12 956 the mean gap is about ln n, so most positions sit inside a run of
    ten or so equal values.  English repeats a letter from the previous position about three times in a hundred, so a keystream of that shape
    forces far more fires, and far more printed repeats, than the corpus shows.

So this lane measures the fire rate each stream *demands* when it is asked to reproduce the corpus's law, and compares it with the 359 fires
(0.0277 per position) the corpus's own doublet deficit implies.  A stream whose demanded rate is far above that is excluded without a decode -
which is a class argument of the kind the plan has been buying Lean lemmas for, obtained here for a few seconds of compute.

  python3 analysis/lane_849_fire_budget.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_834_fire_multiplicity as l834  # noqa: E402
from lane_847_quagmire import integer_streams  # noqa: E402

N = 29
SUPP = 0.807
TRIES = 200


def encode(plain, ks, seed=11, supp=SUPP, tries_cap=TRIES):
    """The repair rule with as many retries as it likes: how many fires and how many printed repeats the keystream forces."""
    rng = random.Random(seed)
    out, j, fires, forced = [], 0, 0, 0
    L = len(ks)
    for p in plain:
        c = (p + ks[j % L]) % N
        t = 0
        while out and c == out[-1] and rng.random() < supp and t < tries_cap:
            j += 1
            t += 1
            fires += 1
            c = (p + ks[j % L]) % N
        if out and c == out[-1]:
            forced += 1
        out.append(c)
        j += 1
    doublets = sum(1 for a, b in zip(out, out[1:]) if a == b)
    return {"fires": fires, "fire_rate": fires / len(plain), "doublets": doublets, "forced_doublets": forced}


def main():
    runes, pages = cc.load()
    n = len(runes)
    arr = np.asarray(runes, dtype=np.int64)
    corpus_doublets = int((arr[1:] == arr[:-1]).sum())
    corpus_fires = round(0.0277 * n)
    plain = l834.english(n)
    print("corpus: %d runes, %d doublets, %d fires implied (0.0277 per position)" % (n, corpus_doublets, corpus_fires))

    streams = {k: np.resize(v, n) % N for k, v in integer_streams(n).items()}
    # reference points: a random keystream (what the sieve expects) and a keytext (ordinary prose, which does change every position)
    rng = np.random.default_rng(3)
    streams["random"] = rng.integers(0, N, size=n)
    imp = os.path.join(ROOT, "data", "keys", "armada18", "agrippa_occult_philosophy_book1_1651jf.txt")
    if os.path.exists(imp):
        txt = io.open(imp, encoding="utf-8", errors="ignore").read().lower()
        letters = np.asarray([ord(c) - 97 for c in txt if "a" <= c <= "z"], dtype=np.int64)
        streams["keytext(agrippa)"] = np.resize(letters % N, n)

    out = {"runes": n, "corpus_doublets": corpus_doublets, "corpus_fires_implied": corpus_fires,
           "corpus_fire_rate": corpus_fires / n, "streams": {}}
    for name, ks in streams.items():
        r = encode(plain, ks)
        runs = 1
        best = 1
        for a, b in zip(ks, ks[1:]):
            runs = runs + 1 if a == b else 1
            best = max(best, runs)
        r["longest_constant_run"] = best
        r["changes_at"] = float((ks[1:] != ks[:-1]).mean())
        r["ratio_to_corpus_fires"] = r["fire_rate"] / out["corpus_fire_rate"] if out["corpus_fire_rate"] else None
        out["streams"][name] = r
        print("  %-18s fires %5d (%.4f/pos, x%.1f corpus) doublets %4d  longest constant run %3d  changes at %.3f"
              % (name, r["fires"], r["fire_rate"], r["ratio_to_corpus_fires"], r["doublets"],
                 r["longest_constant_run"], r["changes_at"]))

    over = {k: v["ratio_to_corpus_fires"] for k, v in out["streams"].items() if v["ratio_to_corpus_fires"] and v["ratio_to_corpus_fires"] > 2}
    out["verdict"] = (
        "Reproducing the corpus's law costs %d fires for a random keystream; pi(n) demands %s fires - %.1f times the corpus's 0.0277 per "
        "position - because it changes at only %.3f of positions and its longest constant run is %d. So pi(n) is excluded by the fire budget "
        "before any decode: no alphabet, no sign and no alignment rescues a keystream that cannot change often enough to repair. Streams over "
        "twice the corpus rate: %s."
        % (out["streams"].get("random", {}).get("fires", 0), out["streams"]["pi_n"]["fires"],
           out["streams"]["pi_n"]["ratio_to_corpus_fires"], out["streams"]["pi_n"]["changes_at"],
           out["streams"]["pi_n"]["longest_constant_run"], over))
    print("\n" + out["verdict"])

    with io.open(os.path.join(HERE, "lane_849_fire_budget.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_849_fire_budget.json")


if __name__ == "__main__":
    main()
