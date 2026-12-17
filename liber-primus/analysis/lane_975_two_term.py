"""Lane 975 - two-term plaintext recurrences: the family the exact decoder already covers.

`K-STAT-98` showed that autokey-with-repair is exactly decodable because its
transition is local: the chain reads p_{i-d}, the letter model reads the last two
runes, the repair decision reads nothing else. The tree then tested one-term rules
only - c_i = p_i +- p_{i-d} for d = 1, 2, 3 - and closed them at both signs across a
40-fold range of repair rates (`K-STAT-99`..`K-STAT-102`).

But locality is not specific to one term. A rule that reads the last *two* plaintext
runes is just as local, and the state space is the same size (29^2 cells), so the same
exact decoder settles it at the same price. That matters because the natural way to
write a self-keyed cipher by hand is two-term: a Fibonacci-style sum, a difference,
a product. None of those is in the ledger, and the section-5 residual only names
rules that read the plaintext at *unbounded* distance - which is a different thing
from a bounded rule with two inputs.

Rules tested, each with the repair channel and both signs:

    k_i = p_{i-1} + p_{i-2}          Fibonacci-style sum
    k_i = p_{i-1} - p_{i-2}          difference
    k_i = p_{i-1} * p_{i-2}          product
    k_i = 2*p_{i-1} + p_{i-2}        a weighted sum, the smallest non-symmetric case

For each: plants from the book's own prose (recovered or not - the decoder's power is
measured, not assumed), two floors that are not in the class, and the corpus.

    python analysis/lane_975_two_term.py
"""

import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_975_two_term.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402

N = 29
PAD = 29
B = N + 1
SEED = 20260110

# the rule table: R[a, b] = k_i given p_{i-2} = a and p_{i-1} = b
RULES = {
    "sum": lambda a, b: (a + b) % N,
    "diff": lambda a, b: (a - b) % N,
    "prod": lambda a, b: (a * b) % N,
    "weighted": lambda a, b: (2 * a + b) % N,
}


def rule_table(fn):
    t = np.zeros((N, N), dtype=np.int64)
    for a in range(N):
        for b in range(N):
            t[a, b] = fn(a, b)
    return t


def decode_two_term(c, R, sign, lm, rate, truth=None):
    """exact MAP over state = (p_{i-2}, p_{i-1}); the chain reads the rule table"""
    n = len(c)
    S = B * B
    idx = np.arange(S)
    a_of = idx // B
    b_of = idx % B
    Rflat = R.ravel()                                  # index a*N + b
    Rof = np.zeros(S, dtype=np.int64)
    ok = (a_of < N) & (b_of < N)
    Rof[ok] = Rflat[a_of[ok] * N + b_of[ok]]
    ctxrow = a_of * B + b_of
    log3flat = lm.log3.reshape(B * B, N)
    log_chain = math.log(1.0 - rate)
    log_free = math.log(rate / (N - 1))
    log_flat = -math.log(N)
    x = np.arange(N)

    score = np.full(S, -np.inf)
    score[PAD * B + PAD] = 0.0
    back = np.zeros((n, S), dtype=np.int8)
    reachable = idx[(idx % B) < N]
    t0 = time.time()
    for i in range(n):
        chain = np.where(ok, (c[i] - sign * Rof) % N, -1)
        hit = (x[None, :] == chain[:, None]) & ok[:, None]
        cost = np.where(hit, log_chain, log_free)
        cost[~ok] = log_flat
        tot = score[:, None] + log3flat[ctxrow] + cost
        block = tot.reshape(B, B, N)
        pick = np.argmax(block, axis=0)
        back[i][reachable] = pick.ravel()
        best = np.take_along_axis(block, pick[None, :, :], axis=0)[0]
        new = np.full((B, B), -np.inf)
        new[:, :N] = best
        score = new.ravel()
    dt = time.time() - t0

    s = int(np.argmax(score))
    out = np.empty(n, dtype=np.int64)
    for i in range(n - 1, -1, -1):
        out[i] = s % B
        s = int(back[i, s]) * B + s // B
    stat = {"seconds": round(dt, 3), "final_score": round(float(np.max(score)), 1),
            "state_updates": int(n * S)}
    if truth is not None:
        stat["agreement"] = round(float((out == truth).mean()), 4)
    return out, stat


def encode_two(truth, R, sign, rate, rng):
    n = len(truth)
    c = np.empty(n, dtype=np.int64)
    for i in range(n):
        if i < 2:
            c[i] = (truth[i] + sign * 0) % N          # the first two key runes are free
        else:
            c[i] = (truth[i] + sign * int(R[a_of_val(truth[i - 2]), a_of_val(truth[i - 1])])) % N
    # the repair rule: rewrite a fraction `rate` of positions with a fresh rune
    hits = np.nonzero(rng.random(n) < rate)[0]
    for i in hits:
        if i == 0:
            continue
        v = int(rng.integers(0, N - 1))
        c[i] = v + (v >= c[i - 1])
    return c


def a_of_val(v):
    return int(v)


def main():
    rng = np.random.default_rng(SEED)
    bl = D.author_blocks()
    ext = D.external_runes()
    names = list(bl)
    lm = D.LM().fit([(ext, 1.0)] + [(bl[k], 32.0) for k in names]).finish()
    calib = float(np.mean([lm.score(bl[k])[1] for k in names]))
    q = D.CORPUS_DOUBLET * N
    rate = (1.0 / N) * (1.0 - q)
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    english = np.resize(np.concatenate([bl["solved_pages"], bl["front_plain"], bl["tail_parable"]]),
                        len(corpus))
    print("calibration %.3f nats/rune, rate %.4f, state space %d" % (calib, rate, B * B))

    rows = []
    for name, fn in RULES.items():
        R = rule_table(fn)
        for sign in (1, -1):
            truth = english[:1200]
            c = encode_two(truth, R, sign, rate, rng)
            rec, st = decode_two_term(c, R, sign, lm, rate, truth=truth)
            ref = lm.score(rec)[1]
            fl = []
            for stream in (rng.integers(0, N, len(corpus)), english):
                dec, _ = decode_two_term(stream, R, sign, lm, rate)
                fl.append(lm.score(dec)[1])
            dec, st2 = decode_two_term(corpus, R, sign, lm, rate)
            tgt = lm.score(dec)[1]
            rows.append({"rule": name, "sign": sign, "reference": round(ref, 3),
                         "agreement": st["agreement"], "floors": [round(x, 3) for x in fl],
                         "target": round(tgt, 3),
                         "gap_to_reference": round(tgt - ref, 3),
                         "gap_to_floor": round(tgt - float(np.mean(fl)), 3),
                         "seconds": st2["seconds"]})
            print("  %-9s sign %+d  ref %+0.3f (agree %.4f)  floors %s  corpus %+0.3f  "
                  "gap_ref %+0.3f  gap_floor %+0.3f" % (
                      name, sign, ref, st["agreement"], rows[-1]["floors"], tgt,
                      tgt - ref, tgt - float(np.mean(fl))), flush=True)

    worst = max(rows, key=lambda r: r["gap_to_reference"])
    print("\nclosest cell to membership: %s sign %+d at %+.3f nats (a member needs ~0)"
          % (worst["rule"], worst["sign"], worst["gap_to_reference"]))
    res = {"lane": "975", "calibration": round(calib, 3), "rows": rows,
           "closest": {"rule": worst["rule"], "sign": worst["sign"],
                       "gap_to_reference": worst["gap_to_reference"]}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
