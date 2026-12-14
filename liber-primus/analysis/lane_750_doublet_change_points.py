"""The decisive test the note asks for: are there doublet-density regimes, and can this data see one at all?

The note proposes segmenting the book by doublet-density regime and warns, correctly, that without a plant calibration a result is
"unknown" rather than negative or positive. This lane does exactly that, in the order it prescribes:

  1. **Power first.** Simulate chains whose rejection strength changes across five known sections and run the detector on them. If the
     detector cannot find planted boundaries at this event count (86 doublets), then no boundary found in the corpus means anything,
     and none found *absent* in the corpus means anything either.
  2. **False-boundary rate.** Run the same detector on constant-p chains and record how many boundaries it invents. That number is the
     bar the corpus has to beat.
  3. **Only then the corpus.** Report the boundaries it finds, their likelihood ratios, and whether they coincide with page
     boundaries - which are so numerous (55 pages over 86 events) that coincidence is the default, not evidence.

The detector is binary segmentation on a Poisson process: doublets are rare events at positions along the rune stream, so "rate
changes" is the right model, and a split's statistic is the log-likelihood ratio of two rates against one.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lib_numchannel as nc  # noqa: E402

N = 29
CHAINS = 300
MIN_EVENTS = 4          # a segment must hold at least this many doublets to be worth splitting


def events_from(stream):
    return [i for i in range(1, len(stream)) if stream[i] == stream[i - 1]]


def poisson_llr(ev, lo, hi, split):
    """log-likelihood ratio for one rate below `split` and another above, against a single rate over [lo, hi)"""
    n = hi - lo
    if n <= 1:
        return 0.0
    k1 = sum(1 for e in ev if lo <= e < split)
    k2 = sum(1 for e in ev if split <= e < hi)
    k = k1 + k2
    if k < MIN_EVENTS or k1 == 0 or k2 == 0:
        return 0.0
    l1, l2 = split - lo, hi - split
    return (k1 * math.log(k1 / l1) + k2 * math.log(k2 / l2) - k * math.log(k / n))


def best_split(ev, lo, hi):
    best, where = 0.0, None
    for split in range(lo + 2, hi - 1):
        v = poisson_llr(ev, lo, hi, split)
        if v > best:
            best, where = v, split
    return best, where


def segment(ev, lo, hi, bar, out, depth=0):
    if depth > 6:
        return
    v, where = best_split(ev, lo, hi)
    if where is None or v < bar:
        return
    out.append((where, v))
    segment(ev, lo, where, bar, out, depth + 1)
    segment(ev, where, hi, bar, out, depth + 1)


def sim(n, p_by_pos, seed):
    r = random.Random(seed)
    out = [r.randrange(N)]
    for i in range(1, n):
        pk = p_by_pos(i)
        prev = out[-1]
        while True:
            y = r.randrange(N)
            if y == prev and r.random() > pk:
                continue
            break
        out.append(y)
    return out


def calibrate_bar(n, p_const):
    """the bar is the 95th percentile of the largest LLR a constant-rate chain produces: the false-boundary control"""
    maxima = []
    for s in range(CHAINS):
        st = sim(n, lambda i: p_const, 9000 + s)
        ev = events_from(st)
        if len(ev) < MIN_EVENTS:
            continue
        maxima.append(best_split(ev, 0, n)[0])
    maxima.sort()
    bar = maxima[int(0.95 * len(maxima))]
    return bar, len(maxima)


def main():
    stream = nc.unsolved()
    n = len(stream)
    ev = events_from(stream)
    rate = len(ev) / (n - 1)
    p_const = N * rate / (1 - rate)
    print("corpus: %d runes, %d doublets, p_keep-equivalent %.3f" % (n, len(ev), p_const))

    bar, nchains = calibrate_bar(n, p_const)
    print("false-boundary bar (95th pct of max LLR on %d constant-rate chains): %.2f" % (nchains, bar))

    # plant: five sections with different rejection strength, boundaries known
    sections = [(0.00, 0.06), (0.20, 0.34), (0.40, 0.10), (0.60, 0.40), (0.80, 0.16)]
    bounds_true = [int(f * n) for f, _ in sections[1:]]
    found, total_found = [], 0
    for s in range(60):
        def p_at(i):
            for f, pk in sections:
                if i >= f * n:
                    cur = pk
            return cur
        st = sim(n, p_at, 11000 + s)
        e2 = events_from(st)
        hits = []
        segment(e2, 0, n, bar, hits)
        positions = [h[0] for h in hits]
        total_found += len(positions)
        found.append(sum(1 for b in bounds_true if any(abs(p - b) <= 0.03 * n for p in positions)) / len(bounds_true))
    print("plant power: mean fraction of the 4 boundaries recovered = %.2f (sd %.2f); boundaries invented per chain %.1f"
          % (sum(found) / len(found), (sum((x - sum(found) / len(found)) ** 2 for x in found) / len(found)) ** 0.5,
             total_found / 60.0))

    # corpus
    hits = []
    segment(ev, 0, n, bar, hits)
    hits.sort()
    print("\ncorpus boundaries at the same bar: %d" % len(hits))
    for where, v in hits:
        print("   rune %5d  LLR %.2f  (%.1f %% into the stream)" % (where, v, 100 * where / n))

    pages = nc.segments()[:55]
    page_bounds, acc = [], 0
    for p_ in pages[:-1]:
        acc += len(p_)
        page_bounds.append(acc)
    near = [min((abs(b - w), b) for b in page_bounds) for w, _ in hits] if hits else []
    print("nearest page boundary: %s" % ", ".join("%d runes" % d for d, _ in near))

    out = {"runes": n, "doublets": len(ev), "p_const": p_const, "false_boundary_bar": bar,
           "plant": {"sections": sections, "boundaries_true": bounds_true,
                     "mean_recovered_fraction": sum(found) / len(found),
                     "boundaries_invented_per_chain": total_found / 60.0},
           "corpus_boundaries": [{"rune": w, "llr": v} for w, v in hits],
           "page_boundaries": page_bounds}
    json.dump(out, open(os.path.join(HERE, "lane_750_doublet_change_points.json"), "w"), indent=1)
    print("\nwrote lane_750_doublet_change_points.json")


if __name__ == "__main__":
    main()
