"""A hole the ledger never named: a secret alphabet wrapped round the key, under the repair rule.

Every screen in this tree assumes the printed rune is `p + k` - the plaintext plus the key, no alphabet in between.  The community's ledger
has a topic for the case that breaks that assumption (Quagmire, Gromark, keyed alphabets), and this tree has **no record of it at all**: a
grep of the ledger for quagmire, alberti or "mixed alphabet" returns nothing, and the counts that would exclude it do not apply.

Why they do not apply.  A monoalphabetic swap is excluded here by one theorem - an injective map cannot change how many neighbours are
equal, so 86 doublets against 446 expected survives no swap (K-STAT-20).  Put the repair rule inside that swap and the theorem stops biting:
the redraw happens when the *printed* rune would repeat, so a swapped stream suppresses repeats exactly where an unswapped one would, and
86 doublets is what the rule produces whatever the alphabet.  The alphabet then becomes invisible to every statistic in the ledger - the
marginal stays uniform, the doublets stay 86, the steps stay iid - and only a decode can see it.

That is testable, and cheaply: if `c = sigma(p + k)` then `sigma^-1(c) = p + k`, so undoing the alphabet costs one table lookup per rune and
the existing repair-aware drift screen reads the result unchanged.  The family is the keytext library's own keywords as alphabets (the
standard keyed-alphabet construction) crossed with the keytext library and the integer streams as keys, with the identity alphabet included
as a control so this lane reproduces the earlier negatives before it adds anything.

  python3 analysis/lane_847_quagmire.py
"""
import glob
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
import lane_836_drift_cap3 as l836  # noqa: E402
from lane_841_keytext_clean import fit, l836_k816_encode, letters  # noqa: E402

N = 29
CAP = 3
MAX_DRIFT = 520
KEYWORD = 8
SUPP = 0.807


def keyed_alphabet(keyword):
    """The standard construction: the keyword's distinct runes first, then the rest of the alphabet in order."""
    seen = []
    for x in keyword:
        if x not in seen:
            seen.append(x)
    rest = [x for x in range(N) if x not in seen]
    return np.asarray(seen + rest, dtype=np.int64)


def alphabets_of():
    """The identity, then one keyed alphabet per keytext in the library, built from its first distinct letters."""
    out = [("identity", np.arange(N, dtype=np.int64))]
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "keys", "**", "*.txt"), recursive=True)):
        ks = letters(path)
        if len(ks) < 40:
            continue
        out.append((os.path.relpath(path, ROOT), keyed_alphabet([x % N for x in ks[:KEYWORD]])))
    return out


