"""C19 submission: a second implementation of six ledger negatives, written from the published specs only.

This file follows the six row specifications and the shared definitions document; it does not import, copy or read any of the project's code, and it
touches no path other than the one public data file the specs name. Every routine below is derived from the prose: the alphabet table, the score, the
running-sum key, the totient and Carmichael ladders, the prime-family generators, the canon-as-key window, the page-pair window, and the affine-plus-periodic
transform on page 49.

    run(row_id, keys, ciphertext) -> [{"plain_idx": [...], "score": float}, ...]

Rows this file does not implement raise NotImplementedError, which the checker treats as a skip. All six are implemented.

Deliberate deviations from the reference reading, kept visible because either could be the spec's intent:
  * for `digitsum` the spec says the loop leaves a value below ten, so the result is that value; no mod 29 is applied after the loop, only before the
    key is used, and `run` itself is never reduced (the spec is explicit that it is not);
  * for `lambda` the spec's table is implemented literally, including lambda(1) = lambda(2) = 1 and the 2^k rule for k >= 3.
"""
import math
import os

TOKENS = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T", "B", "E", "M", "L",
          "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
PRIME = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
N = 29

_QUAD = None


def _quad_path():
    cands = [os.environ.get("C19_QUADGRAM_TABLE") or "",
             os.path.join("liber-primus", "data", "english_quadgrams.txt"),
             os.path.join("..", "liber-primus", "data", "english_quadgrams.txt"),
             os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "english_quadgrams.txt")]
    for c in cands:
        if c and os.path.exists(c):
            return c
    raise RuntimeError("quadgram table not found; set C19_QUADGRAM_TABLE")


def _quad():
    global _QUAD
    if _QUAD is None:
        counts = {}
        for line in open(_quad_path(), encoding="utf-8"):
            parts = line.split()
            if len(parts) == 2:
                counts[parts[0]] = int(parts[1])
        total = sum(counts.values())
        log_total = math.log10(total)
        floor = math.log10(0.01) - log_total
        _QUAD = ({q: math.log10(c) - log_total for q, c in counts.items()}, floor)
    return _QUAD


def score(plain):
    """Mean base-10 quadgram log-probability of the transliteration, per the shared definitions."""
    table, floor = _quad()
    s = "".join(TOKENS[i] for i in plain)
    m = len(s)
    if m - 3 <= 0:
        return -999.0
    total = 0.0
    for i in range(m - 3):
        total += table.get(s[i:i + 4], floor)
    return total / (m - 3)


def _sieve(limit):
    """Primes below limit, as a boolean bytearray."""
    flags = bytearray([1]) * (limit + 1)
    flags[0:2] = b"\0\0"
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            flags[i * i::i] = bytearray(len(flags[i * i::i]))
    return flags


_PRIME_LIST = None


def primes_upto_index(k):
    """The first k primes (p_0 = 2)."""
    global _PRIME_LIST
    if _PRIME_LIST is None or len(_PRIME_LIST) < k:
        limit = 300000 if k <= 25000 else int(k * (math.log(k) + math.log(math.log(k)) + 3))
        flags = _sieve(limit)
        _PRIME_LIST = [i for i in range(limit + 1) if flags[i]]
        while len(_PRIME_LIST) < k:
            limit *= 2
            flags = _sieve(limit)
            _PRIME_LIST = [i for i in range(limit + 1) if flags[i]]
    return _PRIME_LIST[:k]


_SMALL_PRIMES = None


def _small_primes(limit):
    """Primes up to limit, for trial division: the numbers here reach 10^7, so sqrt is 3 000."""
    global _SMALL_PRIMES
    if _SMALL_PRIMES is None or _SMALL_PRIMES[-1] < limit:
        flags = _sieve(max(limit, 10000))
        _SMALL_PRIMES = [i for i in range(len(flags)) if flags[i]]
    return _SMALL_PRIMES


def _factor(n):
    if n < 2:
        return {}
    out = {}
    for p in _small_primes(int(math.isqrt(n)) + 1):
        if p * p > n:
            break
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        if n == 1:
            break
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def phi(n):
    if n < 1:
        return 0
    if n == 1:
        return 1
    out = 1
    for p, e in _factor(n).items():
        out *= (p - 1) * p ** (e - 1)
    return out


def carmichael(n):
    if n < 1:
        return 0
    if n == 1:
        return 1
    out = 1
    for p, e in _factor(n).items():
        if p == 2 and e >= 3:
            lam = 2 ** (e - 2)
        else:
            lam = (p - 1) * p ** (e - 1)
        out = out * lam // math.gcd(out, lam)
    return out


def digitsum(n):
    while n >= 10:
        s = 0
        while n:
            s += n % 10
            n //= 10
        n = s
    return n


def key_value(fname, run):
    if fname == "mod29":
        return run % N
    if fname == "totient":
        return (run - 1) % N if run > 0 else 0
    if fname == "digitsum":
        return digitsum(run)
    raise NotImplementedError(fname)


# ------------------------------------------------------------------ rows
def row_n1(keys, pages):
    """R11-N1: cumulative-gematria feedback autokey, 48 configurations."""
    segs = pages[:55]
    out = []
    for k in keys:
        rev = k["dir"] == "rev"
        source, fname, sign = k["source"], k["f"], int(k["sign"])

        def one_unit(unit):
            run = 0
            dec = []
            for c in unit:
                kv = key_value(fname, run)
                p = (int(c) - sign * kv) % N
                dec.append(p)
                run = run + (PRIME[p] if source == "pt" else PRIME[int(c)])
            return dec

        if k["mode"] == "continuous":
            unit = [x for s in segs for x in s]
            dec = one_unit(unit[::-1] if rev else unit)
        else:
            dec = []
            for s in segs:
                dec.extend(one_unit(s[::-1] if rev else s))
        out.append({"plain_idx": dec, "score": score(dec)})
    return out


