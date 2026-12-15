"""Is the step stream iid?  The chain reading makes that the decisive question, and it was never asked.

`lane_843` established that under the chain reading the keystream is observable - s_i = (c_i - c_(i-1)) mod 29 - so every question about
the key becomes a question about the step stream, and the cheapest such question is whether that stream has any structure at all.  The
ledger has tested the step against the *previous rune* (chi-square 801.4 on 784, `K-STAT-52`) and against itself at periods 1..4 000
(`K-STAT-53`), but never against the *previous step*: a keystream that remembers its own last draw - a lagged generator, a Markov step, a
short recurrence - is invisible to both of those tests, and it is exactly what the chain reading puts in front of us.

Three instruments, each measured on plants before it is trusted:

  * the 29x29 contingency of (s_i, s_(i+L)) for L = 1..8, against independence: a Markov memory of any order up to 8;
  * the adjacent-equal rate, s_i == s_(i+L), against 1/29;
  * the compressed length of the step stream against its own shuffles - a detector with no model at all, which is worth having because it
    can see serial structure that no contingency table names.

  python3 analysis/lane_845_step_iid.py
"""
import io
import json
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
LAGS = range(1, 9)
SHUFFLES = 200


def page_steps(pg):
    return [np.diff(np.asarray(p, dtype=np.int64)) % N for p in pg]


def markov(steps, lag):
    """chi-square of (s_i, s_(i+lag)) against independence, pairs taken inside pages so a page break is not a pair."""
    table = np.zeros((N, N), dtype=np.int64)
    for s in steps:
        if len(s) <= lag:
            continue
        a, b = s[:-lag], s[lag:]
        np.add.at(table, (a, b), 1)
    total = table.sum()
    if total == 0:
        return None
    row = table.sum(axis=1, keepdims=True).astype(float)
    col = table.sum(axis=0, keepdims=True).astype(float)
    exp = row @ col / total
    ok = exp > 0
    chi2 = float(((table - exp)[ok] ** 2 / exp[ok]).sum())
    dof = int(ok.sum()) - (int((table.sum(axis=1) > 0).sum()) - 1) - (int((table.sum(axis=0) > 0).sum()) - 1) - 1
    return {"lag": lag, "pairs": int(total), "chi2": chi2, "dof": dof,
            "z": (chi2 - dof) / (2.0 * dof) ** 0.5 if dof > 0 else 0.0}


def adjacent_equal(steps, lag):
    hits = pairs = 0
    for s in steps:
        if len(s) <= lag:
            continue
        hits += int((s[:-lag] == s[lag:]).sum())
        pairs += len(s) - lag
    return {"lag": lag, "hits": hits, "pairs": pairs, "rate": hits / pairs if pairs else 0.0}


def compression(steps, shuffles=SHUFFLES, seed=7):
    """Compressed length of the step stream against shuffles of itself: structure makes it shorter, not longer."""
    flat = np.concatenate(steps)
    raw = flat.astype(np.uint8).tobytes()
    obs = len(zlib.compress(raw, 9))
    rng = np.random.default_rng(seed)
    sims = []
    for _ in range(shuffles):
        sims.append(len(zlib.compress(rng.permutation(flat).astype(np.uint8).tobytes(), 9)))
    a = np.asarray(sims, dtype=float)
    return {"observed": obs, "shuffled_mean": float(a.mean()), "shuffled_sd": float(a.std(ddof=1)),
            "z": (obs - a.mean()) / a.std(ddof=1) if a.std(ddof=1) > 0 else 0.0}


def report(tag, steps, quiet=False):
    mk = [markov(steps, L) for L in LAGS]
    mk = [m for m in mk if m]
    ae = [adjacent_equal(steps, L) for L in (1, 2, 3, 5)]
    cp = compression(steps)
    out = {"markov": mk, "adjacent_equal": ae, "compression": cp,
           "max_markov_z": max(m["z"] for m in mk) if mk else 0.0,
           "max_adjacent_excess": max(a["rate"] - 1.0 / N for a in ae)}
    if not quiet:
        print("%-18s markov max z %6.2f (lag %d) | adjacent-equal best %.5f vs %.5f | compressed %d vs %d (z %5.2f)"
              % (tag, out["max_markov_z"], max(mk, key=lambda m: m["z"])["lag"] if mk else 0,
                 max(a["rate"] for a in ae), 1.0 / N, cp["observed"], int(cp["shuffled_mean"]), cp["z"]))
    return out


def main():
    runes, pg = load()
    steps = page_steps(pg)
    print("canonical: %d steps from %d runes in %d pages\n" % (sum(len(s) for s in steps), len(runes), len(pg)))

    out = {"steps": int(sum(len(s) for s in steps)), "lags": list(LAGS)}

    # plants first: an instrument whose power is unknown cannot carry a negative
    rng = np.random.default_rng(41)
    n = sum(len(s) for s in steps)
    iid = rng.integers(0, N, size=n)
    zero = rng.random(n) < 0.00667
    iid = np.where(zero, 0, iid)
    markov_plant = np.empty(n, dtype=np.int64)
    markov_plant[0] = iid[0]
    for i in range(1, n):
        markov_plant[i] = markov_plant[i - 1] if rng.random() < 0.25 else rng.integers(0, N)
    periodic = np.tile(rng.integers(0, N, size=37), n // 37 + 1)[:n]

    out["plants"] = {}
    for tag, s in (("iid", iid), ("markov_0.25", markov_plant), ("periodic_37", periodic)):
        out["plants"][tag] = report("plant " + tag, [s])

    # the corpus
    out["corpus"] = report("corpus", steps)

    with io.open(os.path.join(HERE, "lane_845_step_iid.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_845_step_iid.json")


if __name__ == "__main__":
    main()
