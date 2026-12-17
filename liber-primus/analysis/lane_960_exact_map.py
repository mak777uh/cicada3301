"""Lane 960 - the exact decoder for autokey with repair, and what it says about the corpus.

Lane 957 recorded `K-STAT-97`: autokey composed with the repair rule is *open in
the strong sense* - no screen in this tree can see it, and the decoder this ledger
has (the 29-candidate one) recovers the true plaintext in 0 of 6 plants. Lane 958
then built a beam search over the repair decisions and measured why a beam is the
wrong instrument here: the truth stays inside a wide beam (agreement above 0.94 at
width 256) but never wins, because the number of live alternatives grows with every
repaired position and a width-256 beam has to commit at each of them.

A beam is not needed. The whole transition of this class is local: the chain at
position i reads p_{i-d}, the letter model reads the last two runes, and the repair
decision reads nothing but those same values. So the search state is the last
`max(d, 2)` plaintext runes - 29^2 = 841 states at lag 1 and 2, 29^3 = 24 389 at lag
3 - and an exact Viterbi pass over that state space finds the true MAP plaintext
instead of approximating it. Nothing about the class is outside the reach of this
instrument:

    score(s) = sum_i [ log P(p_i | p_{i-2}, p_{i-1})       the author-anchored letter model
                     + log(1-rate)    if p_i = +-(c_i - p_{i-d})    the chain holds
                     + log(rate/28)   otherwise                     this position was repaired ]

where `rate` is not a free hyperparameter: the corpus's own doublet rate fixes the
keep probability of the repair rule (q = 29 * 86/12 955), so rate = (1-q)/29 = 2.78
per cent of positions.

Two questions, in the order the queue asks them.

1. **Is the instrument honest?** Plant a page under the construction, exactly as
   lane 957 does, and check whether the exact decoder returns the plaintext it was
   given. A decoder that cannot recover a plant has no authority over a negative.
2. **What does it say about the real corpus?** Run it on the 12 956 runes. If the
   class holds, the MAP plaintext is the book; if the class does not, the best
   plaintext under the construction is arbitrary fluent runes, and its own letter
   score places it near noise - one number, the same instrument, no appeal.

This is also the cheapest thing in the queue: measured, not estimated, over the
full page.

    python analysis/lane_960_exact_map.py
"""

import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_960_exact_map.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402

N = 29
PAD = 29
SEED = 20260103


def viterbi_map(c, d, sign, lm, rate, truth=None):
    """Exact MAP plaintext for c = p +- p_{i-d} under the repair rule; full DP, no beam."""
    L = max(d, 2)
    n = len(c)
    S = (N + 1) ** L
    B = N + 1
    idx = np.arange(S)
    src = (idx // B ** (d - 1)) % B                    # the rune the chain reads, p_{i-d}
    ctxrow = ((idx // B) % B) * B + (idx % B)          # the letter model's two-rune context
    log3flat = lm.log3.reshape(B * B, N)
    log_chain = math.log(1.0 - rate)
    log_free = math.log(rate / (N - 1))
    log_flat = -math.log(N)
    x = np.arange(N)

    score = np.full(S, -np.inf)
    score[int(sum(PAD * B ** k for k in range(L)))] = 0.0     # the all-PAD start state
    back = np.zeros((n, S), dtype=np.int8)
    reachable = idx[(idx % B) < N]                     # states a transition can land in
    t0 = time.time()
    for i in range(n):
        valid = src < PAD
        chain = np.where(valid, (c[i] - sign * src) % N, -1)
        hit = (x[None, :] == chain[:, None]) & valid[:, None]
        cost = np.where(hit, log_chain, log_free)
        cost[~valid] = log_flat
        tot = score[:, None] + log3flat[ctxrow] + cost
        block = tot.reshape(B, S // B, N)              # (oldest digit, rest, this rune)
        pick = np.argmax(block, axis=0)
        back[i][reachable] = pick.ravel()
        best = np.take_along_axis(block, pick[None, :, :], axis=0)[0]
        newscore = np.full((S // B, B), -np.inf)
        newscore[:, :N] = best
        score = newscore.ravel()
        # the new index rest * B + x already encodes the last L runes: no table to shift
    dt = time.time() - t0

    s = int(np.argmax(score))
    out = np.empty(n, dtype=np.int64)
    for i in range(n - 1, -1, -1):
        out[i] = s % B
        s = int(back[i, s]) * (S // B) + s // B
    stat = {"positions": n, "states": S, "seconds": round(dt, 3),
            "state_updates": int(n * S),
            "updates_per_second": int(n * S / max(1e-9, dt)),
            "final_score": round(float(np.max(score)), 1)}
    if truth is not None:
        stat["agreement"] = round(float((out == truth).mean()), 4)
        stat["exact"] = bool(np.array_equal(out, truth))
    return out, stat


def main():
    rng = np.random.default_rng(SEED)
    bl = D.author_blocks()
    ext = D.external_runes()
    names = list(bl)
    weight = 32.0                                     # chosen by lane 958's held-out sweep
    lm = D.LM().fit([(ext, 1.0)] + [(bl[k], weight) for k in names]).finish()
    q = D.CORPUS_DOUBLET * N
    rate = (1.0 / N) * (1.0 - q)
    print("letter model: %d runes of English, calibration %.3f nats/rune on the book's own English"
          % (len(ext), float(np.mean([lm.score(bl[k])[1] for k in names]))))
    print("repair channel: rate %.4f of positions, q %.4f" % (rate, q))

    # ---- 1. can the exact decoder recover its own plants?
    print("\nplants (1 200 runes each), exact Viterbi:")
    plants = []
    for d in (1, 2, 3):
        for name in ("solved_pages", "front_plain", "generated_markov"):
            truth = bl[name][:1200] if name != "generated_markov" else D.markov_sample(
                np.concatenate([bl[k] for k in names]), 1200, rng)
            c = D.encode(truth, d, 1, q, rng)
            out, st = viterbi_map(c, d, 1, lm, rate, truth=truth)
            st.update({"lag": d, "plant": name})
            plants.append(st)
            print("  d=%d %-16s agreement %.4f exact %-5s %8d state-updates %6.1f s" % (
                d, name, st["agreement"], st["exact"], st["state_updates"], st["seconds"]))

    recovered = sum(1 for r in plants if r["exact"])
    print("  exact recovery: %d of %d plants" % (recovered, len(plants)))

    # ---- 2. the corpus itself
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    frag = D.suffix_fragment()
    print("\nthe target (%d runes), and the 85-rune fragment outside the corpus:" % len(corpus))
    targets = []
    for d in (1, 2, 3):
        for label, stream in (("corpus", corpus), ("suffix_85", frag)):
            out, st = viterbi_map(stream, d, 1, lm, rate)
            head = "".join(cc.RUNES[t] for t in out[:70])
            score = lm.score(out)[1]
            st.update({"lag": d, "target": label, "lm_nats_per_rune": round(score, 3),
                       "head": head})
            targets.append(st)
            print("  d=%d %-9s %7.1f s  LM %+.3f nats/rune  %s" % (
                d, label, st["seconds"], score, head[:44]))

    res = {"lane": "960", "author_weight": weight, "repair_q": round(float(q), 4),
           "repair_rate": round(float(rate), 5), "plants": plants,
           "plants_exact": recovered, "targets": targets,
           "english_calibration_nats": round(float(np.mean([lm.score(bl[k])[1] for k in names])), 3),
           "uniform_nats": round(-math.log(N), 3)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
