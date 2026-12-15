"""Lane 871 - region-scale marginal scan: is any 1000-3000 rune stretch written in a different alphabet?

A page is 240 runes, which is thin for a monogram test: 28 degrees of freedom on about eight counts each. If the book is assembled from pieces, the
pieces are more likely several pages long than exactly one page, so this lane repeats lane 870's test at 1 000, 2 000 and 3 000 runes with a stride of
a quarter length, and takes the maximum over all positions of each scale. The null is a filtered-iid corpus of the book's own length, segmented the
same way, and the reported number is the p-value of the *maximum*, which already pays for the number of windows scanned.

    python3 analysis/lane_871_region_alphabet.py          (~1 min)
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
import corpus_canonical as cc  # noqa: E402
import lane_865_long_lag_coverage as m865  # noqa: E402

N = 29
DRAWS = 400
LENGTHS = (1000, 2000, 3000)


def chi2_of(seg, ref):
    c = np.bincount(np.asarray(seg, dtype=np.int64), minlength=N).astype(float)
    e = ref * c.sum()
    keep = e >= 1.0
    return float((((c - e) ** 2) / np.where(keep, e, 1.0))[keep].sum())


def scan(a, ref, L):
    stride = max(1, L // 4)
    starts = list(range(0, len(a) - L + 1, stride))
    vals = [(s, chi2_of(a[s:s + L], ref)) for s in starts]
    best = max(vals, key=lambda x: x[1])
    return {"L": L, "windows": len(starts), "max_chi2": round(best[1], 1), "at": int(best[0]),
            "mean_chi2": round(float(np.mean([v for _, v in vals])), 1)}


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    ref = np.bincount(a, minlength=N).astype(float)
    ref /= ref.sum()
    out = {"n": len(a), "draws": DRAWS}
    rng = np.random.default_rng(871)
    sims = [m865.filtered_iid(len(a), rng) for _ in range(DRAWS)]
    for L in LENGTHS:
        obs = scan(a, ref, L)
        null_max = np.asarray([scan(s, ref, L)["max_chi2"] for s in sims])
        null_mean = np.asarray([scan(s, ref, L)["mean_chi2"] for s in sims])
        obs["null_max_mean"] = round(float(null_max.mean()), 1)
        obs["null_max_p95"] = round(float(np.percentile(null_max, 95)), 1)
        obs["p_upper"] = round(float((null_max >= obs["max_chi2"]).mean()), 3)
        obs["null_window_mean"] = round(float(null_mean.mean()), 1)
        obs["window_mean_z"] = round(float((obs["mean_chi2"] - null_mean.mean()) / (null_mean.std(ddof=1) + 1e-9)), 2)
        out[str(L)] = obs
        print(json.dumps(obs, ensure_ascii=False), flush=True)

    with io.open(os.path.join(HERE, "lane_871_region_alphabet.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_871_region_alphabet.json")


if __name__ == "__main__":
    main()
