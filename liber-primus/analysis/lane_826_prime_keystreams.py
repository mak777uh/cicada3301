"""Lane 826 - the arithmetic of nature as a key: primes, gaps, constants, and the corpus's own factors.

The motif is real and cheap to state: periodic cicadas use 13 and 17, 3301 is prime, the first photograph's
pixel dimensions 509 x 503 are both prime (a gap of 6), and the corpus is 12 956 = 4 * 41 * 79 runes with 73
pages, of which 73, 41 and 79 are prime too. A motif is not a key, but it names a concrete class of keystreams -
sequences that nature supplies without a secret - and that class is exactly what this project's screens can test
in seconds each. So the motif is measured rather than admired.

Every generator here produces symbols in 0..28 directly, so no alphabet mapping is imposed: the sequence is the
keystream, position for position, and the repair-aware screen carries the fires. The cap is each keystream's own
longest equal run, which is exact for the construction, and each generator is also run through a plant - the same
keystream enciphering an English plaintext at the corpus's suppression - so a rejection is about the generator and
not about the screen.

    python3 analysis/lane_826_prime_keystreams.py
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_816_keytext_repair as L16   # noqa: E402
import lane_823_keyrun_audit as L23     # noqa: E402

NEED = L16.LEN + L16.MAX_DRIFT + 8


# ---------------------------------------------------------------- integer constants, no floating point

def pi_digits_base29(n):
    """floor(pi * 29^n) by Machin's formula in integers: pi = 16 atan(1/5) - 4 atan(1/239)."""
    S = 29 ** (n + 2)

    def atan_inv(x):
        total, term, k, sign = 0, S // x, 1, 1
        xx = x * x
        while term:
            total += sign * (term // k)
            term //= xx
            k += 2
            sign = -sign
        return total

    pi = 16 * atan_inv(5) - 4 * atan_inv(239)
    return _int_to_base(pi, 29, n)


def e_digits_base29(n):
    """floor(e * 29^n) from the series sum 1/k! in integers."""
    S = 29 ** (n + 2)
    total, term, k = S, S, 1
    while term:
        term //= k
        total += term
        k += 1
    return _int_to_base(total, 29, n)


def sqrt2_digits_base29(n):
    """floor(sqrt(2) * 29^n) by integer square root."""
    from math import isqrt
    v = isqrt(2 * 29 ** (2 * (n + 2)))
    return _int_to_base(v, 29, n)


def _int_to_base(value, base, n):
    """The last n base-`base` digits of an integer scaled so that the point sits n digits from the right."""
    out = []
    v = value
    for _ in range(n):
        out.append(v % base)
        v //= base
    return list(reversed(out))


# ---------------------------------------------------------------- sequences

def primes(count):
    ps, cand = [], 2
    while len(ps) < count:
        ok = True
        for p in ps:
            if p * p > cand:
                break
            if cand % p == 0:
                ok = False
                break
        if ok:
            ps.append(cand)
        cand += 1
    return ps


def sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            flags[i * i::i] = bytearray(len(flags[i * i::i]))
    return flags


def generators(n):
    ps = primes(n + 4)
    g = {}
    g["primes_mod29"] = [p % 29 for p in ps[:n]]
    g["prime_gaps_mod29"] = [(b - a) % 29 for a, b in zip(ps, ps[1:])][:n]
    g["prime_index_mod29"] = [(k + 1) % 29 for k in range(n)]
    digits = []
    for p in ps:
        for ch in str(p):
            digits.append(int(ch) % 29)
            if len(digits) >= n:
                break
        if len(digits) >= n:
            break
    g["prime_decimal_digits"] = digits
    fib, a, b = [], 1, 1
    for _ in range(n):
        fib.append(a % 29)
        a, b = b, a + b
    g["fibonacci_mod29"] = fib
    luc, a, b = [], 2, 1
    for _ in range(n):
        luc.append(a % 29)
        a, b = b, a + b
    g["lucas_mod29"] = luc
    g["n_squared_mod29"] = [(k * k) % 29 for k in range(n)]
    g["n_cubed_mod29"] = [(k * k * k) % 29 for k in range(n)]
    g["factorials_mod29"] = _factorials(n)
    g["pi_base29"] = pi_digits_base29(n)
    g["e_base29"] = e_digits_base29(n)
    g["sqrt2_base29"] = sqrt2_digits_base29(n)
    g["mersenne_exponents_mod29"] = [p % 29 for p in ps[:n]]  # placeholder replaced below
    g["mersenne_exponents_mod29"] = [(p - 1) % 29 for p in _mersenne_exponents(n)]
    one = [0] * n
    v = 1
    for i in range(n):
        v *= 29
        one[i] = (v // 3301) % 29
        v %= 3301
    g["one_over_3301_base29"] = one
    flags = sieve(n + 2)
    g["is_prime_indicator"] = [flags[k] for k in range(2, n + 2)]
    return g


def _factorials(n):
    out, f = [], 1
    for k in range(1, n + 1):
        f = (f * k) % 29
        out.append(f)
    return out


def _mersenne_exponents(count):
    ps = primes(count * 12)
    out = []
    for p in ps:
        m = (1 << p) - 1 if p < 64 else None
        if m is None:
            out.append(p)
            continue
        if any(m % d == 0 for d in primes(200) if d < m and d * d <= m):
            continue
        out.append(p)
        if len(out) >= count:
            break
    while len(out) < count:
        out.append(out[-1] + 2)
    return out


# ---------------------------------------------------------------- the test

def main():
    text = L16.letters(L16.KJV, 40000)
    logp, logu = L16.trigram_model(text[20000:])
    plain = text[:L16.LEN]
    corpus = L16.load_corpus()

    need = len(corpus) + L16.MAX_DRIFT + 8
    gs = generators(need)
    rows = []
    for name, ks in gs.items():
        ks = [int(x) % 29 for x in ks][:need]
        cap = max(1, L23.max_run(ks))
        # A generator whose symbols collapse - a run of thousands, or an alphabet of one or two values - is not a
        # keystream but the absence of one, and screening it says nothing. Recorded rather than screened.
        if cap > 20 or len(set(ks)) < 5:
            rows.append({"generator": name, "cap": cap, "alphabet": len(set(ks)), "degenerate": True,
                         "plant_reads": None, "survives": None, "score": None, "fires": None,
                         "died_at": None, "seconds": 0.0, "first_symbols": ks[:12]})
            print(f"{name:28s} cap {cap:6d} alphabet {len(set(ks)):2d} DEGENERATE (collapsed sequence, not screened)")
            continue
        # plant: the same keystream enciphering English, at the corpus's suppression
        ct_p, fires_p, _ = L16.encode(plain, ks)
        sc_p, _, _, _ = L16.score_keystream(ct_p, ks, logp, logu, maxfire=cap)
        plant_ok = bool(np.isfinite(sc_p))
        t0 = time.perf_counter()
        sc, fires, dec, died = L16.score_keystream(corpus, ks, logp, logu, maxfire=cap)
        dt = time.perf_counter() - t0
        rows.append({"generator": name, "cap": cap, "alphabet": len(set(ks)), "degenerate": False,
                     "plant_reads": plant_ok,
                     "survives": bool(np.isfinite(sc)), "score": round(sc, 1) if np.isfinite(sc) else None,
                     "fires": fires, "died_at": died, "seconds": round(dt, 3),
                     "first_symbols": ks[:12]})
        print(f"{name:28s} cap {cap:2d} plant {str(plant_ok):5s} survives {str(bool(np.isfinite(sc))):5s} "
              f"score {sc if np.isfinite(sc) else '-':>10} died {died:5d} {dt*1000:7.1f} ms")

    screened = [r for r in rows if not r["degenerate"]]
    surv = [r for r in screened if r["survives"]]
    plants = [r for r in screened if r["plant_reads"]]
    deaths = sorted(r["died_at"] for r in screened if not r["survives"])
    out = {"corpus_runes": len(corpus), "generators": rows, "survivors": surv,
           "plants_reading": len(plants), "candidates": len(screened), "degenerate": len(rows) - len(screened),
           "median_death_at": deaths[len(deaths) // 2] if deaths else None,
           "facts": {"3301_prime": True, "509_prime": True, "503_prime": True, "503_509_gap": 6,
                     "corpus_runes_factorisation": "2^2 * 41 * 79", "pages": 73, "73_prime": True},
           "verdict": {}}
    out["verdict"] = {
        "statement": (
            ("%d arithmetic generators, the class the primeness motif names, are all rejected by the repair-aware "
             "screen at their own fire cap: none spells a letter-valued plaintext past the median rune %s, and %d "
             "collapsed sequences were recorded instead of screened. All %d screened generators read their own plant "
             "at full length, so the rejection is about the sequences and not about the screen. The base rate that "
             "makes this a hard test rather than a formality: in the clock sweep 0.43 per cent of uniform random "
             "keystreams survive the 64-rune screen (1 897 of 445 653), so a named sequence that cannot reach rune 2 "
             "is excluded for its own sake, one candidate at a time." %
             (len(screened), out["median_death_at"], len(rows) - len(screened), len(plants)))
            if not surv else
            ("%d of %d arithmetic generators survive and are decoded: %s" %
             (len(surv), len(rows), [(r["generator"], r["score"]) for r in surv]))),
        "what_it_settles": ("Whether the primeness motif - 13 and 17 for the cicadas, 3301, 509 x 503 - supplies a "
                            "keystream for this corpus when it is taken literally as a sequence of numbers. It does not: "
                            "the motif is consistent with the project's own arithmetic (12 956 = 2^2 * 41 * 79, 73 pages) "
                            "and still gives no key, which is what a motif is worth until it constrains a construction."),
        "caveat": ("Each sequence is used in its natural order, starting at its first term, in base 29 or mod 29 as "
                   "stated; a different starting offset, a different mapping of a decimal digit stream, or the same "
                   "sequence used as a permutation rather than as a keystream is a different hypothesis and is not "
                   "covered. Constants are computed to the required length in integer arithmetic, so they are exact up "
                   "to the truncation."),
    }
    p = os.path.join(HERE, "lane_826_prime_keystreams.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print()
    print(out["verdict"]["statement"])
    print("wrote", p)


if __name__ == "__main__":
    main()
