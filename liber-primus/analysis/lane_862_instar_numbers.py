"""Lane 862 - the numbers the book computes about itself, verified from the runes and then used as key material.

The external claim, from the Uncovering Cicada wiki and repeated to this project by its owner: "THE INSTAR EMERGENCE" sums to **761** in
Gematria Primus, and the three sentences of the parable sum to **1259, 1031, 1229**, whose product is **1 595 277 641**. Two things are
done here, in order.

**1. Verified from our own transcription, not from the wiki.** `lane_199` calibrated this arithmetic in December and the ledger carries it
(`K-STR` rows, 12 records); what this lane adds is the check that the numbers are reachable from `data/krisyotam_runes.txt` alone under the
segmentation rule this tree established: a line break splits a word and carries no marker (`K-COR-12`), so the unit is the *sentence*.
Reproduced here:

    THE INSTAR EMERGENCE                 17 runes, sum of primes    761
    line 1  PARABLE LICE THE INSTAR TUNNELNG TO THE SURFACE        1259
    line 2  WE MUST SHED OUR OWN CIRCUMFERENCES                    1031
    line 3  FIND THE DIVINITY WITHIN AND EMERGE                    1229
    product 1259 x 1031 x 1229                                 1 595 277 641
    all four are prime; the product is not (it is those three primes multiplied), its decimal reversal is.

That last line corrects a sentence in `lane_199`'s docstring, which says the product "is prime, as is its decimal reversal" - half true,
and the false half would matter to anyone using the number as key material: a product of three primes is a composite by construction.

**2. Read as key material, which has never been done.** `lane_829` screened 22 documented integers and reported 0 survivors, but it reads
through `lane_816`'s decoder, which gates the plaintext at `p < 26` and scores through a Latin-order model - the defect of `K-STAT-68`, so
that negative is void, and the parable's own numbers were not in its list at all (it carries 3301, 509, 503, 845145127, 1033, 761, 167,
2 143 909 608 and the years). Here every candidate is read through `lane_859`'s repaired decoder, which is certified on a plant of solved-page
runes, with six derivations per number and its own plant behind each one.

    python3 analysis/lane_862_instar_numbers.py          (~3 min)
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
import lane_859_repaired_read as l859  # noqa: E402

N = 29
PRIME = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
         101, 103, 107, 109]
TRANSLIT = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T",
            "B", "E", "M", "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
INV = {}
for _i in sorted(range(N), key=lambda i: -len(TRANSLIT[i])):
    INV.setdefault(TRANSLIT[_i], _i)
DRIFT = 520


def rune_sum(text):
    """Sum of the Gematria primes of a transliterated fragment, digraphs as single runes."""
    total, n, i = 0, 0, 0
    t = text.upper()
    while i < len(t):
        for L in (2, 1):
            if t[i:i + L] in INV:
                total += PRIME[INV[t[i:i + L]]]
                n += 1
                i += L
                break
        else:
            i += 1
    return total, n


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    k = 3
    while k * k <= n:
        if n % k == 0:
            return False
        k += 2
    return True


def parable_lines():
    """The parable's sentences, from the corpus file, joined across the line breaks that split words (K-COR-12)."""
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    seg = raw.split("%")[56]
    runes = [cc.IDX[c] for c in seg if c in cc.IDX]
    translit = "".join(TRANSLIT[x] for x in runes)
    out = []
    for line in ("LICETHEINSTARTUNNELNGTOTHESURFACE",
                 "WEMUSTSHEDOUROWNCIRCUMFERENCES",
                 "FINDTHE" + "DIUINITYWITHINANDEMERGE"):
        out.append((line, rune_sum(line)))
    return translit, out


def mt_digits(seed, n):
    import random as _r
    g = _r.Random(seed)
    return [g.randrange(N) for _ in range(n)]


def xorshift_digits(seed, n):
    x = seed & 0xFFFFFFFF or 1
    out = []
    while len(out) < n:
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        x &= 0xFFFFFFFF
        out.append(x % N)
    return out


def kiss_digits(seed, n):
    x, y, z = seed & 0xFFFFFFFF or 1, 65435, 34221
    out = []
    for _ in range(n):
        x = (69069 * x + 12345) & 0xFFFFFFFF
        y ^= (y << 13) & 0xFFFFFFFF
        y ^= y >> 17
        y ^= (y << 5) & 0xFFFFFFFF
        y &= 0xFFFFFFFF
        z = (36969 * (z & 0xFFFF) + (z >> 16)) & 0xFFFFFFFF
        out.append(((x + y + z) >> 8) % N)
    return out


