"""Lane 821 - the within-word lag-6 affine law, tested as a family rather than as a pick.

Another lab's record (RiskAverseTech/cicada-ioc, paused 2026-11-01) keeps two foreground
statistics beside the adjacent-repeat deficit: a within-word lag-5 equality excess and a
within-word lag-6 affine relation c = 24 - 2 c' (mod 29), quoted as 77 observed against 44
expected.  Lane 254 reproduced neither on our transcription, lane 254c showed the lag-5
excess is an artefact of the within-word shuffle null (z +1.63 against the global-shuffle
null that keeps the multiset, the word lengths and the absence of replacement, against
z +3.61 under the biased null), and this lane does the same job for the affine law.

Two things are wrong with quoting one affine constant against a per-relation expectation:

  * the expectation is a 1/29 rate, so 1228 pairs give ~42 hits at chance and a single
    relation is selected *after* looking at 812 of them (b in 1..28, a in 0..28, every
    affine bijection of Z29), so the right null is the distribution of the *maximum* z
    over the family, not the per-relation one;
  * the null must be unconditional - a shuffle inside a word samples without replacement
    from that word's own multiset, which is the same circularity lane 254c removed.

So: count every affine relation at lag 6, take the maximum standardised excess, and
compare it with the same maximum computed over global shuffles of the whole corpus
re-split by the same word lengths.  Where the observed maximum sits in that null
distribution is the only number that says whether a law is there.

    python3 analysis/lane_821_lag6_affine_max.py --trials 400 --out analysis/lane_821.json
"""
import argparse
import json
import os
import random

import numpy as np

LP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛠᛡᛢᛣᛥᛦᛧᛨᚴᛅ"
IDX = {r: i for i, r in enumerate(RUNES[:29])}
Q = 29


def words():
    raw = open(os.path.join(LP, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    out = []
    for seg in raw.split("%"):
        for line in seg.split("/"):
            for w in line.split("-"):
                s = "".join(c for c in w if c in IDX)
                if s:
                    out.append([IDX[c] for c in s])
    return out


def pairs_at(ws, lag):
    """(x, y) with y = w[i], x = w[i - lag], inside words only."""
    xs, ys = [], []
    for w in ws:
        for i in range(lag, len(w)):
            xs.append(w[i - lag])
            ys.append(w[i])
    return np.array(xs, dtype=np.int64), np.array(ys, dtype=np.int64)


AFF = [(b, a) for b in range(1, Q) for a in range(Q)]  # y = a + b x


def counts(xs, ys):
    """Hits for every affine relation, from the 29x29 joint table."""
    tab = np.bincount(xs * Q + ys, minlength=Q * Q).reshape(Q, Q)
    out = np.empty(len(AFF), dtype=np.int64)
    for j, (b, a) in enumerate(AFF):
        tgt = (a + b * np.arange(Q)) % Q
        out[j] = tab[np.arange(Q), tgt].sum()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lag", type=int, default=6)
    ap.add_argument("--trials", type=int, default=400)
    ap.add_argument("--seed", type=int, default=20261215)
    ap.add_argument("--out", default=os.path.join(LP, "analysis", "lane_821.json"))
    args = ap.parse_args()

    ws = words()
    lens = [len(w) for w in ws]
    stream = [c for w in ws for c in w]
    xs, ys = pairs_at(ws, args.lag)
    n = len(xs)
    obs = counts(xs, ys)

    rnd = random.Random(args.seed)
    allc = []
    for _ in range(args.trials):
        sh = stream[:]
        rnd.shuffle(sh)
        shw, pos = [], 0
        for L in lens:
            shw.append(sh[pos:pos + L])
            pos += L
        nx, ny = pairs_at(shw, args.lag)
        allc.append(counts(nx, ny))
    allc = np.array(allc)  # trials x relations
    mean = allc.mean(axis=0)
    sd = allc.std(axis=0, ddof=1)
    sd[sd == 0] = 1.0
    z = (obs - mean) / sd
    j = int(np.argmax(z))
    zmax = float(z[j])
    # The null that matters is the maximum *standardised* excess per shuffle, not the maximum
    # count: 812 relations each fluctuate, so the maximum of the family is what a pick after
    # looking is compared with.
    maxes = ((allc - mean) / sd).max(axis=1)
    null_max_mean = float(maxes.mean())
    null_max_sd = float(maxes.std(ddof=1))
    p = float((maxes >= zmax).sum() + 1) / (args.trials + 1)

    b, a = AFF[j]
    top = sorted(range(len(AFF)), key=lambda i: -z[i])[:5]
    print(f"lag {args.lag}: {n} within-word pairs, {len(AFF)} affine relations, "
          f"{args.trials} global-shuffle trials")
    print(f"chance per relation: {n/Q:.1f} hits ({100/Q:.2f} per cent)")
    print()
    print(f"{'relation':>16} {'obs':>5} {'%':>6} {'null':>9} {'z':>7}")
    for i in top:
        bb, aa = AFF[i]
        print(f"y={aa:2d}+{bb:2d}x{'':<3} {obs[i]:5d} {100.0*obs[i]/n:6.2f} "
              f"{mean[i]:6.1f}±{sd[i]:3.1f} {z[i]:+7.2f}")
    print()
    print(f"the other lab's constant (y = 24 - 2x, so a=24, b=27 mod 29): ", end="")
    i24 = AFF.index((27, 24))
    print(f"obs {obs[i24]} = {100.0*obs[i24]/n:.2f} per cent, "
          f"null {mean[i24]:.1f}±{sd[i24]:.1f}, z {z[i24]:+.2f}")
    print()
    print(f"family-wide: observed max z {zmax:+.2f} at y={a}+{b}x; "
          f"null max z {null_max_mean:+.2f}±{null_max_sd:.2f}")
    print(f"family-wide p (max-statistic): {p:.3f} over {args.trials} shuffles")

    rec = {
        "lag": args.lag,
        "pairs": n,
        "relations": len(AFF),
        "trials": args.trials,
        "seed": args.seed,
        "chance_per_relation": n / Q,
        "lab_constant": {"a": 24, "b": 28, "obs": int(obs[i24]),
                         "null_mean": float(mean[i24]), "null_sd": float(sd[i24]),
                         "z": float(z[i24])},
        "max_z": {"z": zmax, "a": a, "b": b, "obs": int(obs[j])},
        "null_max_z": {"mean": null_max_mean, "sd": null_max_sd},
        "p_max": p,
        "top5": [{"a": AFF[i][1], "b": AFF[i][0], "obs": int(obs[i]),
                  "z": float(z[i])} for i in top],
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
