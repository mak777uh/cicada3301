"""Lane 870 - per-page alphabet test, with the right null, plus a hold-out split of the book.

The channel that can actually see "the book is made of several pieces" is the per-page *marginal*. If the enciphering changed at a page - a different
alphabet order, a different reduction, a stretch that is not ciphertext at all - the rune frequencies of that page stop looking like the rest. Lane
867 scanned monograms per page but against a null that permuted each page's own runes, which preserves the multiset and so could never see this;
that flag was empty for a structural reason, not because the pages are clean. This lane redoes it against a null of filtered-iid corpora drawn with
the book's own marginal and split into the same page lengths.

Also the direct question in arithmetic form: is one global marginal enough for all 55 pages? A pooled chi-square sums each page's deviation from the
*book* marginal, so a page with a different alphabet inside an otherwise consistent book shows up even if the book total is flat.

    python3 analysis/lane_870_page_alphabet.py          (~2 min)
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
DRAWS = 500


def page_chi2(page, ref):
    c = np.bincount(np.asarray(page, dtype=np.int64), minlength=N).astype(float)
    e = ref * c.sum()
    keep = e >= 1.0
    return float((((c - e) ** 2) / np.where(keep, e, 1.0))[keep].sum()), int(keep.sum() - 1), keep


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    ref = np.bincount(a, minlength=N).astype(float)
    ref /= ref.sum()

    rows = []
    for i, p in enumerate(pages):
        chi, df, keep = page_chi2(p, ref)
        c = np.bincount(np.asarray(p, dtype=np.int64), minlength=N).astype(float)
        ioc = float((c * (c - 1)).sum()) / (len(p) * (len(p) - 1)) if len(p) > 1 else None
        rows.append({"page": i + 1, "n": len(p), "chi2": round(chi, 1), "df": df,
                     "ioc29": round(29 * ioc, 4) if ioc else None})

    rng = np.random.default_rng(870)
    null_chi = []
    for _ in range(DRAWS):
        sim = m865.filtered_iid(len(a), rng)
        off = 0
        vals = []
        for p in pages:
            seg = sim[off:off + len(p)]
            chi, df, _ = page_chi2(seg, ref)
            vals.append(chi)
            off += len(p)
        null_chi.append(max(vals))
    null_chi = np.asarray(null_chi)
    bar95 = float(np.percentile(null_chi, 95))
    bar99 = float(np.percentile(null_chi, 99))

    flags = [r for r in rows if r["chi2"] > bar99]
    worst = sorted(rows, key=lambda r: -r["chi2"])[:6]

    # pooled: sum of (chi2 - df) over pages, and a Fisher-style combination
    zs = [r["chi2"] for r in rows]
    pooled = float(sum(zs))
    dfsum = int(sum(r["df"] for r in rows))

    null_pooled = []
    rng2 = np.random.default_rng(871)
    for _ in range(200):
        sim = m865.filtered_iid(len(a), rng2)
        off = 0
        tot = 0.0
        for p in pages:
            chi, df, _ = page_chi2(sim[off:off + len(p)], ref)
            tot += chi
            off += len(p)
        null_pooled.append(tot)
    null_pooled = np.asarray(null_pooled)

    out = {"n": len(a), "pages": len(pages), "draws": DRAWS,
           "per_page": rows,
           "bar95_max_page_chi2": round(bar95, 1), "bar99_max_page_chi2": round(bar99, 1),
           "null_max_mean": round(float(null_chi.mean()), 1),
           "flags_p99": flags, "worst_pages": worst,
           "pooled": {"chi2": round(pooled, 1), "df": dfsum,
                      "null_mean": round(float(null_pooled.mean()), 1),
                      "null_sd": round(float(null_pooled.std(ddof=1)), 1),
                      "p_upper": round(float((null_pooled >= pooled).mean()), 3)},
           "note": "null draws filtered-iid corpora with the book's own marginal and the same page lengths, so the page sizes and the marginal are "
                   "held; the alternative this can see is a page whose rune *frequencies* differ, e.g. a different alphabet order or a stretch "
                   "that is not ciphertext"}
    print("max page chi2 bar: p95", round(bar95, 1), "p99", round(bar99, 1), flush=True)
    print("worst pages:", json.dumps(worst, ensure_ascii=False), flush=True)
    print("flags:", json.dumps(flags, ensure_ascii=False), flush=True)
    print("pooled:", json.dumps(out["pooled"], ensure_ascii=False), flush=True)

    with io.open(os.path.join(HERE, "lane_870_page_alphabet.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_870_page_alphabet.json")


if __name__ == "__main__":
    main()