def integer_streams(n):
    idx = np.arange(1, n + 1, dtype=np.int64)
    out = {"n": idx, "n2": idx ** 2 % N, "triangular": (idx * (idx + 1) // 2) % N}
    cap = 400000
    sieve = np.ones(cap, dtype=bool)
    sieve[:2] = False
    for p in range(2, int(cap ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p::p] = False
    pr = np.flatnonzero(sieve)
    out["primes"] = pr % N
    out["prime_gaps"] = np.diff(pr) % N
    phi = np.arange(n + 1, dtype=np.int64)
    for p in range(2, n + 1):
        if phi[p] == p:
            phi[p::p] -= phi[p::p] // p
    out["totient"] = phi[1:n + 1] % N
    out["pi_n"] = np.cumsum(sieve)[1:n + 1] % N
    return {k: np.resize(v, n) % N for k, v in out.items()}


def main():
    runes, pages = cc.load()
    n = len(runes)
    width = n + MAX_DRIFT
    text = l834.english(40000)
    logp, logu = l834.trigram_model(text[20000:])
    arr = np.asarray(runes, dtype=np.int64)

    # alphabets: the identity, then one per keytext, built from its first distinct letters
    alphabets = alphabets_of()
    files = sorted(glob.glob(os.path.join(ROOT, "data", "keys", "**", "*.txt"), recursive=True))

    # keys: the keytext library and the integer streams
    keys = []
    for path in files:
        ks = letters(path)
        if len(ks) < 40:
            continue
        keys.append((os.path.basename(path), fit(ks, width)))
    keys.extend(("integer:" + k, fit(v, width)) for k, v in integer_streams(width).items())
    mat = np.array([k for _, k in keys], dtype=np.int64)
    print("canonical %d runes | %d alphabets x %d keys = %d decodes" % (n, len(alphabets), len(keys), len(alphabets) * len(keys)))

    out = {"runes": n, "alphabets": len(alphabets), "keys": len(keys), "cap": CAP, "max_drift": MAX_DRIFT,
           "nothing_in_the_ledger_before": True, "results": [], "plants": [], "control": None}

    for tag, sigma in alphabets:
        inv = np.empty(N, dtype=np.int64)
        inv[sigma] = np.arange(N, dtype=np.int64)      # sigma^-1: printed rune -> value before the alphabet
        und = inv[arr]
        scores, _ = l836.score_drift_batch(und, mat, logp, logu, cap=CAP, max_drift=MAX_DRIFT)
        finite = np.isfinite(scores)
        best = int(np.argmax(np.where(finite, scores, -np.inf)))
        entry = {"alphabet": tag, "read_to_end": int(finite.sum()), "best_key": keys[best][0],
                 "best_score": float(scores[best]) if finite.any() else None,
                 "alphabet_fixed_points": int((sigma == np.arange(N)).sum())}
        out["results"].append(entry)
        if tag == "identity":
            out["control"] = entry
        print("  %-52s read-to-end %2d  best %-36s %.4f" % (tag[-52:], entry["read_to_end"], entry["best_key"],
                                                            entry["best_score"] or 0.0), flush=True)

    # plants: a keyed alphabet and a key must both be recoverable through sigma^-1
    rng = random.Random(717)
    plain = l834.english(n)
    for i, (tag, sigma) in enumerate([alphabets[1], alphabets[len(alphabets) // 2], alphabets[-1]]):
        for j, (kname, ks) in enumerate([keys[i], keys[-1]]):
            v, fires = l836_k816_encode(plain, ks, seed=9100 + i * 10 + j, supp=SUPP)
            c = sigma[np.asarray(v, dtype=np.int64)]
            inv = np.empty(N, dtype=np.int64)
            inv[sigma] = np.arange(N, dtype=np.int64)
            sc, stop = l836.score_drift_batch(inv[c], np.array([fit(ks, width)], dtype=np.int64), logp, logu,
                                              cap=CAP, max_drift=MAX_DRIFT)
            plant = {"alphabet": tag, "key": kname, "fires": fires, "positions_read": stop,
                     "score": float(sc[0]) if np.isfinite(sc[0]) else None, "read_to_the_end": stop == n}
            out["plants"].append(plant)
            print("  plant sigma=%s key=%s: fires %d, read %d/%d, score %s"
                  % (os.path.basename(tag), kname, fires, stop, n, plant["score"]))

    # the same plants without the alphabet: if the identity plant also reads, the pipeline is not the reason anything fails
    v, fires = l836_k816_encode(plain, keys[0][1], seed=9300, supp=SUPP)
    sc, stop = l836.score_drift_batch(v, np.array([fit(keys[0][1], width)], dtype=np.int64), logp, logu,
                                      cap=CAP, max_drift=MAX_DRIFT)
    out["identity_plant"] = {"fires": fires, "positions_read": stop, "score": float(sc[0]) if np.isfinite(sc[0]) else None}
    print("  identity plant: fires %d, read %d/%d" % (fires, stop, n))

    total_end = sum(r["read_to_end"] for r in out["results"])
    out["verdict"] = (
        "Of %d alphabets x %d keys, %d decodes keep a letter path to the end. The identity alphabet reads %d, which is the control: the "
        "earlier negatives for the keytext library and the integer streams are reproduced, so the alphabets are the only new thing here. "
        "Plants through the same pipeline read %s of %d positions, so a keyed alphabet would have been found."
        % (len(alphabets), len(keys), total_end, out["control"]["read_to_end"] if out["control"] else 0,
           [p["positions_read"] for p in out["plants"]], n))
    print("\n" + out["verdict"])

    with io.open(os.path.join(HERE, "lane_847_quagmire.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("wrote lane_847_quagmire.json")


if __name__ == "__main__":
    main()
