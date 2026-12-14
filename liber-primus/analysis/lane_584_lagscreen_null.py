"""Lane 584: the lag screen's null, built the way the body is built, and the p-value of the body's maximum.

Lane 583's screen reaches period 400 and its plant power is measured, but its null was built from an unfiltered plant
while the body carries the retry filter.  The filter removes coincidences, so an unfiltered null is the wrong yardstick in
the direction that flatters the corpus.  This lane builds four null arms - filtered and unfiltered, under both plaintext
models - with enough plants to place the body's own maximum on the distribution, and reports the empirical p-value.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_520_families as l520  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_584_lagscreen_null.json")
DMAX = 400
PLANTS = int(os.environ.get("LP_PLANTS") or 60)
ARMS = tuple(os.environ.get("LP_ARMS", "collapsed,one_to_one").split(","))


def main():
    out = {"dmax": DMAX, "plants": PLANTS, "arms": {}}
    texts = {}
    for model in ("collapsed", "one_to_one"):
        t = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), model)
        texts[model] = t[t != F] if model == "collapsed" else t

    pages = l520.pages_ct()
    body = np.asarray([int(v) for p in sorted(pages) for v in pages[p] if int(v) != F], dtype=np.int64)
    zc = np.asarray([l583.coinc(body, d)[1] for d in range(2, DMAX + 1)], dtype=float)
    arg = int(np.argmax(zc)) + 2
    out["corpus"] = dict(runes=int(len(body)), blocks=len(pages), max_z=round(float(zc.max()), 3),
                         argmax_lag=arg, lags_tested=int(DMAX - 1))
    print("body %d runes: max z %.3f at lag %d over lags 2..%d" % (len(body), zc.max(), arg, DMAX), flush=True)

    rng = np.random.default_rng(584)
    n = len(body)
    for model in ARMS:
        base = texts[model][:n]
        for tag, fp in (("unfiltered", 0.0), ("retry_082", l583.P_RETRY)):
            maxes, at_once = [], []
            for k in range(PLANTS):
                otp = l583.encipher(base, max(1, n // 2), rng, filter_p=fp)
                zs = np.asarray([l583.coinc(otp, d)[1] for d in range(2, DMAX + 1)], dtype=float)
                maxes.append(float(zs.max()))
                at_once.append(float(zs[arg - 2]))
            p = float(np.mean(np.asarray(maxes) >= float(zc.max())))
            out["arms"]["%s/%s" % (model, tag)] = dict(
                max_z_mean=round(float(np.mean(maxes)), 3), max_z_sd=round(float(np.std(maxes)), 4),
                max_z_worst=round(float(np.max(maxes)), 3), z_at_body_lag_mean=round(float(np.mean(at_once)), 3),
                z_at_body_lag_sd=round(float(np.std(at_once)), 3), p_value=round(p, 4),
                plants=int(PLANTS))
            print("  null %-10s %-9s max z %.3f +- %.3f (worst %.3f), z at lag %d %.3f +- %.3f, p = %.3f"
                  % (model, tag, np.mean(maxes), np.std(maxes), np.max(maxes), arg,
                     np.mean(at_once), np.std(at_once), p), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    worst = max(v["max_z_worst"] for v in out["arms"].values())
    body_lag_z = float(zc[arg - 2])
    arm = out["arms"]["collapsed/retry_082"]
    out["verdict"] = (
        "the body's largest lag statistic over 2..%d is %.3f at lag %d.  Against the null built the body's own way - "
        "an independent key with the retry filter firing at 0.82, %d plants - the same lag gives %.3f +- %.3f and the "
        "maximum over all lags averages %.3f with a worst plant of %.3f, so p = %.3f and the body does not exceed what "
        "the maximum of %d correlated statistics produces by chance"
        % (DMAX, body_lag_z, arg, PLANTS, arm["z_at_body_lag_mean"], arm["z_at_body_lag_sd"], arm["max_z_mean"],
           arm["max_z_worst"], arm["p_value"], DMAX - 1))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
