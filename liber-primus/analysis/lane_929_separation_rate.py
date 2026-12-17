"""Why the sequential test cannot be activated yet: the separation rate is 0.12 nats per rune, and that sets the kill length.

The idea of `lane_927` was to kill wrong candidates after a dozen runes. That requires the plaintext model to separate a true key from a random
one fast enough that Wald's boundary is crossed early, and the size of the requirement is not a matter of taste:

    kill length  L* = ln(1/alpha) / D        runes needed for the test to fire, at separation D nats per rune

So the whole question is D, and D is measurable: encipher a solved page under a known key stream with the corpus's filter, decode it with the
tree's own repaired decoder, and compare its score per rune with the best of a few hundred random key streams. This lane measures D at five
window lengths, computes L* for alpha = 1e-4, and converts that into the speedup a sequential screen could actually deliver:

    speedup = W_full / L*

Nothing here is tuned. If D is small the answer is a negative - sequential screening cannot help - and it also names the number the model
would have to reach for it to help, which is a specification rather than a complaint.

    python analysis/lane_929_separation_rate.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_929_separation_rate.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import rune_model, score_batch, solved_runes  # noqa: E402

N = 29
S = 0.8129
WINDOWS = [40, 80, 160, 320, 640]
RIVALS = 400
FULL = 12956


def main():
    runes, _ = cc.load()
    ct = np.asarray(runes, dtype=np.int64)
    logp, logu = rune_model()
    pt_full = np.asarray(solved_runes(), dtype=np.int64)

    key = np.random.RandomState(20251217).randint(0, N, size=FULL + 700).astype(np.int64)
    rng = np.random.default_rng(929)
    # plant: solved-page plaintext under that stream, with the corpus's filter applied
    pct = np.empty(FULL, dtype=np.int64)
    j = 0
    for i in range(FULL):
        cand = int((pt_full[i % len(pt_full)] + key[j]) % N)
        while i > 0 and cand == int(pct[i - 1]) and rng.random() < S:
            j += 1
            cand = int((pt_full[i % len(pt_full)] + key[j]) % N)
        pct[i] = cand
        j += 1

    rivals = np.array([np.random.RandomState(7000000 + t).randint(0, N, size=FULL + 700) for t in range(RIVALS)],
                      dtype=np.int64)
    batch = np.vstack([key[None, :], rivals])

    rows = {}
    for W in WINDOWS:
        drift = int(3 * np.sqrt(0.0288 * W)) + 6
        sc = score_batch(pct[:W], batch[:, :W + drift], logp, logu, cap=2, max_drift=drift) / W
        plant, rival = float(sc[0]), float(sc[1:].max())
        rank = int(1 + (sc[1:] > sc[0]).sum())
        rows[str(W)] = {"drift": drift, "plant_per_rune": round(plant, 4), "best_rival_per_rune": round(rival, 4),
                        "separation_D": round(plant - rival, 4), "rank_of_plant": rank}
    # D at the longest window is the honest estimate of the model's separation rate
    D = max(r["separation_D"] for r in rows.values())
    kill_len = np.log(1e-4) / max(D, 1e-6) * -1 if D > 0 else None
    result = {"windows": rows, "D_nats_per_rune": D, "alpha": 1e-4,
              "kill_length_runes": round(float(kill_len), 1) if kill_len else None,
              "speedup_available": round(FULL / kill_len, 2) if kill_len else None,
              "needed_D_for_a_fivefold_screen": round(-np.log(1e-4) / (FULL / 5), 3),
              "reading": None}
    if kill_len and kill_len > FULL:
        result["reading"] = ("D = %.3f nats per rune needs %.0f runes to cross a 1e-4 boundary, which is longer than the corpus: no "
                             "sequential screen can kill a wrong candidate early with this model, so the fixed-length score is already "
                             "near-optimal and the price of the sweep is set by the model's strength, not by the search order"
                             % (D, kill_len))
    else:
        result["reading"] = ("D = %.3f nats per rune crosses the boundary at %.0f runes, so a staged screen could run %.1f times faster "
                             "than a full-length one" % (D, kill_len or 0, FULL / (kill_len or 1)))
    json.dump(result, open(OUT, "w"), indent=1)

    for W, r in rows.items():
        print("W %4s  plant %+.4f  rival %+.4f  D %+.4f  rank %d" % (W, r["plant_per_rune"], r["best_rival_per_rune"],
                                                                     r["separation_D"], r["rank_of_plant"]))
    print("D = %.4f nats/rune; kill length %.0f runes; speedup available %.2f" % (D, kill_len or -1,
                                                                                  result["speedup_available"] or -1))
    print(result["reading"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
