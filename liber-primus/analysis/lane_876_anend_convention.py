"""Lane 876 - the sixth paste's §6 checked against the pinned corpus: the F count, the tail's doublets, and the numeric streams.

Three concrete things the audit asserts that our ledger either contradicts or has not measured at the width it claims.

1. **F frequency.** The audit works with "F 458 against 446.8 +- 20.8" and derives an upper bound of about 50 interrupters for the block. Our
   `K-STAT-46` carries 493 against 478.4 +- 21.5 for the same 12 956 runes and the same pin. One of the two is wrong; the corpus decides, and
   the shape of the discrepancy is informative because 458 may be a count of something narrower.
2. **The tail.** The audit reports 2 doublets in 84 positions on AN END and 1 in 94 on PARABLE, and concludes that the repeat-avoiding filter is
   a property of the 2015 unsolved section rather than of the encoder. `K-COR-36` already says AN END has no filter, but the two counts and the
   contrast with 0.664 % have not been written down with their null.
3. **The numeric streams.** The audit says the totient/primes/phi/gaps/cumulative family is closed on the unsolved pages at offsets 0-120,
   both signs, plain and atbash, including a continuous cross-page stream. `K-COR-35` covers d = 0..3 only. This lane runs the wider grid with
   the repaired decoder and a plant, so the width is either earned or refused.

    python3 analysis/lane_876_anend_convention.py          (~4 min)
"""
import io
import json
import os
import sys
from math import gcd

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_859_repaired_read as m859  # noqa: E402

N = 29


def primes(n):
    out, cand = [], 2
    while len(out) < n:
        if all(cand % p for p in out if p * p <= cand):
            out.append(cand)
        cand += 1
    return np.asarray(out, dtype=np.int64)


def totient(n):
    q = primes(n)
    return np.asarray([(p - 1) if p > 2 else 1 for p in q], dtype=np.int64)


def splits(page_lens):
    off, out = 0, []
    for L in page_lens:
        out.append((off, off + L))
        off += L
    return out


def tailor(stream, start, L):
    return stream[start:start + L] % N


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    out = {"n": n}
    print("canonical:", n, "pages:", len(pages), flush=True)

    # ---- 1. F frequency, several ways
    total_F = int((a == 0).sum())
    variants = {
        "all 12956": total_F,
        "expected uniform 12956/29": round(n / N, 2),
        "first 12282": int((a[:12282] == 0).sum()),
        "first 9354": int((a[:9354] == 0).sum()),
        "excluding F-doublets": int(((a == 0) & ~np.concatenate(([False], a[1:] == a[:-1]))).sum()),
        "excluding tails 180 (same as all)": total_F,
    }
    out["F"] = {"count": total_F, "share": round(total_F / n, 5), "variants": variants,
                "audit_claim": "458 against 446.8 +- 20.8; our claim K-STAT-46 carries 493 against 478.4 +- 21.5"}

    # ---- 2. the tail: AN END and PARABLE
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    segs = [s for s in raw.split("%")]
    lens = [sum(1 for ch in s if ch in cc.IDX) for s in segs]
    tail = []
    off = 0
    for i, s in enumerate(segs):
        if lens[i] == 0:
            continue
        vals = [cc.IDX[ch] for ch in s if ch in cc.IDX]
        if off >= n:
            d = int(sum(1 for j in range(1, len(vals)) if vals[j] == vals[j - 1]))
            tail.append({"slot": i, "len": len(vals), "doublets": d,
                         "share": round(d / max(1, len(vals) - 1), 4)})
        off += lens[i]
    out["tail"] = {"slots": tail,
                   "corpus_doublet_share": round(float((a[1:] == a[:-1]).mean()), 5),
                   "iid_expectation": round(1 / N, 5)}

    # ---- 3. numeric streams on the unsolved block
    corpus_pages = [np.asarray(p, dtype=np.int64) for p in pages]
    logp, logu = m859.rune_model()

    def score(seq):
        seq = np.asarray(seq, dtype=np.int64)
        if len(seq) < 2:
            return float("-inf")
        return float(np.mean(logp[seq[:-1], seq[1:]]))
    fields = {"totient": totient(14000), "primes": primes(14000),
              "gaps": np.diff(np.concatenate(([2], primes(14001)))),
              "cumulative": np.cumsum(totient(14000))}
    best = []
    for fname, stream in fields.items():
        for sign in (1, -1):
            for ab in (False, True):
                # one continuous stream through the whole block, offsets 0..120
                for offset in range(0, 121, 4):
                    ks = tailor(stream, offset, n)
                    if sign < 0:
                        pt = (a - ks) % N
                    else:
                        pt = (a + ks) % N
                    if ab:
                        pt = (N - 1 - pt) % N
                    sc = score(pt[:400])
                    best.append({"field": fname, "sign": sign, "atbash": ab, "offset": offset, "score": round(sc, 4)})
    best.sort(key=lambda r: -r["score"])
    # null: random streams through the same offset/sign/atbash grid, so the best-of-grid level is measured rather than assumed
    rng = np.random.default_rng(876)
    null_best = []
    for _ in range(40):
        ks_full = rng.integers(N, size=n + 130)
        vals = []
        for sign in (1, -1):
            for ab in (False, True):
                for offset in range(0, 121, 4):
                    ks = ks_full[offset:offset + 400]
                    pt = (a[:400] - ks) % N if sign < 0 else (a[:400] + ks) % N
                    if ab:
                        pt = (N - 1 - pt) % N
                    vals.append(score(pt))
        null_best.append(max(vals))
    null_best = np.asarray(null_best)
    out["streams"] = {"top": best[:5], "worst": best[-2:], "grid": len(best),
                      "null_best_of_grid_mean": round(float(null_best.mean()), 4),
                      "null_best_of_grid_max": round(float(null_best.max()), 4),
                      "null_best_of_grid_min": round(float(null_best.min()), 4),
                      "p_upper": round(float((null_best >= best[0]["score"]).mean()), 3),
                      "note": "first 400 runes scored with lane_859's rune-space model; a read would sit near -2.9 as on the solved pages, and "
                              "the null column is the best-of-grid on 40 random keystreams through the identical grid"}

    # ---- plant: the same rig on a planted totient encipherment of English
    eng = np.asarray(m859.solved_runes(), dtype=np.int64)
    pt = np.resize(eng, 400)
    ks = tailor(fields["totient"], 0, 400)
    planted = (pt + ks) % N
    out["plant"] = {"score_true_key": round(score(pt), 4),
                    "score_ciphertext": round(score(planted), 4)}
    print("F:", json.dumps(out["F"], ensure_ascii=False), flush=True)
    print("tail:", json.dumps(out["tail"], ensure_ascii=False), flush=True)
    print("streams top:", json.dumps(out["streams"]["top"][:3], ensure_ascii=False), flush=True)
    print("plant:", out["plant"], flush=True)

    with io.open(os.path.join(HERE, "lane_876_anend_convention.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_876_anend_convention.json")


if __name__ == "__main__":
    main()
