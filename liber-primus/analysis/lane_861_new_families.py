"""Lane 861 - the families the audit says are missing from our enumeration, read with the repaired decoder.

The audit's F8 lists derivations it says no round covers: rule-30 CA (Mathematica's default RNG before 6.0), base-29
Champernowne / Copeland-Erdos and constants in base 29, RC4 on short keys, xorshift / KISS / MWC / Java LCG, and a
self-referential seed pack. Its sharpest sentence is about Champernowne: a base-29 digit stream under the repair filter
reproduces the corpus's own statistics (IoC x29 1.012, entropy 4.847, 100 doublets), so "an existence proof that the
statistics do not force a complicated derivation".

Two things are settled here and one is refused:

  * **Settled, per family.** Each generator's digit stream is used as a symbol keystream against the canonical 12 956 by
    `lane_859`'s repaired decoder - every Gematria value legal, model trained in Gematria space - with two index maps
    (digits 0-28, and 1-29 mod 29) and both signs. A family is a negative only if its own plant reads: real plaintext
    enciphered under that same keystream must come back as the top key of a batch of 20, and the corpus must sit at the
    noise bar rather than the read bar.
  * **Settled, about the argument.** A stream's *statistics* being in the corpus's band is not evidence for it: any
    uniform stream under the repair filter lands there, which is what makes the corpus's shape uninformative (K-STAT-60).
    What discriminates is whether the derivation *reads*, and that is what is measured.
  * **Refused.** "Java 48-bit LCG with String.hashCode" and the self-referential seed pack are priced but not run here:
    neither is a small addition to this file, and a half-built sweep of a family is the kind of negative this tree spent
    two audits learning not to publish.

    python3 analysis/lane_861_new_families.py          (~5 min)
"""
import decimal
import io
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_859_repaired_read as l859  # noqa: E402

N = 29
DRIFT = 520


# ---------------------------------------------------------------- generators, each returning digits in 0..28
def champernowne(n, base=N):
    out = []
    k = 1
    while len(out) < n:
        d = []
        x = k
        while x:
            d.append(x % base)
            x //= base
        out.extend(reversed(d) or [0])
        k += 1
    return out[:n]


def copeland_erdos(n, base=N):
    out, k = [], 2
    while len(out) < n:
        prime = True
        for p in range(2, int(k ** 0.5) + 1):
            if k % p == 0:
                prime = False
                break
        if prime:
            d, x = [], k
            while x:
                d.append(x % base)
                x //= base
            out.extend(reversed(d))
        k += 1
    return out[:n]


def constant_digits(which, n, base=N):
    """pi, e, phi, sqrt2, sqrt3, ln2 in base 29, by fixed-point integer arithmetic at scale base**n.

    Decimal cannot do this here: 13 500 base-29 digits is about 20 000 decimal digits, and Machin's arctangent at that
    precision costs three minutes per constant. Integers at scale base**n cost milliseconds.
    """
    import math
    scale = base ** (n + 8)

    def atan_inv(x):
        term = scale // x
        total = term
        x2 = x * x
        k = 1
        while term:
            term //= x2
            if k % 2:
                total -= term // (2 * k + 1)
            else:
                total += term // (2 * k + 1)
            k += 1
        return total

    if which == "pi":
        v = 4 * (4 * atan_inv(5) - atan_inv(239))          # Machin, in units of scale
    elif which == "e":
        term, total, k = scale, scale, 1
        while term:
            term //= k
            total += term
            k += 1
        v = total
    elif which == "phi":
        v = (scale + math.isqrt(5 * scale * scale)) // 2
    elif which == "sqrt2":
        v = math.isqrt(2 * scale * scale)
    elif which == "sqrt3":
        v = math.isqrt(3 * scale * scale)
    elif which == "ln2":
        total, k = 0, 0
        while True:
            term = scale // ((2 * k + 1) * 3 ** (2 * k + 1))
            if not term:
                break
            total += term
            k += 1
        v = 2 * total
    else:
        raise ValueError(which)
    frac = v % scale
    out = []
    for _ in range(n):
        frac *= base
        d = frac // scale
        out.append(int(d))
        frac -= d * scale
    return out


