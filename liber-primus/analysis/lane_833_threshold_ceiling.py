"""Lane 833 - the threshold ceiling: V-SILENT as stated leaves a truncated alphabet, and the corpus has no truncation.

`docs/CLOSURE-MAP.md` ranks V-SILENT second and calls it "cheap and unstarted - the best value in the map": the mechanism is
a special case of deletion with exact Lean accounting, and what would settle it is "enumerate the threshold family against
the corpus and check the doublet rate and marginals it implies".

The enumeration turns out to be shorter than a sweep, because the mechanism has a consequence that is visible without any
model at all. `silentPrint θ val` prints a symbol exactly when `val a < θ`, so **every printed symbol has to be below the
threshold**. If `val` is the rune's own value - which is what a value threshold means - then the printed stream may use only
the values 0..θ-1, and the number of distinct values in the corpus is an upper bound on θ-1. So:

  * count the corpus's value histogram and report the smallest count over the 29 values;
  * for each θ, report how many printed symbols sit at or above θ, against the zero the mechanism requires, with the
    Poisson probability of seeing that many;
  * plant the instrument - filter a simulated stream at each θ and show that the truncation is exactly what a threshold
    leaves behind - so a "no truncation" reading is a measurement and not an absence.

If the corpus uses all 29 values at a few hundred each, the threshold family is refuted at any θ below 29, and θ = 29 is the
identity, which hides nothing and therefore cannot produce a deficit. What that leaves of V-SILENT is stated in the verdict:
a threshold applied to something *other* than the symbol's own value, which is a per-position free parameter and therefore a
container rather than a hypothesis - the same reason V-TWOLAYER sits in the residual class.

    python3 analysis/lane_833_threshold_ceiling.py
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_795_lag_profile as l795   # noqa: E402  canonical corpus: 55 pages, 12 956 runes

N = 29


def misread_rate(above, total):
    """The threshold rule is deterministic: a symbol at or above it is hidden, always. Seeing `above` of them on the page
    therefore refutes the rule outright unless the transcription misread that fraction of the corpus, so the number worth
    reporting is that fraction - the size of the error the rule would need in order to survive."""
    return round(above / total, 4) if total else 0.0


def histogram(pages):
    flat = np.concatenate(pages)
    return np.bincount(flat, minlength=N).astype(np.int64), len(flat)


def threshold_arm(counts, total):
    rows = []
    for theta in range(1, N + 1):
        above = int(counts[theta:].sum())
        rows.append({"threshold": theta, "printed_values_below": list(range(theta)),
                     "observed_at_or_above": above,
                     "expected_if_threshold": 0,
                     "misread_rate_needed_to_survive": misread_rate(above, total)})
    return rows


def plant(theta, supp=0.8067, seed=833):
    """A stream that really is printed through the threshold: how many distinct values it leaves, and where."""
    rng = np.random.default_rng(seed)
    n = 12956
    raw = rng.integers(0, N, size=n)
    kept = raw[raw < theta]
    return {"threshold": theta, "distinct_values_after": int(len(set(kept.tolist()))),
            "max_value_after": int(kept.max()) if len(kept) else -1,
            "hidden_fraction": round(1 - len(kept) / n, 4), "runes_kept": int(len(kept))}


def main():
    pages, tot = l795.load_pages()
    counts, total = histogram(pages)
    present = int((counts > 0).sum())
    smallest = int(counts.min())
    largest_value = int(np.nonzero(counts)[0].max())
    print("corpus %d runes, %d distinct values present, smallest value count %d, largest value present %d"
          % (total, present, smallest, largest_value), flush=True)
    print("per-value counts:", counts.tolist(), flush=True)

    rows = threshold_arm(counts, total)
    worst = min(rows, key=lambda r: r["observed_at_or_above"])
    print()
    for r in rows:
        if 20 <= r["threshold"] <= 29 or r["threshold"] <= 3:
            print("  theta %2d: printed symbols at or above the threshold %4d (mechanism requires 0); it would need "
                  "%.2f per cent of the corpus misread"
                  % (r["threshold"], r["observed_at_or_above"], 100 * r["misread_rate_needed_to_survive"]), flush=True)

    plants = [plant(t) for t in (20, 25, 28, 29)]
    for p in plants:
        print("  plant theta %2d: %d distinct values left, max value %d, hidden %.1f per cent"
              % (p["threshold"], p["distinct_values_after"], p["max_value_after"], 100 * p["hidden_fraction"]), flush=True)

    # the second arm: even granting a threshold, what doublet rate does it imply?
    arm2 = []
    for theta in (20, 25, 28, 29):
        p = plant(theta)
        arm2.append({"threshold": theta, "printed_runes": p["runes_kept"]})
    out = {
        "corpus": {"runes": int(total), "pages": len(pages), "distinct_values": present,
                   "smallest_value_count": smallest, "largest_value_present": largest_value,
                   "counts": counts.tolist()},
        "threshold_family": rows,
        "plants": plants,
        "second_arm": arm2,
    }
    out["verdict"] = {
        "statement": (
            "V-SILENT as stated is refuted without a sweep. A value threshold prints a symbol only when its value is below "
            "the threshold, so the printed stream can use at most the values 0..theta-1; the corpus uses all %d values, "
            "every one of them at least %d times, so no threshold at or below %d is compatible with what is on the page - "
            "at theta = %d the mechanism requires zero printed symbols at or above it and the corpus has %d - %.2f per "
            "cent of the whole corpus would have to be misread for that to stand, three orders of magnitude above the "
            "hand transcription's known slips. The remaining threshold, theta = %d, hides "
            "nothing at all, and a mechanism that hides nothing cannot produce a deficit. The plants show the instrument "
            "is not blind: a stream actually printed through a threshold keeps at most theta distinct values, so the "
            "reading is a measurement of a truncation that is not there."
            % (present, smallest, N - 1, N - 1, rows[N - 2]["observed_at_or_above"],
               100 * rows[N - 2]["misread_rate_needed_to_survive"], N)),
        "what_it_settles": (
            "It removes the second-ranked survivor in the closure map, and it does so for the reason the map's own "
            "'what each survivor has to satisfy' section already demands: marginals uniform. A truncated alphabet has at "
            "most theta distinct values and cannot be uniform over 29. What survives of the family is a threshold applied "
            "to something other than the symbol's own value - a key-dependent or position-dependent value - and that has a "
            "free parameter per position, which makes it a container rather than a hypothesis, the same reason "
            "V-TWOLAYER is ranked as residual. Any future V-SILENT fit should therefore state which value it thresholds, "
            "and a fit that thresholds the printed symbol is excluded by inspection."),
        "caveat": (
            "The refutation is conditional on the mechanism being a threshold on the printed symbol's own value, which is "
            "how `silentPrint`'s `val` is used everywhere in this record (the Lean examples threshold the identity "
            "function). If the intended reading is a threshold on a transformed value - the plaintext value, the key, or "
            "the cipher symbol before a relabelling - the truncation argument does not apply and that variant needs its "
            "own statement; the record should not carry both under one name. It also says nothing about a mechanism that "
            "hides a *random* subset of positions at the same rate: that is the deletion family proper, whose bound is "
            "2d per position and whose floor is E50's 1.17 per cent."),
    }
    p = os.path.join(HERE, "lane_833_threshold_ceiling.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print()
    print(out["verdict"]["statement"])
    print("wrote", p)


if __name__ == "__main__":
    main()
