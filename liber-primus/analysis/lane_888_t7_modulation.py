"""Lane 888 - P36: is T7 a suppression rate that changes along the book, or a fluctuation? The piecewise test, with its own null.

`K-STAT-91` removed the transition models: no single-shot, recursive, skip-two or rewrite filter produces the corpus's doublet-gap autocorrelation of
+0.3795, and 160 plants put the ceiling at +0.271. What survived is exactly two possibilities - the encoder's suppression rate varying along the book, or
a fluctuation that got through one multiplicity correction by a hair. That is a small-model question: 86 events in 12 955 draws.

Three readings of the same data:

  * **a two-piece scan.** Every interior break position is tried, the best gain in log-likelihood recorded, and its distribution under a constant rate of
    the same overall level bootstrapped. This is the probe the plan named.
  * **BIC over the number of pieces.** Exact dynamic programming on a grid of candidate breaks (a grid, not every position, so the fit cannot chase
    single-rune noise), with 2B-1 parameters charged for B pieces. The question is not whether a gain is visible - with 86 events one always is - but
    whether the gain pays for the pieces.
  * **where the pieces fall**, printed, so a later reader can compare them with the segments and pages this tree already argues about.

    python3 analysis/lane_888_t7_modulation.py          (~2 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

BOOT = 1000
MAX_PIECES = 6
GRID = 100          # candidate break positions every GRID runes
SEED = 888
PLANT = 200
CONTRAST = 1.8


def ac1_of(y):
    """Lag-1 autocorrelation of the gaps between events, the statistic T7 is stated in."""
    pos = np.flatnonzero(np.asarray(y) == 1)
    if len(pos) < 4:
        return 0.0
    g = np.diff(pos).astype(np.float64)
    g -= g.mean()
    d = (g * g).sum()
    return float((g[:-1] * g[1:]).sum() / d) if d > 0 else 0.0


def events(seq):
    a = np.asarray(seq)
    n = len(a) - 1
    y = np.zeros(n, dtype=np.int8)
    y[a[1:] == a[:-1]] = 1
    return y


def seg_ll(k, m):
    """Bernoulli log-likelihood of segments with k events in m draws, at each segment's own MLE (array or scalar)."""
    k = np.asarray(k, dtype=np.float64)
    m = np.asarray(m, dtype=np.float64)
    q = np.clip((k + 0.5) / (m + 1.0), 1e-9, 1 - 1e-9)
    return k * np.log(q) + (m - k) * np.log(1.0 - q)


def best_two_piece(y):
    n = len(y)
    cum = np.concatenate([[0], np.cumsum(y)]).astype(np.float64)
    ts = np.arange(1, n)
    ll0 = float(seg_ll(cum[-1], n))
    gain = seg_ll(cum[ts], ts) + seg_ll(cum[-1] - cum[ts], n - ts) - ll0
    i = int(np.argmax(gain))
    return {"break": int(ts[i]), "gain": float(gain[i]), "ll0": ll0}


def bic_segmentation(y, max_pieces=MAX_PIECES, grid=GRID):
    """Exact DP over a grid of candidate breaks, vectorised: one segment-LL matrix, then max-plus per piece count."""
    n = len(y)
    cum = np.concatenate([[0], np.cumsum(y)]).astype(np.float64)
    bps = list(range(0, n + 1, grid))
    if bps[-1] != n:
        bps.append(n)
    bps = np.asarray(bps)
    m = len(bps)
    starts = bps[None, :]
    ends = bps[:, None]
    k = cum[ends] - cum[starts]
    length = ends - starts
    M = np.where(length > 0, seg_ll(k, np.maximum(length, 1)), -np.inf)   # M[i, j] = segment from bps[i] to bps[j]
    ll = np.full((max_pieces + 1, m), -np.inf)
    ptr = np.full((max_pieces + 1, m), -1, dtype=int)
    ll[0, 0] = 0.0
    for b in range(1, max_pieces + 1):
        cand = ll[b - 1][:, None] + M          # (m, m): from i to j
        cand = np.where(np.triu(np.ones((m, m), dtype=bool), 1), cand, -np.inf)
        ptr[b] = np.argmax(cand, axis=0)
        ll[b] = np.max(cand, axis=0)
    curve = {}
    for b in range(1, max_pieces + 1):
        total = float(ll[b][m - 1])
        params = 2 * b - 1
        curve[b] = {"loglik": total, "params": params, "bic": float(-2 * total + params * np.log(n))}
    best_b = min(curve, key=lambda b: curve[b]["bic"])
    breaks, j, b = [], m - 1, best_b
    while b > 0 and ptr[b][j] > 0:
        breaks.append(int(bps[j]))
        j = int(ptr[b][j])
        b -= 1
    return curve, best_b, sorted(set(breaks))


