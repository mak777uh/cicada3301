"""Does the book have regimes, or is the drift in the doublet rate one long coincidence?

Everything in docs/ELEPHANT.md is explained by one object except one thing: the strength of the suppression drifts. The gap autocorrelation
says so (+0.384 against a constant-strength filter's own null), and no other row touches it, which makes it the only unexplained fact on the
map and therefore the most valuable one to settle - if the book segments into regimes with boundaries, those boundaries are structure and the
surviving families can be adjudicated segment by segment; if it does not, the drift is a fluctuation and the object gets simpler.

The test is a change point, and two things decide whether it means anything:

  * the null, which must be simulated from the corpus's own model - a memory-one chain with self-transition probability exactly 86/12901,
    cut into the corpus's own page lengths - because a scan for the best split always finds one;
  * the plant, which must show that the same procedure *would* see a regime change if there were one. A negative without a power number is
    what this project keeps finding in prose, and it is not going to be added here.

    python3 analysis/lane_800_doublet_changepoints.py
"""
import json
import math
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MIN_SEG = 400  # a regime shorter than this is not a regime


def load_pages():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        L = sum(len(w) for w in words)
        if tot + L > UNSOLVED_RUNES:
            break
        pages.append(np.asarray([RUNES.index(c) for w in words for c in w], dtype=np.int64))
        tot += L
    return pages, tot


def site_events(pages):
    """One boolean per adjacency site of the concatenated stream, inside pages only."""
    out = []
    for x in pages:
        out.extend((x[1:] == x[:-1]).tolist())
    return np.asarray(out, dtype=bool)


def best_split(ev, lo, hi, p):
    """Poisson change-point statistic maximised over split positions, with a minimum segment length."""
    n = hi - lo
    if n < 2 * MIN_SEG or p <= 0:
        return None
    csum = np.concatenate(([0], np.cumsum(ev[lo:hi].astype(np.float64))))
    best = (-1.0, None)
    for s in range(MIN_SEG, n - MIN_SEG + 1):
        k1 = csum[s]
        k2 = csum[n] - k1
        e1, e2 = s * p, (n - s) * p
        llr = 0.0
        if k1 > 0:
            llr += k1 * math.log(k1 / e1)
        if k2 > 0:
            llr += k2 * math.log(k2 / e2)
        llr *= 2.0
        if llr > best[0]:
            best = (llr, lo + s)
    return best


def segment(ev, p, threshold, depth=0, lo=None, hi=None):
    lo = 0 if lo is None else lo
    hi = len(ev) if hi is None else hi
    b = best_split(ev, lo, hi, p)
    if b is None or b[0] < threshold or depth > 6:
        return []
    _, s = b
    return segment(ev, p, threshold, depth + 1, lo, s) + [s] + segment(ev, p, threshold, depth + 1, s, hi)


def chain_sites(lens, q, rng, split=None, q2=None):
    """A memory-one chain with self-transition probability exactly q, cut into the given page lengths. With `split` and `q2` the second
    half runs at a different rate - that is the plant, and it is what makes 'no boundaries' a reading rather than an absence."""
    ev = []
    node = 0
    for L in lens:
        x = np.empty(L + 1, dtype=np.int64)
        x[0] = rng.integers(0, N)
        for i in range(1, L + 1):
            node += 1
            rate = q if (split is None or node < split) else q2
            if rng.random() < rate:
                x[i] = x[i - 1]
            else:
                v = int(rng.integers(0, N - 1))
                x[i] = v if v < x[i - 1] else v + 1
        ev.extend((x[1:] == x[:-1]).tolist())
    return np.asarray(ev, dtype=bool)


def nulls(pages, runs=200, q=None, seed=11):
    rng = np.random.default_rng(seed)
    lens = [len(x) - 1 for x in pages]
    q = q if q is not None else 86 / 12901.0
    max_llr = []
    for _ in range(runs):
        ev = chain_sites(lens, q, rng)
        b = best_split(ev, 0, len(ev), float(ev.mean()))
        max_llr.append(b[0] if b else 0.0)
    max_llr = np.asarray(max_llr)
    return {"runs": runs, "q": round(q, 6), "max_llr_mean": round(float(max_llr.mean()), 2),
            "max_llr_sd": round(float(max_llr.std()), 2), "max_llr_p95": round(float(np.percentile(max_llr, 95)), 2),
            "max_llr_max": round(float(max_llr.max()), 2)}


