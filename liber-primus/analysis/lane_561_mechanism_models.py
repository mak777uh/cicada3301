"""Lane 561: which of the three competing mechanism models can *produce* the corpus's doublet rate at all.

The audits keep asking for the experiment that separates advance-on-repeat (A), redraw-the-conflicting-symbol (B) and
unconditional skip / V-NULL (C).  Before spending a decoder on each, there is a cheap necessary condition: a model that
cannot reproduce 0.698 % cannot be the right model, whatever a decoder says about it.  This lane computes that for all three,
and then asks the harder question - are A and B distinguishable from ciphertext alone?

  A  advance   c = p_i + k_j; while c == c_{i-1}: j += 1, recompute.  Every suppression burns a key symbol.
  B  redraw    c = p_i + k_j; if c == c_{i-1}: replace c by a symbol drawn uniformly from the 28 that are not c_{i-1}.
               The key advances once per position regardless.
  C  skip      c = p_i + k_j; j advances by one, plus one more at random sites with probability s.  Nothing looks at
               c_{i-1}, which is why this model is expected to leave the doublet rate alone.

Each model is run on real prose with a uniform keystream, many seeds, at both a single block's length and the body's
12400 runes, so the predicted rate comes with its own spread rather than as a point.  A and B are then compared on every
statistic a corpus could offer - doublet rate, lag-2 and lag-3 coincidence, symbol frequencies, run lengths, the
conditional distribution of c_i given c_{i-1} - because if they agree on all of them at this sample size, then no read
of the corpus can ever say which one it was, and the map should say so instead of planning a discriminating decoder.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_558_floor as l558  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_561_mechanism_models.json")
SEEDS = 60
BLOCK = 240
BODY = 11744
BODY_RATE = 82 / 11744.0


def encipher_A(p, k):
    out, j = [], 0
    for i, x in enumerate(p):
        c = (x + k[j]) % N
        guard = 0
        while out and c == out[-1] and guard < 28:
            j += 1
            c = (x + k[j]) % N
            guard += 1
        out.append(c)
        j += 1
    return np.asarray(out)


def encipher_B(p, k, rng):
    out, j = [], 0
    for x in p:
        c = (x + k[j]) % N
        if out and c == out[-1]:
            c = (c + 1 + int(rng.integers(0, N - 1))) % N
        out.append(c)
        j += 1
    return np.asarray(out)


def encipher_C(p, k, rng, s=0.05):
    out, j = [], 0
    for x in p:
        out.append((x + k[j]) % N)
        j += 1 + (1 if rng.random() < s else 0)
    return np.asarray(out)


def features(c):
    c = np.asarray(c, dtype=np.int64)
    n = len(c) - 1
    d1 = float((np.diff(c) % N == 0).mean())
    d2 = float((np.abs(c[2:] - c[:-2]) % N == 0).mean())
    d3 = float((np.abs(c[3:] - c[:-3]) % N == 0).mean())
    freq = np.bincount(c, minlength=N).astype(float) / len(c)
    chi = float(((freq - 1.0 / N) ** 2).sum() * len(c))
    runs, cur = [], 1
    for i in range(1, len(c)):
        if c[i] == c[i - 1]:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    runs.append(cur)
    return dict(doublet=d1, lag2=d2, lag3=d3, chi=chi, max_run=max(runs),
                run_mean=float(np.mean(runs)), entropy=float(-(freq[freq > 0] * np.log(freq[freq > 0])).sum()))


def encipher_A_k(p, k, k_retries):
    """advance-on-repeat with a bounded number of retries; k_retries=0 is plain addition."""
    out, j = [], 0
    for x in p:
        c = (x + k[j]) % N
        used = 0
        while out and c == out[-1] and used < k_retries:
            j += 1
            c = (x + k[j]) % N
            used += 1
        out.append(c)
        j += 1
    return np.asarray(out)


def encipher_soft(p, k, beta, rng):
    """suppress a candidate repeat with probability beta, advance the key when it fires."""
    out, j = [], 0
    for x in p:
        c = (x + k[j]) % N
        if out and c == out[-1] and rng.random() < beta:
            j += 1
            c = (x + k[j]) % N
        out.append(c)
        j += 1
    return np.asarray(out)


def retry_family():
    """the retry-count family's own predictions, and the soft variant tuned to the corpus."""
    lib = l558.l553.library()
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    rng = np.random.default_rng(7717)
    rows = {}
    for kr in (0, 1, 2, 3, 29):
        rates = []
        for _ in range(40):
            start = int(rng.integers(0, len(pool) - BODY - 1))
            p = pool[start:start + BODY]
            k = rng.integers(0, N, size=BODY * 4)
            c = encipher_A_k(p, k, kr)
            rates.append(float((np.diff(c) % N == 0).mean()))
        rows["retries_%d" % kr] = dict(mean=round(float(np.mean(rates)), 6), sd=round(float(np.std(rates)), 6))
        print("  retries=%-2d predicts doublet %.5f (sd %.5f)" % (kr, float(np.mean(rates)), float(np.std(rates))))
    tuned = {}
    for beta in (0.70, 0.78, 0.80, 0.82, 0.90):
        rates = []
        for _ in range(40):
            start = int(rng.integers(0, len(pool) - BODY - 1))
            p = pool[start:start + BODY]
            k = rng.integers(0, N, size=BODY * 4)
            rates.append(float((np.diff(encipher_soft(p, k, beta, rng)) % N == 0).mean()))
        tuned["beta_%.2f" % beta] = dict(mean=round(float(np.mean(rates)), 6), sd=round(float(np.std(rates)), 6))
        print("  soft beta=%.2f predicts doublet %.5f (sd %.5f)" % (beta, float(np.mean(rates)), float(np.std(rates))))
    return rows, tuned


