"""The arithmetic family, re-scanned in both registers: it was excluded by an English score, and English was the only score it ever saw.

`lane_214` swept sixteen number-theoretic keystreams and kept four whose mod-29 distribution could produce a flat ciphertext at all -
`n`, `n^3`, `index*prime`, `phi(n)` - then decoded the corpus with each, both signs, and scored the results with the project quadgram model:
-7.47 to -7.53, i.e. noise. The exclusion is real *for English*. It is not an exclusion for a number list, and the book's own solved page
inside LP2 is enciphered with an arithmetic stream ("the primes are sacred, the totient function is sacred"), so this is the family where a
register other than prose is most plausible rather than least.

The instrument is the two-armed screen of lanes 909-914, with one change forced by the stream: an arithmetic stream is not periodic, so the
residue trick does not apply and the drift is absolute. The state is the drift d in 0..W, a fire is a transition d -> d + b, and the emission
is the bigram, whose second argument is again a function of (d, b):

    p_i = (c_i - k_{i+d}) mod 29,    p_{i-1} = (c_{i-1} - k_{i-1+d-b}) mod 29

Validated first on plants enciphered with the same stream family (does the absolute-drift DP read a plant at all?), then run on LP2's first
2 000 runes over all sixteen generators and both signs, with the family-size bar fixed in advance.

    python3 analysis/lane_915_arithmetic_registers.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_915_arithmetic_registers.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402
from lane_911_register_bigram import (N, SUPP, benford_list, numeric_bigram, prose_bigram,  # noqa: E402
                                      transliterate)

PREFIX = 1500
W = 64
BURN = 2


def primes(n):
    """Sieve: the first n primes."""
    limit = 40 if n < 10 else int(n * (np.log(n) + np.log(np.log(n)) + 2)) + 10
    sieve = np.ones(limit, dtype=bool)
    sieve[:2] = False
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = False
    return [int(p) for p in np.nonzero(sieve)[0][:n]]


def divisors(n):
    c = 0
    for d in range(1, int(n ** 0.5) + 1):
        if n % d == 0:
            c += 2 if d * d != n else 1
    return c


def totient(n):
    m, r, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            r -= r // p
        p += 1
    if m > 1:
        r -= r // m
    return r


def sigma(n):
    s = 0
    for d in range(1, int(n ** 0.5) + 1):
        if n % d == 0:
            s += d
            if d * d != n:
                s += n // d
    return s


def pi_count(n, pr):
    lo, hi = 0, len(pr)
    while lo < hi:
        mid = (lo + hi) // 2
        if pr[mid] <= n:
            lo = mid + 1
        else:
            hi = mid
    return lo


def fib(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def generators(length):
    pr = primes(length + 10)
    out = {}
    out["n"] = list(range(1, length + 1))
    out["n^2"] = [n * n for n in range(1, length + 1)]
    out["n^3"] = [n ** 3 for n in range(1, length + 1)]
    out["index*prime"] = [(i + 1) * pr[i] for i in range(length)]
    out["phi(n)"] = [totient(n) for n in range(1, length + 1)]
    out["prime"] = pr[:length]
    out["prime-1"] = [p - 1 for p in pr[:length]]
    out["prime+1"] = [p + 1 for p in pr[:length]]
    out["sigma(n)"] = [sigma(n) for n in range(1, length + 1)]
    out["tau(n)"] = [divisors(n) for n in range(1, length + 1)]
    out["pi(n)"] = [pi_count(n, pr) for n in range(1, length + 1)]
    out["prime gap"] = [pr[i + 1] - pr[i] for i in range(length)]
    out["triangular"] = [n * (n + 1) // 2 for n in range(1, length + 1)]
    out["prime^2"] = [p * p for p in pr[:length]]
    out["fibonacci"] = [fib(i) for i in range(1, length + 1)]
    out["n!"] = [int(np.prod(range(1, n % 10 + 2))) for n in range(1, length + 1)]
    return {k: [(v % N) for v in vals] for k, vals in out.items()}


def viterbi_absolute(ct, stream, Q, W=W, burn=BURN):
    """Absolute drift in 0..W; a fire is a transition d -> d + b, and the bigram's second argument is (d, b)."""
    ct = np.asarray(ct)
    st = np.asarray(stream)
    n = len(ct)
    neg = -1e18
    logQ = np.log(Q)
    start = np.log(Q.mean(axis=0))
    dr = np.arange(W + 1)
    score = start[(ct[0] - st[dr]) % N]
    ptr = np.zeros((n, W + 1), dtype=np.int8)
    for i in range(1, n):
        new = np.full(W + 1, neg)
        arg = np.zeros(W + 1, dtype=np.int8)
        p_now = (ct[i] - st[i + dr]) % N
        for b in range(burn + 1):
            prev = dr - b
            ok = prev >= 0
            if not ok.any():
                continue
            p_prev = (ct[i - 1] - st[(i - 1) + np.where(ok, prev, 0)]) % N
            cand = np.where(ok, score[np.where(ok, prev, 0)], neg) + logQ[p_prev, p_now]
            take = cand > new
            new = np.where(take, cand, new)
            arg = np.where(take, b, arg)
        score = new
        ptr[i] = arg
    d = int(np.argmax(score))
    total = float(score[d])
    out = [0] * n
    for i in range(n - 1, -1, -1):
        out[i] = int((ct[i] - st[i + d]) % N)
        if i:
            d -= int(ptr[i][d])
    return total / n, out