def main():
    runes, pages = cc.load()
    y = events(runes)
    n, tot = len(y), int(np.asarray(y).sum())
    out = {"n": n, "events": tot, "rate": round(tot / n, 6), "boot": BOOT, "grid": GRID}

    two = best_two_piece(y)
    curve, best_b, breaks = bic_segmentation(y)
    out["two_piece"] = two
    out["bic"] = {str(k): {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in curve.items()}
    out["bic_best_pieces"], out["bic_breaks"] = best_b, breaks
    print("corpus: %d events in %d draws (%.4f%%); best two-piece break at %d, gain %.3f nats; BIC prefers %d piece(s), breaks %s"
          % (tot, n, 100 * tot / n, two["break"], two["gain"], best_b, breaks), flush=True)

    rng = np.random.default_rng(SEED)
    gains, bests = np.empty(BOOT), np.empty(BOOT, dtype=int)
    for i in range(BOOT):
        ys = np.zeros(n, dtype=np.int8)
        ys[rng.choice(n, size=tot, replace=False)] = 1
        gains[i] = best_two_piece(ys)["gain"]
        _, bb, _ = bic_segmentation(ys)
        bests[i] = bb
    out["null_two_piece"] = {"mean": round(float(gains.mean()), 3), "sd": round(float(gains.std()), 3),
                             "p95": round(float(np.quantile(gains, 0.95)), 3), "max": round(float(gains.max()), 3)}
    out["null_two_piece_p"] = round(float((gains >= two["gain"]).mean()), 4)
    out["null_bic_pieces"] = {str(b): int((bests == b).sum()) for b in range(1, MAX_PIECES + 1)}
    print("null (constant rate, %d draws): two-piece gain mean %+.3f sd %.3f, 95%% %.3f, max %.3f -> p = %.4f"
          % (BOOT, out["null_two_piece"]["mean"], out["null_two_piece"]["sd"], out["null_two_piece"]["p95"],
             out["null_two_piece"]["max"], out["null_two_piece_p"]), flush=True)
    print("null BIC piece counts: %s" % out["null_bic_pieces"], flush=True)

    # the control the test needs: does it see a modulation that is really there? 16 sessions, 1.8x contrast, same total count
    pl_gain, pl_pieces, pl_ac = np.empty(PLANT), np.empty(PLANT, dtype=int), np.empty(PLANT)
    for i in range(PLANT):
        q_bar = tot / n
        q_lo, q_hi = q_bar / CONTRAST ** 0.5, q_bar * CONTRAST ** 0.5
        ys = np.zeros(n, dtype=np.int8)
        for b in range(16):
            lo = (n * b) // 16
            hi = (n * (b + 1)) // 16
            q = q_lo if b % 2 == 0 else q_hi
            ys[lo:hi] = (rng.random(hi - lo) < q).astype(np.int8)
        pl_gain[i] = best_two_piece(ys)["gain"]
        _, bb2, _ = bic_segmentation(ys)
        pl_pieces[i] = bb2
        pl_ac[i] = ac1_of(ys)
    p95 = out["null_two_piece"]["p95"]
    out["plant"] = {"runs": PLANT, "sessions": 16, "contrast": CONTRAST,
                    "power_two_piece_at_null_p95": round(float((pl_gain >= p95).mean()), 3),
                    "power_bic_ge2": round(float((pl_pieces >= 2).mean()), 3),
                    "plant_ac1_mean": round(float(pl_ac.mean()), 3),
                    "plant_gain_mean": round(float(pl_gain.mean()), 3)}
    print("plant (%d runs, 16 sessions, %.1fx contrast): power at the null's 95th percentile %.3f; BIC >= 2 pieces %.3f; plant ac1 %.3f +- %.3f"
          % (PLANT, CONTRAST, out["plant"]["power_two_piece_at_null_p95"], out["plant"]["power_bic_ge2"],
             out["plant"]["plant_ac1_mean"], float(pl_ac.std())), flush=True)
    powered = out["plant"]["power_two_piece_at_null_p95"] >= 0.5 or out["plant"]["power_bic_ge2"] >= 0.5

    null_frac = out["null_bic_pieces"].get(str(best_b), 0) / BOOT
    if not powered:
        out["verdict"] = ("inconclusive, and the control says why: a modulation of 16 sessions at %.1fx contrast is detected by this test only %.0f "
                          "per cent of the time (BIC >= 2 pieces %.0f per cent), so the corpus's p = %.4f and BIC's %d piece are the silence of a blind "
                          "instrument, not evidence against modulation. The gap autocorrelation remains the only statistic that sees T7, at %.3f"
                          % (CONTRAST, 100 * out["plant"]["power_two_piece_at_null_p95"], 100 * out["plant"]["power_bic_ge2"],
                             out["null_two_piece_p"], best_b, ac1_of(y)))
    elif out["null_two_piece_p"] <= 0.05:
        out["verdict"] = ("T7 carries a rate change a constant rate does not produce: the best break at %d gains %.3f nats against a null 95th percentile "
                          "of %.3f (p = %.4f); BIC prefers %d pieces with breaks %s, and the null picks that many in %.0f per cent of draws"
                          % (two["break"], two["gain"], out["null_two_piece"]["p95"], out["null_two_piece_p"], best_b, breaks, 100 * null_frac))
    else:
        out["verdict"] = ("inconclusive at this power: p = %.4f on the two-piece gain and BIC picks %d pieces in %.0f per cent of constant-rate streams, "
                          "so the extra parameters are not paid for but the gain is not dismissible either"
                          % (out["null_two_piece_p"], best_b, 100 * null_frac))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_888_t7_modulation.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_888_t7_modulation.json")


if __name__ == "__main__":
    main()
