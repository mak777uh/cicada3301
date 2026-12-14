"""The one-degree-of-freedom alternative to free-form segmentation.

lane_753 closed change-point segmentation for this corpus: at 86 doublets the detector cannot see even a five-fold planted contrast, and a
free-form segmentation pays a multiple-comparison cost that 86 events cannot afford. But a *fixed predictor* costs one degree of freedom,
and one degree of freedom is exactly what 86 events can test.

The candidate predictor is the F-rune (index 0), the rune that marks word boundaries in the plaintext. If the suppression of adjacent
repeats is produced by key or plaintext structure rather than by one global coin, then regions where F is dense - many short words, many
boundaries - are the natural place for the rate to move. This is a real prediction: it is fixed before the data speak, it has one
parameter, and it is falsifiable.

The test is a Poisson score statistic across windows: window i holds L_i pairs, d_i doublets and f_i F-runes; under the null the doublet
rate is constant, and the score for a slope on the standardised F density is U = sum x_i (d_i - L_i l0) with variance l0 sum L_i x_i^2.

Power is measured first, on chains where the rejection strength is deliberately coupled to the preceding window's F density with
strength k. If the test cannot see a coupling as strong as any mechanism would need to produce, a null result on the corpus is
uninformative and this note says so instead of reporting a negative.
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
W = 250          # window length in runes
F_RUNE = 0
CHAINS = 200


def repeat_weights(pk):
    z = 1.0 - (1.0 - pk) / N
    return (pk / N) / z, 1.0 / (N - 1)


def sim(n, p_at, seed):
    r = random.Random(seed)
    wcache = {}
    out = [r.randrange(N)]
    ap = out.append
    p = p_at(0)
    for i in range(1, n):
        if i % W == 0:
            p = p_at(i)
        pk = p
        key = pk
        if key not in wcache:
            wcache[key] = repeat_weights(pk)
        a, s = wcache[key]
        u = r.random()
        prev = out[-1]
        ap(prev if u < a else int((prev + 1 + (u - a) * s * (N - 1)) % N))
    return out


def windows(stream):
    n = len(stream)
    rows = []
    for lo in range(0, n - W + 1, W):
        seg = stream[lo:lo + W]
        d = sum(1 for i in range(1, W) if seg[i] == seg[i - 1])
        f = sum(1 for x in seg if x == F_RUNE)
        rows.append((d, f, W - 1))
    return rows


def score_z(rows):
    tot_pairs = sum(r[2] for r in rows)
    tot_d = sum(r[0] for r in rows)
    l0 = tot_d / tot_pairs
    fr = [r[1] / r[2] for r in rows]
    m = statistics.mean(fr)
    sd = statistics.pstdev(fr)
    if sd == 0:
        return 0.0
    u = 0.0
    var = 0.0
    for d, f, L in rows:
        x = ((f / L) - m) / sd
        u += x * (d - L * l0)
        var += L * x * x * l0
    return u / math.sqrt(var) if var > 0 else 0.0


def sim_rate_leaves(n, rates, seed):
    """generate a chain whose rejection strength in window j is rates[j]"""
    r = random.Random(seed)
    wcache = {}
    out = [r.randrange(N)]
    ap = out.append
    cur = rates[0]
    for i in range(1, n):
        w = i // W
        if w < len(rates) and rates[w] != cur:
            cur = rates[w]
        key = cur
        if key not in wcache:
            wcache[key] = repeat_weights(cur)
        a, s_ = wcache[key]
        u = r.random()
        prev = out[-1]
        ap(prev if u < a else int((prev + 1 + (u - a) * s_ * (N - 1)) % N))
    return out


def F_density_per_window(stream):
    return [sum(1 for x in stream[lo:lo + W] if x == F_RUNE) / float(W)
            for lo in range(0, len(stream) - W + 1, W)]


def sim_struct(n, state_at, seed):
    """a chain in which the F weight and the rejection strength are driven by one latent section label - the alternative hypothesis
    the covariate test is aimed at: structure that raises F density and doublet rate together"""
    r = random.Random(seed)
    out = [r.randrange(N)]
    ap = out.append
    cur = state_at(0)
    for i in range(1, n):
        cur = state_at(i)
        wF, pk = cur
        prev = out[-1]
        while True:
            u = r.random()
            y = F_RUNE if u < wF else (1 + int((u - wF) / (1 - wF) * (N - 1)))
            if y == prev and r.random() > pk:
                continue
            break
        ap(y)
    return out


def plant_rates(fd, p0, k):
    """rejection strength in window j follows the *reference* F density of that window: the coupling the test is aimed at"""
    m, sd = statistics.mean(fd), statistics.pstdev(fd)
    if sd == 0:
        return [p0] * len(fd)
    out = []
    for x in fd:
        zf = max(-2.0, min(2.0, (x - m) / sd))
        out.append(min(0.85, max(0.01, p0 * (1.0 + k * zf))))
    out.append(out[-1])
    return out


def main():
    stream = nc.unsolved()
    n = len(stream)
    rows = windows(stream)
    rate = 1.0 * sum(1 for i in range(1, n) if stream[i] == stream[i - 1]) / (n - 1)
    p0 = N * rate / (1 - rate)
    print("%d runes, %d windows of %d, %d doublets, p_keep-equiv %.3f" % (n, len(rows), W, sum(r[0] for r in rows), p0))
    obs = score_z(rows)
    print("corpus score z = %+.2f  (F density %.3f %%, sd across windows %.4f)"
          % (obs, 100.0 * statistics.mean(r[1] / r[2] for r in rows),
             statistics.pstdev([r[1] / r[2] for r in rows])))

    nulls = [score_z(windows(sim(n, lambda i: p0, 60000 + s))) for s in range(CHAINS)]
    mu, sd = statistics.mean(nulls), statistics.pstdev(nulls)
    reach = sum(1 for x in nulls if x >= obs)
    print("null: %+.2f +- %.2f   z = %+.2f   p_emp = %.4f   (%d chains)" % (mu, sd, (obs - mu) / sd,
                                                                           (reach + 1.0) / (CHAINS + 1.0), CHAINS))
    bar = sorted(nulls)[int(0.95 * len(nulls))]
    print("one-sided 5 %% bar: z >= %.2f\n" % bar)

    PLANT_CHAINS = 100
    SEC = 500
    PLANTS = {"strong": ((0.060, 0.34), (0.020, 0.10)),
              "medium": ((0.045, 0.24), (0.028, 0.15)),
              "weak": ((0.040, 0.20), (0.032, 0.17))}
    power = {}
    for name, (hi, lo) in PLANTS.items():
        kinds = {"H": hi, "L": lo}
        zs = []
        for s in range(PLANT_CHAINS):
            def state(i, sec=SEC, kk=kinds):
                return kk["H" if (i // sec) % 2 == 0 else "L"]
            zs.append(score_z(windows(sim_struct(n, state, 81000 + s))))
        det = sum(1 for z in zs if z >= bar) / PLANT_CHAINS
        power[name] = {"high": hi, "low": lo, "section_len": SEC, "power": det, "mean_z": statistics.mean(zs)}
        print("plant %-6s (F weight %.3f/%.3f, p_keep %.2f/%.2f): mean z %+.2f, detection rate %.2f"
              % (name, hi[0], lo[0], hi[1], lo[1], power[name]["mean_z"], det))

    json.dump({"runes": n, "window": W, "p_global": p0, "corpus_score_z": obs,
               "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd,
               "p_emp": (reach + 1.0) / (CHAINS + 1.0), "bar_5pct": bar,
               "windows_rows": rows, "plant_power": power},
              open(os.path.join(HERE, "lane_754_doublet_F_covariate.json"), "w"), indent=1)
    print("\nwrote lane_754_doublet_F_covariate.json")


if __name__ == "__main__":
    main()
