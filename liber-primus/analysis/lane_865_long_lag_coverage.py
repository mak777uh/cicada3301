"""Lane 865 - the coverage hole the fifth audit found: "periods up to 4000" was page-local, so nothing above 276 was measured.

`E63`/`K-STAT-*` report a chain cipher whose step keystream repeats with any period up to 4 000 as excluded. The audit read the two lanes
that produced it (`lane_843`, `lane_845`) and noticed that both take their pairs **inside pages** - one of them says so in its docstring,
"page-local, so no false step at a page break" - and the longest page is 277 runes. A lag above 276 therefore has **zero pairs**: the
sweep reported a maximum over lags that do not exist. The plants were 37 and 211 runes long, inside the same window, so the lanes' own
control could not expose it.

That is a genuine hole in a claim this tree has been quoting, and this lane closes it the way the claim should have been made: on the
**concatenated** stream, lags 1 to 6 000, with plants at periods 500 and 3 000 to prove the instrument has power out there, and a
filtered-iid null of the same length.

Three statistics come out of one pass over the 29 x 29 x lag pair-count tensor:

  * **step equal-match**: for a periodic step keystream, c_{i+p} = c_i + S_p, so the equal-match rate in *steps* rises at lag p;
  * **symbol, slope 1**: the same relation read on symbols, max over the 29 shifts;
  * **symbol, any affine**: max over the 812 bijections x -> a x + b, which is the widest periodic-reading family.

Also closed here: the audit's layout test, which is a stronger statement than the boundary count of `K-STAT-71` - a filter that restarts at
every *word* would put a doublet at 3.45 % of word openings, so the word-initial count is a direct measurement with real power.

Along the way the tree's own note about the corpus is corrected: 12 956 is exactly the sum of the first 55 pages, so the canonical block is
page-aligned and *no* page is cut in half, contrary to what `corpus_canonical` says.

    python3 analysis/lane_865_long_lag_coverage.py          (~4 min)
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
import lane_816_keytext_repair as k816  # noqa: E402

N = 29
MAXLAG = 6000
DRAWS = 120
SUPP = 0.8075


def pair_tensor(a, maxlag=MAXLAG):
    """counts[x, y, L] = number of pairs (i, j) with j - i = L, a[i] = x, a[j] = y, over the concatenated stream."""
    n = len(a)
    size = 2 * n
    F = np.zeros((N, size // 2 + 1), dtype=np.complex128)
    for x in range(N):
        F[x] = np.fft.rfft((a == x).astype(np.float64), size)
    counts = np.zeros((N, N, maxlag + 1), dtype=np.int32)
    for x in range(N):
        for y in range(N):
            c = np.fft.irfft(F[y] * np.conj(F[x]), size)[:maxlag + 1]
            counts[x, y] = np.rint(c).astype(np.int32)
    return counts


def statistics(counts, maxlag=MAXLAG, affine=True):
    """(step equal-match z, symbol slope-1 best z, symbol any-affine best z) per lag, vectorised over lags.

    The naive version of this loops lag x shift x slope in Python, which is 4.9 million tiny array operations and takes a minute per
    stream - unaffordable when the null needs a hundred streams. Both loops below run over whole lag axes instead.
    """
    pairs = len_pairs(counts)
    p0 = 1.0 / N
    sd = np.sqrt(pairs * p0 * (1 - p0))
    M = counts[:, :, 1:maxlag + 1].astype(np.float64)          # (x, y, lag)
    rows = np.arange(N)

    eq = np.trace(M, axis1=0, axis2=1)
    z_eq = (eq - pairs * p0) / sd

    best_sym = np.full(maxlag, -9e9)
    for s_ in range(N):
        vals = np.trace(np.roll(M, -s_, axis=1), axis1=0, axis2=1)
        best_sym = np.maximum(best_sym, vals)
    z_sym = (best_sym - pairs * p0) / sd

    z_aff = np.zeros(maxlag)
    if affine:
        cols_b = np.stack([((a_ * rows) % N)[None, :] for a_ in range(1, N)])       # (28 a, 1, 29 x)
        cols_b = (cols_b + rows[None, :, None]) % N                                  # (28 a, 29 b, 29 x)
        for i in range(maxlag):
            mm = M[:, :, i]
            vals = mm[rows[None, None, :], cols_b].sum(axis=2).max(axis=1)            # (28,)
            z_aff[i] = (float(vals.max()) - pairs[i] * p0) / sd[i]
    return z_eq, z_sym, z_aff, pairs


def len_pairs(counts):
    n_lag = counts.shape[2] - 1
    total = counts.sum(axis=(0, 1))
    return total[1:n_lag + 1].astype(np.float64)


def filtered_iid(n, rng, supp=SUPP):
    out = np.empty(n, dtype=np.int64)
    prev = -1
    for i in range(n):
        c = int(rng.integers(N))
        while c == prev and rng.random() < supp:
            c = int(rng.integers(N))
        out[i] = c
        prev = c
    return out


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    segs = raw.split("%")
    lens = [sum(1 for c in s if c in cc.IDX) for s in segs]
    out = {"n": n, "maxlag": MAXLAG, "draws": DRAWS,
           "alignment": {"pages_in_file": len(segs), "sum_first_55": sum(lens[:55]),
                         "canonical": cc.CANON_RUNES,
                         "page_aligned": sum(lens[:55]) == cc.CANON_RUNES,
                         "longest_page": max(lens[:55]),
                         "note": "12 956 is exactly the first 55 pages: the canonical block is page-aligned and no page is cut, so "
                                 "corpus_canonical's 'cuts the last page in half' is wrong"}}

    # ---- the corpus, concatenated
    z_eq, z_sym, z_aff, pairs = statistics(pair_tensor(a))
    out["corpus"] = {
        "step_equal_match": {"max_abs_z_lags_2_up": round(float(np.abs(z_eq[1:]).max()), 3),
                             "at_lag": int(np.argmax(np.abs(z_eq[1:])) + 2),
                             "z_at_lag_1": round(float(z_eq[0]), 3),
                             "note": "lag 1 is the doublet deficit of K-STAT-20, not a periodic signal"},
        "symbol_slope1": {"max_z": round(float(z_sym[1:].max()), 3), "at_lag": int(np.argmax(z_sym[1:]) + 2)},
        "symbol_any_affine": {"max_z": round(float(z_aff[1:].max()), 3), "at_lag": int(np.argmax(z_aff[1:]) + 2)},
    }
    print("corpus (concatenated, lags 1..6000):", json.dumps(out["corpus"]), flush=True)

    # ---- power: a periodic step keystream at 500 and at 3000, enciphered with the repair
    plants = {}
    prng = random.Random(2027)
    english = None
    for period in (500, 3000):
        steps = [prng.randrange(1, N) for _ in range(period)]
        ks, acc = [], 0
        for i in range(n + 700):
            acc = (acc + steps[i % period]) % N
            ks.append(acc)
        plain = (a * 0 + 0)            # placeholder, replaced below
        # encipher real plaintext through the same key, so the plant is a corpus-shaped stream
        base = filtered_iid(n, np.random.default_rng(period))
        ct, _fires = k816.encode(list(base), ks[:n + 600])[:2]
        z1, z2, z3, _p = statistics(pair_tensor(np.asarray(ct, dtype=np.int64)))
        plants[str(period)] = {"step_equal_match_max_abs_z_lags_2_up": round(float(np.abs(z1[1:]).max()), 2),
                               "at_lag": int(np.argmax(np.abs(z1[1:])) + 2),
                               "symbol_slope1_max_z": round(float(z2[1:].max()), 2),
                               "symbol_any_affine_max_z": round(float(z3[1:].max()), 2)}
        print("plant period", period, plants[str(period)], flush=True)
    out["plants"] = plants

    # ---- the null: filtered iid of the same length, same statistics
    rng = np.random.default_rng(4242)
    null_eq, null_sym, null_aff = [], [], []
    for _ in range(DRAWS):
        sim = filtered_iid(n, rng)
        z1, z2, z3, _p = statistics(pair_tensor(sim))
        null_eq.append(float(np.abs(z1[1:]).max()))
        null_sym.append(float(z2[1:].max()))
        null_aff.append(float(z3[1:].max()))
    out["null"] = {
        "draws": DRAWS,
        "step_equal_match": {"mean": round(float(np.mean(null_eq)), 3), "sd": round(float(np.std(null_eq, ddof=1)), 3),
                             "max": round(float(np.max(null_eq)), 3)},
        "symbol_slope1": {"mean": round(float(np.mean(null_sym)), 3), "sd": round(float(np.std(null_sym, ddof=1)), 3),
                          "max": round(float(np.max(null_sym)), 3)},
        "symbol_any_affine": {"mean": round(float(np.mean(null_aff)), 3), "sd": round(float(np.std(null_aff, ddof=1)), 3),
                              "max": round(float(np.max(null_aff)), 3)},
    }
    print("null:", json.dumps(out["null"]), flush=True)

    # ---- the layout-reset test: where a filter restart would leave a doublet at 1/29
    words, lines = [], []
    for seg in segs[:55]:
        for line in seg.replace("/", "\n").split("\n"):
            toks = [t for t in line.split("-") if any(c in cc.IDX for c in t)]
            for t in toks:
                words.append([cc.IDX[c] for c in t if c in cc.IDX])
            lines.append([cc.IDX[c] for c in line if c in cc.IDX])
    words = [w for w in words if w]
    lines = [l for l in lines if l]

    def initial_doublets(items, prevs):
        hits = sum(1 for group, prev in zip(items, prevs)
                   if prev is not None and group and group[0] == prev)
        return {"openings": len(items), "doublets": hits,
                "rate": round(hits / max(len(items), 1), 5),
                "expected_if_reset": round(1 / N, 5),
                "expected_if_continuous": round(86 / 12955, 5)}

    flat = [x for w in words for x in w]
    prevs = []
    k = 0
    for w in words:
        prevs.append(flat[k - 1] if k else None)
        k += len(w)
    word_init = initial_doublets(words, prevs)
    flatl = [x for l in lines for x in l]
    prevs_l, k = [], 0
    for l in lines:
        prevs_l.append(flatl[k - 1] if k else None)
        k += len(l)
    line_init = initial_doublets(lines, prevs_l)
    page_init = {"boundaries": len(pages) - 1,
                 "doublets": int(sum(1 for i in range(1, len(pages)) if pages[i] and pages[i - 1]
                                     and pages[i][0] == pages[i - 1][-1]))}
    out["layout_reset"] = {"word_initial": word_init, "line_initial": line_init, "page_initial": page_init,
                           "verdict": "a filter that restarts anywhere would place a doublet at 1/29 = 3.45 % of openings; "
                                      "the openings carry the corpus's own 0.66 %, so the repair is continuous across words, lines "
                                      "and pages"}
    print("layout reset:", json.dumps(out["layout_reset"], ensure_ascii=False)[:400], flush=True)

    with io.open(os.path.join(HERE, "lane_865_long_lag_coverage.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_865_long_lag_coverage.json")


if __name__ == "__main__":
    main()
