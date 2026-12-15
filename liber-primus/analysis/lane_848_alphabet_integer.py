"""P16-ALPHABET: the integer keys under a keyed alphabet, at the drift axis their own plants demand.

`lane_847` closed keyed alphabets for the keytext keys and left 784 decodes unreadable rather than negative: the integer keystreams
(primes, prime gaps, totient, pi(n), n, n^2, triangular) force more fires over 12 956 runes than the 520-cell drift axis holds, and the
integer plant died at position 727 - so those negatives were coverage, not measurement.  This lane measures the axis each stream needs from
its own plant, then re-runs the family at that axis.

The rule this enforces is the one the audit keeps relearning: a plant is not a formality, it is the number that says whether a negative
exists.  An axis sized by guesswork would have reported 784 negatives that mean nothing.

  python3 analysis/lane_848_alphabet_integer.py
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
import lane_834_fire_multiplicity as l834  # noqa: E402
import lane_836_drift_cap3 as l836  # noqa: E402
from lane_841_keytext_clean import fit, l836_k816_encode  # noqa: E402
from lane_847_quagmire import SUPP, alphabets_of  # noqa: E402

N = 29
CAP = 3


def main():
    runes, pages = cc.load()
    n = len(runes)
    width = n + 1600
    text = l834.english(40000)
    logp, logu = l834.trigram_model(text[20000:])
    arr = np.asarray(runes, dtype=np.int64)
    plain = l834.english(n)

    from lane_847_quagmire import integer_streams
    streams = {k: fit(v, width) for k, v in integer_streams(width).items()}
    alphabets = alphabets_of()
    print("canonical %d runes | %d alphabets x %d integer keys = %d decodes"
          % (n, len(alphabets), len(streams), len(alphabets) * len(streams)))

    # 1. the axis each stream needs: measured on a plant, never guessed
    axes = {}
    for name, ks in streams.items():
        v, fires = l836_k816_encode(plain, ks, seed=9400, supp=SUPP)
        need = max(600, int(fires * 1.05) + 20)
        sc, stop = l836.score_drift_batch(v, np.array([ks], dtype=np.int64), logp, logu, cap=CAP, max_drift=need)
        axes[name] = {"fires": fires, "axis": need, "plant_positions_read": stop,
                      "plant_reads": stop == n, "plant_score": float(sc[0]) if np.isfinite(sc[0]) else None}
        print("  %-12s fires %4d -> axis %4d, plant reads %5d/%d" % (name, fires, need, stop, n))

    unreadable = [k for k, v in axes.items() if not v["plant_reads"]]

    # 2. the family, only for the streams whose plant reads
    out = {"runes": n, "alphabets": len(alphabets), "streams": len(streams), "axes": axes,
           "unreadable_streams": unreadable, "results": [], "total_decodes": 0}

    usable = {k: v for k, v in streams.items() if axes[k]["plant_reads"]}
    if usable:
        axis = max(axes[k]["axis"] for k in usable)
        mat = np.array([v for v in usable.values()], dtype=np.int64)
        keys = list(usable)
        best = []
        for tag, sigma in alphabets:
            inv = np.empty(N, dtype=np.int64)
            inv[sigma] = np.arange(N, dtype=np.int64)
            scores, _ = l836.score_drift_batch(inv[arr], mat, logp, logu, cap=CAP, max_drift=axis)
            finite = np.isfinite(scores)
            out["total_decodes"] += len(keys)
            top = int(np.argmax(np.where(finite, scores, -np.inf))) if finite.any() else 0
            best.append({"alphabet": tag, "read_to_end": int(finite.sum()), "best_key": keys[top],
                         "best_score": float(scores[top]) if finite.any() else None})
        out["results"] = best
        out["axis"] = axis
        total_end = sum(b["read_to_end"] for b in best)
        print("\naxis %d: %d decodes, %d keeping a letter path to the end" % (axis, out["total_decodes"], total_end))
        top = max(best, key=lambda b: b["best_score"] if b["best_score"] is not None else -1e18)
        print("  best: %s with %s at %.4f" % (top["alphabet"][-40:], top["best_key"], top["best_score"] or 0.0))

    out["verdict"] = (
        "%s of %d integer streams have a plant that reads to the end at the axis they demand (%s fires), so the family could be run there; "
        "%d decodes at axis %s, %d of them keeping a letter path. %s"
        % (len(usable), len(streams), {k: v["fires"] for k, v in axes.items() if k in usable},
           out["total_decodes"], out.get("axis"), sum(b["read_to_end"] for b in out["results"]),
           ("Streams still unreadable even at their own axis: %s." % unreadable) if unreadable
           else "Every integer stream is now readable, so its negative is a measurement."))
    print("\n" + out["verdict"])

    with io.open(os.path.join(HERE, "lane_848_alphabet_integer.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("wrote lane_848_alphabet_integer.json")


if __name__ == "__main__":
    main()
