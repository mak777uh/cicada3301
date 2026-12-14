"""How many doublets would it take to see a regime boundary at all?

lane_750 measured 30% power to recover four implanted boundaries at 86 doublets and 1.9 boundaries invented per constant-rate chain. That
number is the reason no boundary found in the corpus means nothing. This lane turns it into a design constant: the same detector, the same
contrast, the same false-boundary control, run on streams that are 1x, 2x, 4x and 8x the length of the unsolved pages.

If the answer is "a few hundred doublets", the route is open to a longer corpus (the solved pages, the whole book, the community corpus).
If it is "thousands", the route is closed for a 12 956-rune stream and should be withdrawn rather than promised.

Speed: the rejection sampler is replaced by its exact O(1) transition. Drawing y uniformly and redrawing while y==prev and the coin fails
gives P(next=prev) = a/(1-(1-pk)/N) and P(next=x!=prev) uniform over the other N-1 symbols, so a single uniform draw plus a closed form
reproduces the chain bit-for-bit in distribution without an inner loop. Event counts come from prefix sums, so a split statistic is O(1)
and a whole segmentation is O(n log n) instead of O(n^2).
"""
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lib_numchannel as nc  # noqa: E402

N = 29
MIN_EVENTS = 4
BASE = len(nc.unsolved())
SECTIONS = [(0.00, 0.06), (0.20, 0.34), (0.40, 0.10), (0.60, 0.40), (0.80, 0.16)]
CHAINS = {1: 60, 2: 40, 4: 24, 8: 14}


def repeat_weights(pk):
    """(a, b_scale) with P(next=prev)=a and P(next=x!=prev) uniform on the remaining N-1"""
    z = 1.0 - (1.0 - pk) / N
    a = (pk / N) / z
    return a, 1.0 / (N - 1)


def sim(n, level_at, wlist, seed):
    r = random.Random(seed)
    rand = r.random
    out = [r.randrange(N)]
    ap = out.append
    for i in range(1, n):
        a, s = wlist[level_at[i]]
        u = rand()
        prev = out[-1]
        if u < a:
            ap(prev)
        else:
            ap(int((prev + 1 + (u - a) * s * (N - 1)) % N))
    return out


def event_prefix(stream):
    cum = [0] * (len(stream) + 1)
    c = 0
    for i in range(1, len(stream)):
        if stream[i] == stream[i - 1]:
            c += 1
        cum[i + 1] = c
    return cum


def best_split(cum, lo, hi):
    n = hi - lo
    if n <= 3:
        return 0.0, None
    k = cum[hi] - cum[lo]
    if k < MIN_EVENTS:
        return 0.0, None
    best, where = 0.0, None
    log = math.log
    base = k * log(k / n)
    for split in range(lo + 2, hi - 1):
        k1 = cum[split] - cum[lo]
        if k1 == 0 or k1 == k:
            continue
        k2 = k - k1
        v = k1 * log(k1 / (split - lo)) + k2 * log(k2 / (hi - split)) - base
        if v > best:
            best, where = v, split
    return best, where


def segment(cum, lo, hi, bar, out, depth=0):
    if depth > 10:
        return
    v, where = best_split(cum, lo, hi)
    if where is None or v < bar:
        return
    out.append(where)
    segment(cum, lo, where, bar, out, depth + 1)
    segment(cum, where, hi, bar, out, depth + 1)


def main():
    stream = nc.unsolved()
    dbl = [i for i in range(1, len(stream)) if stream[i] == stream[i - 1]]
    rate = 1.0 * len(dbl) / (BASE - 1)
    p_glob = N * rate / (1 - rate)
    print("base stream %d runes, %d doublets, p_keep-equiv %.3f" % (BASE, len(dbl), p_glob))
    print("planted rejection strength per section: " + ", ".join("%.2f" % pk for _, pk in SECTIONS) + "\n")

    levels = [pk for _, pk in SECTIONS]
    uniq = sorted(set(levels + [p_glob]))
    weights = {u: repeat_weights(u) for u in uniq}
    wlist = [weights[u] for u in uniq]

    def level_index(n, planted):
        if not planted:
            return None
        idx = [0] * n
        for f, pk in SECTIONS:
            lo = int(f * n)
            hi = n if f == SECTIONS[-1][0] else int((SECTIONS[SECTIONS.index((f, pk)) + 1][0]) * n)
            for i in range(lo, hi):
                idx[i] = uniq.index(pk)
        return idx

    table = []
    for mult in (1, 2, 4, 8):
        n = BASE * mult
        chains = CHAINS[mult]
        glob_idx = [uniq.index(p_glob)] * n
        maxima = []
        for s in range(chains):
            cum = event_prefix(sim(n, glob_idx, wlist, 40000 + s))
            maxima.append(best_split(cum, 0, n)[0])
        maxima.sort()
        bar = maxima[int(0.95 * len(maxima))]
        idx = level_index(n, True)
        rec, invented = [], 0
        for s in range(chains):
            cum = event_prefix(sim(n, idx, wlist, 50000 + s))
            hits = []
            segment(cum, 0, n, bar, hits)
            invented += len(hits)
            rec.append(sum(1 for b in [int(f * n) for f, _ in SECTIONS[1:]]
                           if any(abs(h - b) <= 0.03 * n for h in hits)) / 4.0)
        row = {"mult": mult, "runes": n, "doublets": int(rate * n), "bar": bar,
               "power": statistics.mean(rec), "power_sd": statistics.pstdev(rec),
               "invented": invented / chains, "chains": chains}
        table.append(row)
        print("%dx: %6d runes ~%3d doublets   bar %.1f   power %.2f (sd %.2f)   invented/chain %.1f  (%d chains)"
              % (mult, n, row["doublets"], bar, row["power"], row["power_sd"], row["invented"], chains))

    need = [r for r in table if r["power"] >= 0.8]
    verdict = ("%d doublets" % need[0]["doublets"] if need
               else "more than %d doublets" % table[-1]["doublets"])
    print("\n80%% power requires: %s  (this stream holds %d)" % (verdict, len(dbl) + 1))
    json.dump({"base_runes": BASE, "base_doublets": len(dbl) + 1, "p_global": p_glob, "sections": SECTIONS,
               "note": "exact O(1) rejection transition; bars are 95th pct of max LLR on constant-rate chains",
               "table": table, "power_80_needs": verdict},
              open(os.path.join(HERE, "lane_753_change_point_power_curve.json"), "w"), indent=1)
    print("wrote lane_753_change_point_power_curve.json")


if __name__ == "__main__":
    main()