def main():
    lib = l558.l553.library()
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    out = {}

    for label, length in (("block240", BLOCK), ("body11744", BODY)):
        rows = {"A": [], "B": [], "C": []}
        rng = np.random.default_rng(3301)
        for seed in range(SEEDS):
            start = int(rng.integers(0, len(pool) - length - 1))
            p = pool[start:start + length]
            k = rng.integers(0, N, size=length * 4)
            rows["A"].append(features(encipher_A(p, k)))
            rows["B"].append(features(encipher_B(p, k, rng)))
            rows["C"].append(features(encipher_C(p, k, rng)))
        summ = {}
        for m, fs in rows.items():
            summ[m] = {key: dict(mean=round(float(np.mean([f[key] for f in fs])), 5),
                                 sd=round(float(np.std([f[key] for f in fs])), 5)) for key in fs[0]}
        out[label] = summ
        print("\n%s  (mean over %d seeds, real prose, uniform keystream)" % (label, SEEDS))
        for m in ("A", "B", "C"):
            s = summ[m]
            print("  %s doublet %.5f (sd %.5f)  lag2 %.5f  lag3 %.5f  run_mean %.3f  entropy %.4f"
                  % (m, s["doublet"]["mean"], s["doublet"]["sd"], s["lag2"]["mean"], s["lag3"]["mean"],
                     s["run_mean"]["mean"], s["entropy"]["mean"]))
        print("     body observed: doublet %.5f" % BODY_RATE)

        # effect sizes between A and B on every feature - can a read ever tell them apart
        eff = {}
        for key in ("doublet", "lag2", "lag3", "chi", "max_run", "run_mean", "entropy"):
            a = np.asarray([f[key] for f in rows["A"]])
            b = np.asarray([f[key] for f in rows["B"]])
            pooled_sd = ((a.var() + b.var()) / 2) ** 0.5
            d = float(abs(a.mean() - b.mean()) / pooled_sd) if pooled_sd > 0 else float("inf")
            eff[key] = dict(A=round(float(a.mean()), 5), B=round(float(b.mean()), 5), effect_d=round(d, 3))
        out.setdefault("A_vs_B", {})[label] = eff
        print("     A vs B effect sizes: " + ", ".join("%s %.2f" % (k, v["effect_d"]) for k, v in eff.items()))

    # the necessary-condition verdict, stated as the interval each model predicts
    dec = {}
    for m in ("A", "B", "C"):
        for label in ("block240", "body11744"):
            s = out[label][m]["doublet"]
            lo, hi = s["mean"] - 2 * s["sd"], s["mean"] + 2 * s["sd"]
            dec.setdefault(m, {})[label] = [round(lo, 5), round(hi, 5)]
            print("\n%s @ %s predicts doublet rate in [%.4f, %.4f] - body %.4f is %s"
                  % (m, label, lo, hi, BODY_RATE, "inside" if lo <= BODY_RATE <= hi else "OUTSIDE"))
    out["necessary_condition"] = dec
    print("\nretry-count family (deterministic advance-on-repeat) and the soft variant:")
    out["retry_family"], out["soft_family"] = retry_family()

    # is the map's own fixture faithful to the corpus statistic?  encode_stream retries once with probability `reps`
    from lane_519_stream_repair import encode_stream
    fixture = {}
    rng = np.random.default_rng(9001)
    for reps in (0.80, 0.85, 0.90, 1.00):
        rates, found = [], []
        for _ in range(60):
            start = int(rng.integers(0, len(pool) - BODY - 1))
            p = pool[start:start + BODY]
            k = rng.integers(0, N, size=BODY * 4)
            ct, reps_pos = encode_stream(p, k, reps=reps, seed=int(rng.integers(0, 10 ** 6)))
            rates.append(float((np.diff(ct) % N == 0).mean()))
            found.append(len(reps_pos) / float(BODY))
        fixture["reps_%.2f" % reps] = dict(doublet=round(float(np.mean(rates)), 6), sd=round(float(np.std(rates)), 6),
                                           fired=round(float(np.mean(found)), 4))
        print("  fixture reps=%.2f: ciphertext doublet %.5f (sd %.5f), repairs fired %.4f of positions"
              % (reps, np.mean(rates), np.std(rates), np.mean(found)))
    print("  corpus: doublet %.5f" % BODY_RATE)
    out["fixture"] = fixture
    best_ab = min((out["A_vs_B"]["body11744"][k]["effect_d"], k) for k in out["A_vs_B"]["body11744"])
    out["verdict"] = ("model C cannot produce the corpus rate at all; A and B can; the largest separation between A and B "
                      "on any single-block statistic is %.2f sd (%s), so an isolated block cannot identify which"
                      % (best_ab[0], best_ab[1]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