def encipher(plain, stream, rng):
    out, d = [], 0
    for p in plain:
        c = (p + stream[d]) % N
        while out and c == out[-1] and rng.random() < SUPP:
            d += 1
            c = (p + stream[d]) % N
        out.append(c)
        d += 1
    return out


def recovery(dec, plain):
    return float(np.mean(np.asarray(dec) == np.asarray(plain)))


def main():
    corpus, _ = load()
    corpus = corpus[:PREFIX]
    ref = transliterate(60000)
    Qn = numeric_bigram()
    Qp = prose_bigram(ref)
    G = generators(PREFIX * 4)

    # plants: does the absolute-drift DP read its own stream shape at all? A random stream first, because that is the case the window is
    # sized for, then an arithmetic stream, whose own repeats can burn more draws than any window can follow - a limitation to record.
    plants = {}
    rng = random.Random(3301)
    rnd_stream = [rng.randrange(N) for _ in range(PREFIX * 4)]
    for name, plain in (("numeric", benford_list(PREFIX, random.Random(11))), ("prose", transliterate(PREFIX))):
        ct = encipher(plain, rnd_stream, random.Random(3301))
        s, dec = viterbi_absolute(ct, rnd_stream, Qn if name == "numeric" else Qp)
        plants[name + "_random_stream"] = {"recovery": recovery(dec, plain), "score": s}
        g = "n^2"
        ct = encipher(plain, G[g], random.Random(3301))
        s2, dec2 = viterbi_absolute(ct, G[g], Qn if name == "numeric" else Qp)
        plants[name + "_arithmetic_stream"] = {"generator": g, "recovery": recovery(dec2, plain), "score": s2}

    rows = []
    for name, g in G.items():
        for sign in (1, -1):
            st = g if sign == 1 else [(-v) % N for v in g]
            a, _ = viterbi_absolute(corpus, st, Qn)
            b, _ = viterbi_absolute(corpus, st, Qp)
            rows.append({"generator": name, "sign": sign, "numeric": a, "prose": b, "delta": a - b})

    deltas = np.asarray([r["delta"] for r in rows])
    prose = np.asarray([r["prose"] for r in rows])
    mu, sd = float(deltas.mean()), float(deltas.std())
    expected_max = mu + sd * 2.53
    best = max(rows, key=lambda r: r["delta"])
    best_prose = max(rows, key=lambda r: r["prose"])

    result = {
        "prefix": PREFIX, "drift_window": W, "burn": BURN, "n_keys": len(rows),
        "plants": plants,
        "delta_max": float(deltas.max()), "delta_mean": mu, "delta_sd": sd,
        "expected_family_max": expected_max,
        "best_delta": best, "best_prose": best_prose,
        "prose_max": float(prose.max()), "prose_mean": float(prose.mean()),
        "rows": rows,
        "note": ("Absolute drift 0..W with up to BURN fires per position, bigram emissions. The family-size bar is the expected maximum of "
                 "a family of this size from its own spread, fixed before the scores are read. Plants use the same stream shape (n^2) so "
                 "that the question is the decoder, not the family."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("plants: " + "  ".join("%s %.3f" % (k, v["recovery"]) for k, v in plants.items()))
    print("keys %d  delta max %+.4f (%s sign %+d)  mean %+.4f sd %.4f  expected family max %+.4f -> %s"
          % (len(rows), deltas.max(), best["generator"], best["sign"], mu, sd, expected_max,
             "CHECK" if deltas.max() > expected_max else "noise"))
    print("prose max %+.4f (%s sign %+d)  mean %+.4f" % (prose.max(), best_prose["generator"],
                                                         best_prose["sign"], prose.mean()))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