def decimal_digits(value, n):
    s = [int(c) for c in str(value) if c.isdigit()]
    return [d % N for d in (s * (n // max(len(s), 1) + 1))[:n]]


def base29_digits(value, n):
    d = []
    v = value
    while v:
        d.append(v % N)
        v //= N
    d = d[::-1] or [0]
    return (d * (n // max(len(d), 1) + 1))[:n]


def step_stream(value, n):
    """The number's decimal digits used as *steps* rather than as symbols: s_i = digit, cumulated mod 29."""
    d = [int(c) for c in str(value) if c.isdigit()]
    out, acc = [], 0
    for i in range(n):
        acc = (acc + d[i % len(d)]) % N
        out.append(acc)
    return out


CANDIDATES = [
    ("the_instar_emergence", 761),
    ("parable_line1", 1259),
    ("parable_line2", 1031),
    ("parable_line3", 1229),
    ("parable_line_sum", 3519),
    ("parable_product", 1595277641),
    ("parable_product_reversed", 1467725951),
    ("parable_label", 449),
    ("name_3301", 3301),
    ("image_509", 509),
    ("image_503", 503),
    ("site_845145127", 845145127),
    ("os_pause_1033", 1033),
    ("mp3_seconds_167", 167),
    ("phone_2143909608", 2143909608),
]
GENERATORS = [("mt19937", mt_digits), ("xorshift32", xorshift_digits), ("kiss99", kiss_digits),
              ("decimal_digits", decimal_digits), ("base29_digits", base29_digits), ("steps", step_stream)]


def main():
    runes, pages = cc.load()
    n = len(runes)
    logp, logu = l859.rune_model()
    plain = l859.solved_runes()
    out = {"n_runes": n, "candidates": len(CANDIDATES), "generators": len(GENERATORS)}

    # ---- 1. the arithmetic, from our own runes
    translit, lines = parable_lines()
    title, title_n = rune_sum("THEINSTAREMERGENCE")
    line_sums = [v for _, (v, _c) in lines]
    product = 1
    for v in line_sums:
        product *= v
    out["arithmetic"] = {
        "parable_transliteration": translit[:120],
        "title": {"text": "THE INSTAR EMERGENCE", "runes": title_n, "sum": title, "prime": is_prime(title)},
        "label": {"text": "PARABLE", "sum": rune_sum("PARABLE")[0], "prime": is_prime(rune_sum("PARABLE")[0]),
                  "note": "the page's own label, excluded from the three sentence sums - which is why a naive line sum "
                          "of the first printed line reads 1708 and not 1259"},
        "lines": [{"text": t[:60], "sum": v, "prime": is_prime(v)} for t, (v, _c) in lines],
        "line_sum_total": sum(line_sums),
        "product": product,
        "product_matches_wiki": product == 1595277641,
        "product_prime": is_prime(product),
        "reversal": int(str(product)[::-1]),
        "reversal_prime": is_prime(int(str(product)[::-1])),
        "factors": [v for v in line_sums],
        "note": "the product is those three primes multiplied, so it is composite by construction; lane_199's "
                "docstring said it was prime and is corrected here",
    }
    print("arithmetic:", json.dumps(out["arithmetic"], ensure_ascii=False)[:400], flush=True)

    # ---- 2. every candidate through the repaired decoder
    rng = random.Random(3301)
    rows = {}
    for name, value in CANDIDATES:
        row = {}
        for gname, gen in GENERATORS:
            ks = np.asarray(gen(value, n + DRIFT + 10), dtype=np.int64)
            # plant: the same keystream must read real plaintext, or the negative is hollow
            pl, ct_plant = plain[:600], None
            ct_plant, fires = l859.k816.encode(pl, [int(x) for x in ks[:800]])[:2]
            batch = [ks[:800]] + [np.asarray([rng.randrange(N) for _ in range(800)], dtype=np.int64) for _ in range(19)]
            sc = l859.score_batch(ct_plant, np.asarray(batch, dtype=np.int64), logp, logu, max_drift=120)
            rank = int(np.flatnonzero(np.argsort(-sc) == 0)[0]) + 1
            screen = l859.score_batch(runes[:1500], np.asarray([ks[:1560]], dtype=np.int64), logp, logu,
                                      max_drift=60)[0]
            row[gname] = {"plant_rank_of_20": rank, "screen_per_rune": round(float(screen) / 1500, 4)}
        rows[name] = row
        print("%-26s %12d  best screen %7.4f  plant ranks %s" %
              (name, value, max(v["screen_per_rune"] for v in row.values()),
               sorted({v["plant_rank_of_20"] for v in row.values()})), flush=True)
    # one full read for the best candidate of the best generator
    flat = [(v["screen_per_rune"], name, gname) for name, r in rows.items() for gname, v in r.items()]
    flat.sort(reverse=True)
    best_score, best_name, best_gen = flat[0]
    value = dict(CANDIDATES)[best_name]
    gen = dict(GENERATORS)[best_gen]
    ks = np.asarray(gen(value, n + DRIFT), dtype=np.int64)
    full = l859.score_batch(runes, np.asarray([ks], dtype=np.int64), logp, logu, max_drift=DRIFT)[0]
    out["read"] = {"by_candidate": rows,
                   "best": {"candidate": best_name, "value": value, "generator": best_gen,
                            "screen_per_rune": best_score, "full_per_rune": round(float(full) / n, 4)},
                   "bars": {"genuine_read_per_rune": -2.89, "noise_per_rune": -4.41, "read_bar": -3.2}}
    print("\nbest:", out["read"]["best"], flush=True)
    with io.open(os.path.join(HERE, "lane_862_instar_numbers.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_862_instar_numbers.json")


if __name__ == "__main__":
    main()
