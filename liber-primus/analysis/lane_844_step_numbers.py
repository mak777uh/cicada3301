"""P14-CHAIN, third step: the integer families, pointed at the step stream.

The comparison `lane_843` built is exact, so it costs one pass per candidate: the observed step stream is compared rune by rune with a
candidate stream, and each candidate carries its own null, because a stream that only ever takes the values 0..9 meets a uniform step
stream at a lower rate than one that takes all 29.

The families here are the integer ones the ledger has already asked about as symbol keystreams - the printed integers of the book, the
counters, the primes, the totient, the prime-counting function, the polygonal and exponential sequences, and the 28 affine counters - plus
the decimal expansions of the constants, which are the same kind of object. Under the chain reading these are the natural key families:
a keystream of integers taken mod 29 is a keystream of steps, and nothing but this comparison can see it.

  python3 analysis/lane_844_step_numbers.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from corpus_canonical import load  # noqa: E402

N = 29
DRAWS = 16


def primes_upto_count(k, cap=400000):
    sieve = np.ones(cap, dtype=bool)
    sieve[:2] = False
    for p in range(2, int(cap ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p::p] = False
    return np.flatnonzero(sieve)[:k]


def phi_upto(k):
    phi = np.arange(k + 1, dtype=np.int64)
    for p in range(2, k + 1):
        if phi[p] == p:
            phi[p::p] -= phi[p::p] // p
    return phi[1:k + 1]


def pi_upto(k):
    sieve = np.ones(k + 1, dtype=bool)
    sieve[:2] = False
    for p in range(2, int(k ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p::p] = False
    return np.cumsum(sieve)[1:k + 1]


def printed_integers():
    """The integers the book prints, as the ledger counted them (K-INST-*, row E46): a cyclic stream of their residues."""
    vals = [3301, 509, 503, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
    return np.asarray(vals, dtype=np.int64) % N


def families(n):
    out = {}
    idx = np.arange(1, n + 1, dtype=np.int64)
    out["n mod 29"] = idx % N
    out["n^2 mod 29"] = (idx ** 2) % N
    out["n^3 mod 29"] = (idx ** 3) % N
    out["triangular mod 29"] = (idx * (idx + 1) // 2) % N
    out["primes mod 29"] = primes_upto_count(n) % N
    out["pi(n) mod 29"] = pi_upto(n) % N
    out["phi(n) mod 29"] = phi_upto(n) % N
    fab = np.zeros(n, dtype=np.int64)
    a, b = 1, 1
    for i in range(n):
        fab[i] = a % N
        a, b = b, (a + b) % (N * N)
    out["fibonacci mod 29"] = fab
    for base in (2, 3, 5, 7):
        out["%d^n mod 29" % base] = np.array([pow(base, int(i), N) for i in idx[:min(n, 2000)]] + [0] * max(0, n - 2000))[:n]
    for k in range(1, N):
        out["1 + %d n mod 29" % k] = (1 + k * idx) % N
    for name, digits in (("pi", "31415926535897932384626433832795028841971693993751"),
                         ("e", "27182818284590452353602874713526624977572470936999"),
                         ("sqrt2", "14142135623730950488016887242096980785696718753769"),
                         ("phi", "16180339887498948482045868343656381177203091798057")):
        d = np.asarray([int(c) for c in digits], dtype=np.int64)
        out["digits of " + name] = np.resize(d, n) % N
    out["printed integers, cyclic"] = np.resize(printed_integers(), n)
    return out


def comparison(obs, cand, prob, rng):
    m = min(len(obs), len(cand))
    cand = cand[:m]
    rate = float((obs[:m] == cand).mean())
    sim = rng.choice(N, size=(DRAWS, m), p=prob)
    hits = (sim == cand).sum(axis=1) / m
    mu, sd = float(hits.mean()), float(hits.std(ddof=1))
    return rate, mu, (rate - mu) / sd if sd > 0 else 0.0, m


def main():
    runes, pg = load()
    steps = np.concatenate([np.diff(np.asarray(p, dtype=np.int64)) % N for p in pg])
    cnt = np.bincount(steps, minlength=N).astype(float)
    prob = cnt / cnt.sum()
    print("canonical: %d steps from %d runes, zero rate %.5f" % (len(steps), len(runes), prob[0]))

    rng = np.random.default_rng(31)
    rows = []
    for tag, cand in families(len(steps)).items():
        rate, mu, z, m = comparison(steps, cand, prob, rng)
        rows.append((tag, rate, mu, z, m))
    rows.sort(key=lambda t: -t[3])
    exp_max = (2.0 * np.log(len(rows))) ** 0.5
    print("\n%d integer families as step keystreams; expected max z if nothing is there %.2f" % (len(rows), exp_max))
    for tag, rate, mu, z, m in rows[:8]:
        print("  %-28s %.5f  null %.5f  z %5.2f  (%d)" % (tag, rate, mu, z, m))
    over = [t for t in rows if t[3] >= 3.0]
    print("  families over 3: %d" % len(over))

    out = {"steps": int(len(steps)), "candidates": len(rows), "expected_max_z_iid": round(exp_max, 2),
           "over_3": len(over),
           "top": [{"tag": t, "rate": round(r, 5), "null_mean": round(mu, 5), "z": round(z, 2), "n": m} for t, r, mu, z, m in rows[:10]],
           "all": [{"tag": t, "z": round(z, 2)} for t, r, mu, z, m in rows]}
    with io.open(os.path.join(HERE, "lane_844_step_numbers.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_844_step_numbers.json")


if __name__ == "__main__":
    main()