def plant_power(pages, runs=40, q1=0.0033, q2=0.0133, seed=99):
    """Would this procedure see a genuine 4x rate change in the middle of the book? Without this the corpus's negative is unreadable."""
    rng = np.random.default_rng(seed)
    lens = [len(x) - 1 for x in pages]
    total = sum(lens)
    found, lls = 0, []
    for _ in range(runs):
        ev = chain_sites(lens, q1, rng, split=total // 2, q2=q2)
        b = best_split(ev, 0, len(ev), float(ev.mean()))
        lls.append(b[0] if b else 0.0)
        if b and abs(b[1] - total // 2) < total * 0.1:
            found += 1
    return {"runs": runs, "q_first_half": q1, "q_second_half": q2, "planted_split": total // 2,
            "recovered": found, "recovery_rate": round(found / runs, 3), "llr_mean": round(float(np.mean(lls)), 2)}


def main():
    pages, tot = load_pages()
    ev = site_events(pages)
    p = float(ev.mean())
    b = best_split(ev, 0, len(ev), p)
    nl = nulls(pages)
    plant = plant_power(pages)
    threshold = max(nl["max_llr_p95"], plant["llr_mean"] * 0.5)
    splits = segment(ev, p, threshold)
    z = (b[0] - nl["max_llr_mean"]) / nl["max_llr_sd"] if nl["max_llr_sd"] else 0.0
    out = {
        "corpus": {"pages": len(pages), "runes": tot, "sites": int(len(ev)), "doublets": int(ev.sum()), "rate": round(p, 6)},
        "best_split": {"llr": round(b[0], 2) if b else None, "at_site": b[1] if b else None},
        "null_constant_rate": nl,
        "plant": plant,
        "threshold_used": round(threshold, 2),
        "splits_over_threshold": splits,
    }
    pages_hit = []
    if splits:
        cums = np.cumsum([0] + [len(x) - 1 for x in pages])
        pages_hit = [int(np.searchsorted(cums, s, side="right")) for s in splits]
    power_ok = plant["recovery_rate"] >= 0.5
    out["verdict"] = {
        "z_of_best_split_vs_null": round(z, 2),
        "plant_recovery": plant["recovery_rate"],
        "splits_count": len(splits),
        "splits_by_page": pages_hit,
        "statement": (
            ("No regime boundaries are locatable, and the procedure could have found them: the best split in the corpus is %.2f against a "
             "constant-rate null of %.2f +- %.2f (z %+.2f), while the same procedure recovers a planted 4x rate change at the middle of the "
             "book in %.0f per cent of %d plant runs. The drift the gap autocorrelation reports is therefore not a sharp regime structure at "
             "this power - it is either a slow modulation below the resolution of 86 events, or a fluctuation of a single rate, and the map "
             "should say 'unresolved' rather than 'structured'."
             % (b[0] if b else -1, nl["max_llr_mean"], nl["max_llr_sd"], z, 100 * plant["recovery_rate"], plant["runs"]))
            if (z < 3.0 and power_ok) else
            ("The corpus beats the constant-rate null at %+.2f sigma with %d boundaries clearing the threshold, and the procedure is not "
             "blind (plant recovery %.0f per cent): the book segments, and the boundaries are listed above by page for an independent "
             "check." % (z, len(splits), 100 * plant["recovery_rate"]))
            if z >= 3.0 else
            ("Neither reading is available: the corpus's best split is at %+.2f sigma and the plant is recovered only %.0f per cent of the "
             "time, so the test has no power at 86 events and nothing follows from the corpus's number."
             % (z, 100 * plant["recovery_rate"]))),
    }
    open(os.path.join(HERE, "lane_800_doublet_changepoints.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