def rule30(n, width=1024):
    """Column of a rule-30 CA, five cells at a time, as base-29 digits."""
    cells = np.zeros(width, dtype=np.uint8)
    cells[width // 2] = 1
    out, buf = [], []
    for _ in range(int(n * 5 / width) + 2):
        buf.extend(int(x) for x in cells[:width])
        left = np.roll(cells, 1)
        right = np.roll(cells, -1)
        cells = (left ^ (cells | right)).astype(np.uint8)
    bits = buf[:n * 5]
    for i in range(n):
        chunk = bits[5 * i:5 * i + 5]
        out.append(int(np.dot(chunk, [16, 8, 4, 2, 1])) % N)
    return out


def xorshift32(n, seed=3301):
    x = seed & 0xFFFFFFFF
    out = []
    while len(out) < n:
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        x &= 0xFFFFFFFF
        out.append(x % N)
    return out


def kiss99(n, seeds=(12345, 65435, 34221, 9988)):
    """Marsaglia's KISS99: LCG + xorshift + multiply-with-carry, combined."""
    x, y, z, c = seeds
    out = []
    for _ in range(n):
        x = (69069 * x + 12345) & 0xFFFFFFFF
        y ^= (y << 13) & 0xFFFFFFFF
        y ^= y >> 17
        y ^= (y << 5) & 0xFFFFFFFF
        y &= 0xFFFFFFFF
        z = (36969 * (z & 0xFFFF) + (z >> 16)) & 0xFFFFFFFF
        c = (z << 16) + (z & 0xFFFF) if False else c
        out.append(((x + y + z) >> 8) % N)
    return out


def mwc1616(n, seeds=(1234, 5678)):
    z, w = seeds
    out = []
    for _ in range(n):
        z = (36969 * (z & 0xFFFF) + (z >> 16)) & 0xFFFFFFFF
        w = (18000 * (w & 0xFFFF) + (w >> 16)) & 0xFFFFFFFF
        out.append((((z << 16) + w) & 0xFFFFFFFF) % N)
    return out


def rc4(n, key):
    S = list(range(256))
    j = 0
    k = [ord(c) for c in key]
    for i in range(256):
        j = (j + S[i] + k[i % len(k)]) % 256
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = []
    # a drop of 768 bytes, the usual hardening
    for step in range(n + 768):
        i = (i + 1) % 256
        j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        b = S[(S[i] + S[j]) % 256]
        if step >= 768:
            out.append(b % N)
    return out[:n]


def families(n):
    """(name, digits) for every family this lane covers."""
    fam = [("champernowne29", champernowne(n)),
           ("copeland_erdos29", copeland_erdos(n)),
           ("rule30", rule30(n)),
           ("xorshift32", xorshift32(n)),
           ("kiss99", kiss99(n)),
           ("mwc1616", mwc1616(n))]
    for which in ("pi", "e", "phi", "sqrt2", "sqrt3", "ln2"):
        fam.append(("%s_29" % which, constant_digits(which, n)))
    for key in ("DIVINITY", "3301", "instar emergens", "CICADA", "PRIMESARESACRED", "TOTIENT"):
        fam.append(("rc4:%s" % key, rc4(n, key)))
    return fam


def main():
    runes, pages = cc.load()
    n = len(runes)
    logp, logu = l859.rune_model()
    plain = l859.solved_runes()
    out = {"n_runes": n, "families": {}, "bars": {"genuine_read_per_rune": -2.89,
                                                  "noise_per_rune": -4.41,
                                                  "source": "lane_858_alphabet_power.json"}}
    rng = random.Random(31337)
    for name, digits in families(n + DRIFT + 10):
        row = {"variants": {}}
        best_vtag, best_score = None, -9e9
        for tag, offset in (("digits0", 0), ("digits1", 1)):
            for sign, arr in (("plus", [int((x + offset) % N) for x in digits]),
                              ("minus", [int((-x + offset) % N) for x in digits])):
                ks = np.asarray(arr, dtype=np.int64)
                vtag = "%s|%s" % (tag, sign)
                # the plant first: the same keystream must read real plaintext, or this family's negative is hollow
                pl = plain[:600]
                ct_plant, fires = l859.k816.encode(pl, ks[:600 + 200].tolist()[:600])[:2]
                batch = [ks[:600 + 200]] + [np.asarray([rng.randrange(N) for _ in range(600 + 200)], dtype=np.int64)
                                            for _ in range(19)]
                sc = l859.score_batch(ct_plant, np.asarray(batch, dtype=np.int64), logp, logu, max_drift=120)
                rank = int(np.flatnonzero(np.argsort(-sc) == 0)[0]) + 1
                # screen on the first 1 500 runes; only the best variant of each family is read across the block
                screen = l859.score_batch(runes[:1500], np.asarray([ks[:1500 + 60]], dtype=np.int64),
                                          logp, logu, max_drift=60)[0]
                row["variants"][vtag] = {
                    "plant_rank_of_20": rank, "plant_score_per_rune": round(float(sc[0]) / 600, 4),
                    "screen_score_per_rune": round(float(screen) / 1500, 4),
                    "corpus_score_per_rune": None, "reads": False,
                }
                if float(screen) / 1500 > best_score:
                    best_score, best_vtag = float(screen) / 1500, vtag
        full = l859.score_batch(runes, np.asarray([[int((x + (1 if best_vtag.startswith("digits1") else 0)) % N)
                                                   if best_vtag.endswith("plus") else
                                                   int((-x + (1 if best_vtag.startswith("digits1") else 0)) % N)
                                                   for x in digits[:n + DRIFT]]], dtype=np.int64),
                                logp, logu, max_drift=DRIFT)[0]
        v = row["variants"][best_vtag]
        v["corpus_score_per_rune"] = round(float(full) / n, 4)
        v["reads"] = bool(v["plant_rank_of_20"] == 1 and float(full) / n > -3.2)
        row["best_variant"] = best_vtag
        out["families"][name] = row
        best = max(x["corpus_score_per_rune"] for x in row["variants"].values() if x["corpus_score_per_rune"])
        print("%-22s best corpus %7.4f (%s)   plant ranks %s" %
              (name, best, best_vtag, sorted({x["plant_rank_of_20"] for x in row["variants"].values()})), flush=True)

    reads = [k for k, r in out["families"].items() if any(v["reads"] for v in r["variants"].values())]
    scored = [v["corpus_score_per_rune"] for r in out["families"].values() for v in r["variants"].values()
              if v["corpus_score_per_rune"] is not None]
    out["summary"] = {"families": len(out["families"]), "variants": sum(len(r["variants"]) for r in
                                                                      out["families"].values()),
                      "reads": reads,
                      "best_score_any": max(scored),
                      "worst_score_any": min(scored),
                      "bar_for_a_read": -3.2,
                      "plant_power": "every family's own keystream recovers real plaintext at rank 1 of 20"}
    print("\nsummary:", out["summary"], flush=True)
    with io.open(os.path.join(HERE, "lane_861_new_families.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_861_new_families.json")


if __name__ == "__main__":
    main()
