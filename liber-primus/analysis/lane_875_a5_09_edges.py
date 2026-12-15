"""Lane 875 - A5-09: do doublets avoid the first twenty runes of a page, and do deserts start just after a page boundary?

A fifth audit left this open with numbers: 3 doublets in the first twenty runes of pages against 7.3 expected, 9 in the last twenty against 7.3, and
seven of its ten longest gaps beginning 54 to 92 runes after a page opening. Those are the kind of numbers a boundary hunt should either confirm or
retire, and they are cheap: the positions are known, the rate is known, the null is the same filtered-iid stream every other lane uses.

    python3 analysis/lane_875_a5_09_edges.py          (~1 min)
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

DRAWS = 2000


def edge_counts(a, pages, width=20):
    pos = set((np.flatnonzero(np.asarray(a)[1:] == np.asarray(a)[:-1]) + 1).tolist())
    first = last = 0
    off = 0
    for p in pages:
        for i in range(off + 1, min(off + width, len(a))):
            if i in pos:
                first += 1
        for i in range(max(0, off + len(p) - width), off + len(p)):
            if i in pos:
                last += 1
        off += len(p)
    return first, last


def desert_offsets(a, pages):
    a = np.asarray(a, dtype=np.int64)
    pos = np.flatnonzero(a[1:] == a[:-1]) + 1
    edges = np.concatenate(([0], pos, [len(a)]))
    gaps = np.diff(edges)
    order = np.argsort(gaps)[::-1][:10]
    starts = [int(edges[i]) for i in order]
    lens = [int(gaps[i]) for i in order]
    bounds = np.cumsum([0] + [len(p) for p in pages])
    out = []
    for s, L in zip(starts, lens):
        k = int(np.searchsorted(bounds, s, side="right")) - 1
        page_start = int(bounds[max(0, min(k, len(pages) - 1))])
        out.append({"start": s, "length": L, "page": k + 1, "offset_in_page": s - page_start})
    return out


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    first, last = edge_counts(a, pages)
    open_slots = sum(min(20, len(p)) for p in pages)
    rate = (a[1:] == a[:-1]).sum() / n
    des = desert_offsets(a, pages)

    rng = np.random.default_rng(875)
    nf, nl = [], []
    for _ in range(DRAWS):
        sim = m865.filtered_iid(n, rng)
        f, l = edge_counts(sim, pages)
        nf.append(f)
        nl.append(l)
    nf = np.asarray(nf)
    nl = np.asarray(nl)
    res = {
        "n": n, "draws": DRAWS, "rate": round(float(rate), 5), "page_slots_of_20": open_slots,
        "first20": {"observed": first, "null_mean": round(float(nf.mean()), 2), "null_sd": round(float(nf.std(ddof=1)), 2),
                    "p_two_sided": round(float(min((nf <= first).mean(), (nf >= first).mean()) * 2), 4)},
        "last20": {"observed": last, "null_mean": round(float(nl.mean()), 2), "null_sd": round(float(nl.std(ddof=1)), 2),
                   "p_two_sided": round(float(min((nl <= last).mean(), (nl >= last).mean()) * 2), 4)},
        "ten_longest_gaps": des,
        "note": "counts are doublets at page-local positions 1..20 and at the last 20 positions of each page, compared with the same counts on "
                "filtered-iid streams split into the same page lengths",
    }
    print(json.dumps(res, ensure_ascii=False)[:1200], flush=True)
    with io.open(os.path.join(HERE, "lane_875_a5_09_edges.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_875_a5_09_edges.json")


if __name__ == "__main__":
    main()
