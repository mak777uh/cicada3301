"""Lane 867 - is the ciphertext one object or several? A boundary detector, with plants that prove it can see a boundary.

The question the corpus keeps asking and this tree has never tested directly. What is known points in two directions:

  * \(K-STAT-34\): the doublet *rate* has no change-point - best LLR 4.77 against a null of 4.86 +- 2.41 - and a planted 4x jump is found
    in 38 of 40 runs, so that test had power and said one rate.
  * \(K-STAT-62\): the doublet *gaps* cluster - ac(1) +0.3800 over all 85 gaps, permutation z 3.69, p 0.0006 - and a fifth audit reports
    a hot zone around pages 23-28 and a 568-rune stretch with no doublet at all around pages 14-18.

A constant rate with clustered gaps is not a homogeneous Poisson process, so "no drift in the rate" and "gaps cluster" are compatible only
if the mechanism is not memoryless. That makes the boundary question sharper than "does the rate drift": it is whether the *intensity of
the gap structure* has edges. Three instruments, each with a null and a plant:

  A. **Scan statistic.** For window widths 200-800, the largest and smallest number of doublets any window contains, against a filtered-iid
     null of the same page structure. This is what a human does by eye when they say "there is a desert here".
  B. **Piecewise-Poisson likelihood with a BIC penalty.** Fit 0 to 4 change points by dynamic programming over candidate boundaries every
     100 runes, report the locations the penalty keeps, and measure the same on the null - plus plants that put a real boundary in at a
     known place, so a negative is a measurement rather than an absence.
  C. **Per-page outlier scan on five channels at once** (doublets, the F rune, the step equal-match rate, the lag-2 repeat rate, monogram
     chi-square): every page's distance from the rest, with a permutation null that holds each page's own multiset fixed.

    python3 analysis/lane_867_segment_boundaries.py          (~5 min)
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
import lane_816_keytext_repair as k816  # noqa: E402
import lane_865_long_lag_coverage as m865  # noqa: E402

N = 29
SUPP = 0.8075
WIDTHS = (200, 300, 400, 600, 800)
DRAWS = 200
MAXBREAKS = 4
GRID = 100


def doublet_positions(a):
    a = np.asarray(a, dtype=np.int64)
    return np.flatnonzero(a[1:] == a[:-1]) + 1


def scan_stat(a, widths=WIDTHS):
    """Largest and smallest number of doublets in any window of each width."""
    pos = doublet_positions(a)
    n = len(a)
    out = {}
    for w in widths:
        cum = np.zeros(n + 1, dtype=np.int64)
        np.add.at(cum, pos, 1)
        cum = np.cumsum(cum)
        counts = cum[w:] - cum[:-w]
        out[w] = {"max": int(counts.max()), "min": int(counts.min()),
                  "argmax": int(np.argmax(counts)), "argmin": int(np.argmin(counts))}
    return out


def longest_desert(a):
    pos = doublet_positions(a)
    edges = np.concatenate(([0], pos, [len(a)]))
    gaps = np.diff(edges)
    i = int(np.argmax(gaps))
    return {"length": int(gaps[i]), "start": int(edges[i]), "end": int(edges[i + 1])}


def piecewise_poisson(pos, n, max_breaks=MAXBREAKS, grid=GRID):
    """Best piecewise-constant Poisson fit to the doublet positions, with a BIC penalty on the number of segments."""
    cand = sorted(set(list(range(0, n + 1, grid)) + [0, n]))
    mark = np.zeros(n + 1, dtype=np.int64)
    mark[np.asarray(pos, dtype=np.int64)] = 1
    cum = np.cumsum(mark)
    counts = np.zeros((len(cand), len(cand)), dtype=np.int64)
    for i, s in enumerate(cand):
        counts[i, :] = cum[np.asarray(cand)] - cum[s]
    # state = (last boundary, segments used), value = negative log-likelihood of the best partition ending there
    dp = {}
    for j in range(len(cand)):
        c = counts[0, j]
        seg_len = cand[j] - 0
        ll = c * np.log(max(c / seg_len, 1e-12)) - c if c else 0.0
        dp[(j, 1)] = (-ll, [cand[j]])
    for k in range(2, max_breaks + 2):
        for j in range(len(cand)):
            bestv, bestp = np.inf, None
            for i in range(j):
                if (i, k - 1) not in dp:
                    continue
                c = counts[i, j]
                seg_len = cand[j] - cand[i]
                ll = c * np.log(max(c / seg_len, 1e-12)) - c if c else 0.0
                v = dp[(i, k - 1)][0] - ll
                if v < bestv:
                    bestv, bestp = v, dp[(i, k - 1)][1] + [cand[j]]
            if bestp is not None:
                dp[(j, k)] = (bestv, bestp)
    fits = {}
    for k in range(1, max_breaks + 2):
        if (len(cand) - 1, k) in dp:
            negll, path = dp[(len(cand) - 1, k)]
            bic = 2 * negll + (k) * np.log(max(len(pos), 1))
            fits[k - 1] = {"breaks": path[:-1], "log_lik": round(float(-negll), 3),
                           "bic": round(float(bic), 3)}
    return fits


def per_page_channels(pages):
    rows = []
    off = 0
    for i, p in enumerate(pages):
        a = np.asarray(p, dtype=np.int64)
        d = int((a[1:] == a[:-1]).sum())
        f = int((a == 0).sum())
        st = np.diff(a) % N
        step_eq = int((st[1:] == st[:-1]).sum())
        lag2 = int((a[:-2] == a[2:]).sum()) if len(a) > 2 else 0
        c = np.bincount(a, minlength=N).astype(float)
        chi = float(((c - len(a) / N) ** 2 / (len(a) / N)).sum())
        rows.append({"page": i + 1, "offset": off, "n": len(a), "doublets": d, "F": f,
                     "step_eq": step_eq, "lag2": lag2, "monogram_chi2": round(chi, 1)})
        off += len(a)
    return rows


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    pos = doublet_positions(a)
    out = {"n": n, "doublets": len(pos), "widths": list(WIDTHS), "draws": DRAWS}

    # ---- A. scan statistic against a filtered-iid null
    obs = scan_stat(a)
    obs_des = longest_desert(a)
    rng = np.random.default_rng(867)
    null_scan = {w: {"max": [], "min": []} for w in WIDTHS}
    null_des = []
    for _ in range(DRAWS):
        sim = m865.filtered_iid(n, rng)
        s = scan_stat(sim)
        for w in WIDTHS:
            null_scan[w]["max"].append(s[w]["max"])
            null_scan[w]["min"].append(s[w]["min"])
        null_des.append(longest_desert(sim)["length"])
    A = {}
    for w in WIDTHS:
        mx = np.asarray(null_scan[w]["max"])
        mn = np.asarray(null_scan[w]["min"])
        A[str(w)] = {
            "observed_max": obs[w]["max"], "observed_max_at": obs[w]["argmax"],
            "null_max_mean": round(float(mx.mean()), 2), "null_max_max": int(mx.max()),
            "p_upper": round(float((mx >= obs[w]["max"]).mean()), 3),
            "observed_min": obs[w]["min"], "observed_min_at": obs[w]["argmin"],
            "null_min_mean": round(float(mn.mean()), 2), "null_min_min": int(mn.min()),
            "p_lower": round(float((mn <= obs[w]["min"]).mean()), 3),
        }
    A["longest_desert"] = {"observed": obs_des, "null_mean": round(float(np.mean(null_des)), 1),
                           "null_max": int(np.max(null_des)),
                           "p_upper": round(float((np.asarray(null_des) >= obs_des["length"]).mean()), 3)}
    out["A_scan"] = A
    print("A scan:", json.dumps({k: v for k, v in A.items() if k == "longest_desert"}, ensure_ascii=False), flush=True)

    # ---- B. piecewise Poisson, with plants
    fits = piecewise_poisson(pos, n)
    best_k = min(fits, key=lambda k: fits[k]["bic"]) if fits else None
    rngp = np.random.default_rng(3301)
    null_gain, null_k = [], []
    for _ in range(DRAWS):
        sim = m865.filtered_iid(n, rngp)
        f2 = piecewise_poisson(doublet_positions(sim), n)
        if f2:
            k2 = min(f2, key=lambda k: f2[k]["bic"])
            null_k.append(k2)
            null_gain.append(f2[k2]["log_lik"] - f2[0]["log_lik"])
    gain_obs = fits[best_k]["log_lik"] - fits[0]["log_lik"] if best_k else 0.0

    plants = {}
    for name, switches in (("s jumps to 0.95 at 6000", [(0, 6000, 0.8075), (6000, n, 0.95)]),
                           ("s drops to 0.0 at 9000 (no repair)", [(0, 9000, 0.8075), (9000, n, 0.0)])):
        sim = np.empty(n, dtype=np.int64)
        prev = -1
        r = np.random.default_rng(11)
        for s0, s1, supp in switches:
            for i in range(s0, min(s1, n)):
                c = int(r.integers(N))
                while c == prev and r.random() < supp:
                    c = int(r.integers(N))
                sim[i] = c
                prev = c
        f2 = piecewise_poisson(doublet_positions(sim), n)
        k2 = min(f2, key=lambda k: f2[k]["bic"]) if f2 else None
        plants[name] = {"doublets": int(len(doublet_positions(sim))),
                        "best_k": k2, "breaks": f2[k2]["breaks"] if k2 else None,
                        "gain": round(float(f2[k2]["log_lik"] - f2[0]["log_lik"]), 2) if k2 else None}
        print("plant:", name, plants[name], flush=True)
    out["B_change_point"] = {
        "fits": {str(k): v for k, v in fits.items()},
        "best_k_by_bic": best_k,
        "observed_gain": round(float(gain_obs), 2),
        "null_gain_mean": round(float(np.mean(null_gain)), 2) if null_gain else None,
        "null_gain_max": round(float(np.max(null_gain)), 2) if null_gain else None,
        "null_best_k_distribution": {str(k): int(sum(1 for x in null_k if x == k)) for k in sorted(set(null_k))},
        "plants": plants,
    }
    print("B change point:", json.dumps(out["B_change_point"], ensure_ascii=False)[:600], flush=True)

    # ---- C. per-page outlier scan on five channels
    rows = per_page_channels(pages)
    chans = ("doublets", "F", "step_eq", "lag2", "monogram_chi2")
    perm = {c: [] for c in chans}
    rng3 = np.random.default_rng(4242)
    for _ in range(200):
        sh = [np.asarray(rng3.permutation(np.asarray(p, dtype=np.int64))) for p in pages]
        r = per_page_channels(sh)
        for c in chans:
            v = np.asarray([x[c] for x in r], dtype=float)
            z = (v - v.mean()) / (v.std(ddof=1) + 1e-9)
            perm[c].append(float(np.abs(z).max()))
    flags = []
    for c in chans:
        v = np.asarray([x[c] for x in rows], dtype=float)
        z = (v - v.mean()) / (v.std(ddof=1) + 1e-9)
        bar = float(np.percentile(perm[c], 95))
        for i, zi in enumerate(z):
            if abs(zi) > bar:
                flags.append({"page": rows[i]["page"], "channel": c, "z": round(float(zi), 2), "bar_95": round(bar, 2)})
    out["C_per_page"] = {"rows": rows, "flags": flags,
                         "bar_95_by_channel": {c: round(float(np.percentile(perm[c], 95)), 2) for c in chans},
                         "note": "z is the page's distance from the other pages on that channel; the bar is the 95th percentile of the "
                                 "same maximum under a within-page permutation of every page, so it accounts for the 55 pages"}
    print("C per-page flags:", flags, flush=True)

    with io.open(os.path.join(HERE, "lane_867_segment_boundaries.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_867_segment_boundaries.json")


if __name__ == "__main__":
    main()
