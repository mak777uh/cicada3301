"""Lane 868 - how big an edge would we have seen? A calibrated change-point scan on three channels.

Lane 867 asked "is there a boundary" and answered "not one the BIC penalty keeps", but BIC is the wrong instrument for a *small* edge:
it charges log(n) per boundary and so misses a diffuse drift while over-fitting on the null (74 of 200 nulls also chose four breaks). The
question that matters is different and answerable: **how large a step in intensity would this corpus have had to contain for us to see it?**

So: a pure scan statistic. For every candidate split point, the log-likelihood ratio of two constant rates against one, maximised over
the position. Null by simulation (2 000 filtered-iid corpora, same page structure), power by plants at four amplitudes. Applied to three
channels: doublet positions, the F rune (the interrupter candidate, K-STAT-46), and positions where the step stream repeats.

    python3 analysis/lane_868_doublet_boundary_scan.py          (~3 min)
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
DRAWS = 2000
STEP = 25


def events_and_counts(pos, n):
    mark = np.zeros(n + 1, dtype=np.int64)
    mark[np.asarray(pos, dtype=np.int64)] = 1
    cum = np.cumsum(mark)
    return cum


def scan_llr(pos, n, step=STEP, topk=5):
    """Max over split points of the Poisson LLR (two rates vs one), plus the best few locations."""
    pos = np.asarray(pos, dtype=np.int64)
    total = len(pos)
    if total < 3:
        return {"max_llr": None, "at": None, "top": [], "rate": total / n}
    cum = events_and_counts(pos, n)
    splits = np.arange(step, n - step + 1, step)
    left = cum[splits]
    right = total - left
    nl = splits.astype(float)
    nr = n - nl

    def ll(c, L):
        return np.where(c > 0, c * np.log(np.maximum(c, 1e-12) / L) - c, 0.0)

    ll2 = ll(left, nl) + ll(right, nr)
    ll1 = ll(np.full_like(left, total, dtype=float), np.full_like(nl, float(n)))
    llr = ll2 - ll1
    order = np.argsort(llr)[::-1][:topk]
    return {"max_llr": round(float(llr.max()), 3), "at": int(splits[int(np.argmax(llr))]),
            "top": [{"at": int(splits[i]), "llr": round(float(llr[i]), 2)} for i in order],
            "rate": round(total / n, 5), "events": total}


def filtered_iid(n, rng, supp=0.8075):
    return m865.filtered_iid(n, rng)


def marginal_iid(n, rng, p):
    return rng.choice(N, size=n, p=p)


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    out = {"n": n, "draws": DRAWS, "step": STEP}

    p_marg = np.bincount(a, minlength=N).astype(float)
    p_marg /= p_marg.sum()

    # channels: (name, observed positions, null sampler)
    dbl = np.flatnonzero(a[1:] == a[:-1]) + 1
    Fpos = np.flatnonzero(a == 0)
    st = np.diff(a) % N
    stepeq = np.flatnonzero(st[1:] == st[:-1]) + 2
    channels = [
        ("doublets", dbl, lambda r: np.flatnonzero((lambda s: s[1:] == s[:-1])(filtered_iid(n, r))) + 1),
        ("F", Fpos, lambda r: np.flatnonzero(marginal_iid(n, r, p_marg) == 0)),
        ("step_equal", stepeq, None),
    ]

    res = {}
    for name, obs, sampler in channels:
        if name == "step_equal":
            # null: same marginal, so the step stream is iid too
            def sampler_nul(r, _p=p_marg):
                sim = r.choice(N, size=n, p=_p)
                d = np.diff(sim) % N
                return np.flatnonzero(d[1:] == d[:-1]) + 2
            sampler = sampler_nul
        o = scan_llr(obs, n)
        rng = np.random.default_rng(hash(name) % 2 ** 31)
        nul = np.empty(DRAWS)
        for i in range(DRAWS):
            s = scan_llr(sampler(rng), n)
            nul[i] = s["max_llr"] if s["max_llr"] is not None else 0.0
        o["null_mean"] = round(float(nul.mean()), 2)
        o["null_p99"] = round(float(np.percentile(nul, 99)), 2)
        o["null_max"] = round(float(nul.max()), 2)
        o["p_upper"] = round(float((nul >= o["max_llr"]).mean()), 4) if o["max_llr"] is not None else None
        res[name] = o
        print(f"{name}: max LLR {o['max_llr']} at {o['at']} | null mean {o['null_mean']} p99 {o['null_p99']} "
              f"max {o['null_max']} | p={o['p_upper']}", flush=True)

    out["channels"] = res

    # ---- power: plants at four amplitudes, at two locations
    null_max = res["doublets"]["null_max"]
    plants = []
    for s_after in (0.95, 0.90, 0.88, 0.0):
        for at in (3000, 6000):
            r = np.random.default_rng(1000 + int(s_after * 100) + at)
            sim = np.empty(n, dtype=np.int64)
            prev = -1
            for i in range(n):
                supp = 0.8075 if i < at else s_after
                c = int(r.integers(N))
                while c == prev and r.random() < supp:
                    c = int(r.integers(N))
                sim[i] = c
                prev = c
            pos_sim = np.flatnonzero(sim[1:] == sim[:-1]) + 1
            sc = scan_llr(pos_sim, n)
            plants.append({"s_after": s_after, "at": at, "doublets": int(len(pos_sim)),
                           "max_llr": sc["max_llr"], "found_at": sc["at"],
                           "detected": bool(sc["max_llr"] is not None and sc["max_llr"] > null_max),
                           "location_error": abs(int(sc["at"]) - at) if sc["at"] is not None else None})
            print("plant", plants[-1], flush=True)
    out["power"] = {"null_max_used_as_bar": null_max, "plants": plants}

    with io.open(os.path.join(HERE, "lane_868_doublet_boundary_scan.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_868_doublet_boundary_scan.json")


if __name__ == "__main__":
    main()