def _n5_keystream(gen, c):
    """R11-N5: eight arithmetic-function ladders over the first len(c) positions."""
    m = len(c)
    ps = primes_upto_index(m)
    if gen == "phi_phi_prime":
        return [phi(phi(ps[i])) for i in range(m)]
    if gen == "lambda_prime":
        return [carmichael(ps[i]) for i in range(m)]
    if gen == "phi_runsum":
        run = 0
        out = []
        for i in range(m):
            run += ps[i]
            out.append(phi(run))
        return out
    if gen == "phiphi_runsum":
        run = 0
        out = []
        for i in range(m):
            run += ps[i]
            out.append(phi(phi(run)))
        return out
    if gen == "lambda_runsum":
        run = 0
        out = []
        for i in range(m):
            run += ps[i]
            out.append(carmichael(run))
        return out
    if gen == "phi_primeindex":
        return [phi(i + 1) for i in range(m)]
    if gen == "phi_phi_prime_RI":
        return [phi(phi(PRIME[int(c[i])])) for i in range(m)]
    if gen == "phi_runsum_RI":
        run = 0
        out = []
        for i in range(m):
            run += PRIME[int(c[i])]
            out.append(phi(run))
        return out
    raise NotImplementedError(gen)


def row_n5(keys, pages):
    c = [x for s in pages[:55] for x in s][:1500]
    cache = {}
    out = []
    for k in keys:
        gen = k["gen"]
        if gen not in cache:
            cache[gen] = _n5_keystream(gen, c)
        ks = cache[gen]
        sign, off = int(k["sign"]), int(k["offset"])
        dec = [(int(c[i]) + sign * (ks[i] + off)) % N for i in range(len(c))]
        out.append({"plain_idx": dec, "score": score(dec)})
    return out


def row_r26(keys, pages):
    """R26-C: the three prime-family generators, decrypt only."""
    c = [x for s in pages[:55] for x in s][:240]
    out = []
    for k in keys:
        gen, start, sign = k["gen"], int(k["start"]), int(k["sign"])
        if gen in ("prime", "prime_totient"):
            ps = primes_upto_index(start + 240)
        for_phi = None
        kk = []
        for i in range(len(c)):
            if gen == "prime":
                kk.append(ps[start + i] % N)
            elif gen == "prime_totient":
                kk.append((ps[start + i] - 1) % N)
            elif gen == "totient":
                kk.append(phi(start + 2 + i) % N)
            else:
                raise NotImplementedError(gen)
        dec = [(int(c[i]) + sign * kk[i]) % N for i in range(len(c))]
        out.append({"plain_idx": dec, "score": score(dec)})
    return out


def _apply(e_j, e_i, cj, kk, shift):
    return [(e_j * int(cj[t]) + e_i * int(kk[t]) + shift) % N for t in range(len(cj))]


def row_canon_as_key(keys, pages):
    canon = [x for s in pages for x in s]
    out = []
    for k in keys:
        cj = pages[int(k["ct_page"])]
        off = int(k["off"])
        kk = canon[off:off + len(cj)]
        rel, shift = k["rel"], int(k["shift"])
        if rel == "sub":
            e_j, e_i = 1, -1
        elif rel == "add":
            e_j, e_i = 1, 1
        else:
            e_j, e_i = -1, -1
        dec = _apply(e_j, e_i, cj, kk, shift)
        out.append({"plain_idx": dec, "score": score(dec)})
    return out


def row_page_pairs(keys, pages):
    out = []
    for k in keys:
        cj = pages[int(k["ct_page"])]
        ki = list(pages[int(k["key_page"])])
        if k["dir"] == "rev":
            ki = ki[::-1]
        off = int(k["off"])
        length = min(len(cj), len(ki) - off)
        cw, kw = cj[:length], ki[off:off + length]
        rel, shift = k["rel"], int(k["shift"])
        if rel == "sub":
            e_j, e_i = 1, -1
        elif rel == "add":
            e_j, e_i = 1, 1
        else:
            e_j, e_i = -1, -1
        dec = _apply(e_j, e_i, cw, kw, shift)
        out.append({"plain_idx": dec, "score": score(dec)})
    return out


def row_p49(keys, pages):
    c = list(pages[49])
    out = []
    for k in keys:
        w = c[::-1] if k["dir"] == "rev" else list(c)
        a, s = int(k["a"]), [int(x) for x in k["s"]]
        kk = len(s)
        dec = [(a * int(w[i]) + s[i % kk]) % N for i in range(len(w))]
        out.append({"plain_idx": dec, "score": score(dec)})
    return out


ROWS = {
    "R11-N1-NUMBER-CHANNEL": row_n1,
    "R11-N5-NUMBER-CHANNEL": row_n5,
    "R26-C-SEMANTIC-SEED-ZOO": row_r26,
    "R44-W2C2-CANON-AS-KEY": row_canon_as_key,
    "R44-W2C2-PAGE-PAIRS": row_page_pairs,
    "R44-W2C6-P49-CLASSICAL": row_p49,
}


def run(row_id, keys, ciphertext):
    fn = ROWS.get(row_id)
    if fn is None:
        raise NotImplementedError(row_id)
    return fn(keys, ciphertext)
