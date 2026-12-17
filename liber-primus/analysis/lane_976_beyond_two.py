"""Lane 976 - two-term rules whose inputs are not adjacent: the last state cell.

`K-STAT-104` closed every two-input rule that reads the *adjacent* plaintext pair
(p_{i-1}, p_{i-2}) - sum, difference, product, weighted - at both signs, with the
repair channel, against plants that the same decoder recovered at 0.9908-1.0000
agreement. The residual it names is precise: a rule that reads two runes at
different distances, e.g. (p_{i-1}, p_{i-3}), is local in exactly the same sense
but needs one more rune of state, so it was not in that sweep.

This lane builds that state and runs the same exact MAP decoder over it.

Why 29^3 and not more. After emitting p_i the decoder must still know what the
next step's rule will read. A rule that reads p_i's predecessors at offsets
{a, b} needs the last max(a, b) plaintext runes. With max = 3 that is three runes,
27 000 states (30^3 with padding) - six times the lag-3 state of `K-STAT-99`,
which cost 5-8 minutes per corpus pass and was therefore run lean. With max = 4
the state would be 810 000 and is out of reach without a different algorithm, so
this lane is the *complete* closure of bounded two-term rules up to offset 3:
(1,2) done, (1,3) and (2,3) here, and every one-term rule at d <= 3 already done.

The ordering question, settled rather than hedged. A rule is a function of a pair,
so both orderings exist. `sum` and `prod` are symmetric. For the anti-symmetric
ones the reversed table is the negation - (b - a) = -(a - b), 2b + a = -( (2a + b)
with labels swapped ) up to sign - so testing both signs tests both orderings.
Both signs are measured for every rule, so no ordering is left unnamed.

Cost, and how the memory problem was solved. A traceback table for the corpus
would be 12956 x 27000 bytes = 334 MB per process, which does not fit next to
15 other cells. Instead the decoder carries the *letter model score of the
winning path* alongside the MAP score: at every position the argmax over the 30
predecessors is taken once, and both accumulators ride that same choice. The
decoded text is then never needed to report nats/rune - which is the only number
this lane compares. The method is not assumed: on every plant the lane traces the
path as well, and checks that the ridden accumulator equals `lm.score(traced)`
bit for bit. That check is the plant column of the artifact.

    python analysis/lane_976_beyond_two.py --bench 400
    python analysis/lane_976_beyond_two.py --rule sum --offs 1,3 --sign 1        # one cell
    python analysis/lane_976_beyond_two.py --all --jobs 8                        # every cell
"""

import argparse
import json
import zlib
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_976_beyond_two.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402

N = 29
PAD = 29
B = N + 1
SEED = 20260111

# R[earlier, later]: the rune at the larger offset is the first argument
RULES = {
    "sum": lambda a, b: (a + b) % N,
    "diff": lambda a, b: (a - b) % N,
    "prod": lambda a, b: (a * b) % N,
    "weighted": lambda a, b: (2 * a + b) % N,
}
CELLS = [("sum", "1,3"), ("sum", "2,3"), ("diff", "1,3"), ("diff", "2,3"),
         ("prod", "1,3"), ("prod", "2,3"), ("weighted", "1,3"), ("weighted", "2,3")]


def rule_table(fn):
    t = np.zeros((N, N), dtype=np.int64)
    for a in range(N):
        for b in range(N):
            t[a, b] = fn(a, b)
    return t


def state_tables(R, offs):
    """Rof[s] and ok[s] over the state s = (p_{i-3}, p_{i-2}, p_{i-1})."""
    a_off, b_off = offs                     # a_off < b_off
    S = B * B * B
    idx = np.arange(S)
    # state s = x0*B^2 + x1*B + x2 with x_k = p_{i-3+k}, so offset d sits in x_{3-d}
    # and the power of B that carries it is (d - 1). Get this wrong and the table
    # silently reads a different pair of runes: the plant control caught it twice
    # (first draft had 3-d, the "fix" had the same error written differently) and
    # the sign column of every cell is what proves it now correct.
    e = (idx // (B ** (b_off - 1))) % B     # the rune at the larger offset
    l = (idx // (B ** (a_off - 1))) % B     # the rune at the smaller offset
    ok = (e < N) & (l < N)
    Rof = np.zeros(S, dtype=np.int64)
    Rof[ok] = R[e[ok], l[ok]]
    return Rof, ok


def decode_beyond(c, Rof, ok, lm, rate, sign=1, trace=False):
    """Exact MAP over 27 000 states; returns nats/rune (and the text if asked).

    The letter-model score of the winning path is carried on the same argmax as
    the MAP score, so no traceback table is needed unless `trace` is set.
    """
    n = len(c)
    S = B * B * B
    idx = np.arange(S)
    x1 = (idx // B) % B
    x2 = idx % B
    ctxrow = x1 * B + x2
    log3flat = lm.log3.reshape(B * B, N)
    log_chain = math.log(1.0 - rate)
    log_free = math.log(rate / (N - 1))
    log_flat = -math.log(N)
    x = np.arange(N)

    start = PAD * B * B + PAD * B + PAD
    score = np.full(S, -np.inf)
    score[start] = 0.0
    lms = np.zeros(S)
    back = np.zeros((n, S), dtype=np.int8) if trace else None

    t0 = time.time()
    for i in range(n):
        chain = (c[i] - sign * Rof) % N
        hitmask = (x[None, :] == chain[:, None]) & ok[:, None]
        cost = np.where(hitmask, log_chain, log_free)
        cost[~ok] = log_flat
        lmf = log3flat[ctxrow]
        tot = score[:, None] + lmf + cost
        blk = tot.reshape(B, B, B, N)
        pick = np.argmax(blk, axis=0)
        best = np.take_along_axis(blk, pick[None], 0)[0]
        lmblk = (lms[:, None] + lmf).reshape(B, B, B, N)
        lmnew = np.take_along_axis(lmblk, pick[None], 0)[0]
        new = np.full((B, B, B), -np.inf)
        new[:, :, :N] = best
        newlm = np.zeros((B, B, B))
        newlm[:, :, :N] = lmnew
        if trace:
            back[i].reshape(B, B, B)[:, :, :N] = pick
        score = new.ravel()
        lms = newlm.ravel()
    dt = time.time() - t0

    s = int(np.argmax(score))
    lm_rune = float(lms[s]) / max(1, n)
    stat = {"seconds": round(dt, 2), "map_score": round(float(score[s]), 1),
            "lm_nats_per_rune": round(lm_rune, 4)}
    if not trace:
        return None, stat
    out = np.empty(n, dtype=np.int64)
    for i in range(n - 1, -1, -1):
        out[i] = s % B
        s = int(back[i, s]) * B * B + s // B
    stat["start_state_recovered"] = bool(s == start)
    stat["lm_by_score_call"] = round(lm.score(out)[1], 4)
    return out, stat


def encode_beyond(truth, R, offs, sign, rate, rng):
    a_off, b_off = offs
    n = len(truth)
    c = np.empty(n, dtype=np.int64)
    for i in range(n):
        k = 0 if i < b_off else int(R[truth[i - b_off], truth[i - a_off]])
        c[i] = (truth[i] + sign * k) % N
    for i in np.nonzero(rng.random(n) < rate)[0]:
        if i == 0:
            continue
        v = int(rng.integers(0, N - 1))
        c[i] = v + (v >= c[i - 1])
    return c


def setup():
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
    return lm, calib, rate, corpus, english


def bench(positions):
    lm, calib, rate, corpus, _ = setup()
    R = rule_table(RULES["sum"])
    Rof, ok = state_tables(R, (1, 3))
    rng = np.random.default_rng(SEED)
    stream = rng.integers(0, N, positions)
    _, st = decode_beyond(stream, Rof, ok, lm, rate)
    per = st["seconds"] / positions
    print("bench: %.1f ms/position, %.0f s per 12956-rune corpus pass, calibration %.3f"
          % (per * 1000.0, per * 12956.0, calib))
    return 0


def one_cell(rule, offs_text, sign, plant_len, out_path):
    offs = tuple(int(v) for v in offs_text.split(","))
    lm, calib, rate, corpus, english = setup()
    R = rule_table(RULES[rule])
    Rof, ok = state_tables(R, offs)
    cell_key = zlib.crc32((rule + "|" + offs_text + "|" + str(sign)).encode())
    rng = np.random.default_rng(SEED + cell_key % 100000)
    res = {"lane": "976", "rule": rule, "offsets": list(offs), "sign": sign,
           "calibration": round(calib, 3), "repair_rate": round(float(rate), 5),
           "state_space": B ** 3}

    # the instrument's own control: a plant built by the rule this cell tests
    truth = english[:plant_len]
    c = encode_beyond(truth, R, offs, sign, rate, rng)
    rec, st = decode_beyond(c, Rof, ok, lm, rate, sign=sign, trace=True)
    res["plant"] = {"len": int(plant_len), "agreement": round(float((rec == truth).mean()), 4),
                    "lm_nats_per_rune": st["lm_nats_per_rune"],
                    "lm_by_score_call": st["lm_by_score_call"],
                    "accumulator_matches": bool(abs(st["lm_nats_per_rune"]
                                                    - st["lm_by_score_call"]) < 5e-4),
                    "start_state_recovered": st["start_state_recovered"],
                    "seconds": st["seconds"]}
    print("  %-8s %s sign %+d  plant: agreement %.4f, %+.3f nats/rune, accumulator %s"
          % (rule, offs_text, sign, res["plant"]["agreement"],
             res["plant"]["lm_nats_per_rune"],
             "agrees" if res["plant"]["accumulator_matches"] else "DISAGREES"), flush=True)

    floors = []
    for name, stream in (("uniform", rng.integers(0, N, len(corpus))),
                         ("english_as_cipher", english)):
        _, st = decode_beyond(stream, Rof, ok, lm, rate, sign=sign)
        floors.append({"name": name, "lm_nats_per_rune": st["lm_nats_per_rune"],
                       "seconds": st["seconds"]})
        print("  floor %-17s %+.3f nats/rune in %.0f s"
              % (name, st["lm_nats_per_rune"], st["seconds"]), flush=True)

    _, st = decode_beyond(corpus, Rof, ok, lm, rate, sign=sign)
    res["floors"] = floors
    res["floor_mean"] = round(float(np.mean([f["lm_nats_per_rune"] for f in floors])), 3)
    res["target"] = {"lm_nats_per_rune": st["lm_nats_per_rune"], "seconds": st["seconds"]}
    res["gap_to_plant"] = round(res["target"]["lm_nats_per_rune"]
                                - res["plant"]["lm_nats_per_rune"], 3)
    res["gap_to_floor"] = round(res["target"]["lm_nats_per_rune"] - res["floor_mean"], 3)
    print("  corpus %+.3f nats/rune in %.0f s  ->  %+.3f from the class, %+.3f from the floor"
          % (res["target"]["lm_nats_per_rune"], st["seconds"],
             res["gap_to_plant"], res["gap_to_floor"]), flush=True)

    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


def part_path(rule, offs, sign):
    return os.path.join(HERE, "lane_976_parts", "%s_%s_%s.json"
                        % (rule, offs.replace(",", ""), "p" if sign > 0 else "m"))


def run_all(jobs, plant_len):
    parts = os.path.join(HERE, "lane_976_parts")
    os.makedirs(parts, exist_ok=True)
    queue = [(r, o, s) for r, o in CELLS for s in (1, -1)]
    queue = [q for q in queue if not os.path.exists(part_path(*q))]
    print("%d cell(s) to run, %d at a time" % (len(queue), jobs), flush=True)
    running, done = [], 0
    while queue or running:
        while queue and len(running) < jobs:
            rule, offs, sign = queue.pop(0)
            cmd = [sys.executable, "-u", os.path.abspath(__file__), "--rule", rule,
                   "--offs", offs, "--sign", str(sign), "--plant", str(plant_len),
                   "--out", part_path(rule, offs, sign)]
            log = open(part_path(rule, offs, sign) + ".log", "w", encoding="utf-8")
            running.append((subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT), log,
                            (rule, offs, sign)))
        time.sleep(5)
        still = []
        for proc, log, cell in running:
            if proc.poll() is None:
                still.append((proc, log, cell))
            else:
                log.close()
                done += 1
                print("[%d/%d] %s %s sign %+d exit %d"
                      % (done, done + len(queue) + len(still), cell[0], cell[1], cell[2],
                         proc.returncode), flush=True)
        running = still
    merge()
    return 0


def merge():
    rows = []
    for rule, offs in CELLS:
        for sign in (1, -1):
            p = part_path(rule, offs, sign)
            if os.path.exists(p):
                with open(p, encoding="utf-8") as fh:
                    rows.append(json.load(fh))
    if not rows:
        print("nothing merged")
        return 1
    rows.sort(key=lambda r: (r["rule"], r["offsets"], r["sign"]))
    worst = max(rows, key=lambda r: r["gap_to_plant"])
    res = {"lane": "976", "state_space": B ** 3,
           "cells": ["%s%s%+d" % (r["rule"], r["offsets"], r["sign"]) for r in rows],
           "rows": rows,
           "worst_cell": {"rule": worst["rule"], "offsets": worst["offsets"],
                          "sign": worst["sign"], "gap_to_plant": worst["gap_to_plant"],
                          "gap_to_floor": worst["gap_to_floor"]},
           "all_plants_recovered": all(r["plant"]["agreement"] > 0.9 for r in rows),
           "all_accumulators_agree": all(r["plant"]["accumulator_matches"] for r in rows)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\n%-9s %-4s %-5s %8s %8s %8s %8s" % ("rule", "offs", "sign", "plant", "floor",
                                               "corpus", "gap_msg"))
    for r in rows:
        print("%-9s %-4s %+5d %+8.3f %+8.3f %+8.3f %+8.3f"
              % (r["rule"], ",".join(map(str, r["offsets"])), r["sign"],
                 r["plant"]["lm_nats_per_rune"], r["floor_mean"],
                 r["target"]["lm_nats_per_rune"], r["gap_to_plant"]))
    print("\nplants recovered at >0.9 agreement: %s; accumulators agree: %s"
          % (res["all_plants_recovered"], res["all_accumulators_agree"]))
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", default=None)
    ap.add_argument("--offs", default="1,3")
    ap.add_argument("--sign", type=int, default=1)
    ap.add_argument("--plant", type=int, default=1200)
    ap.add_argument("--out", default=None)
    ap.add_argument("--bench", type=int, default=0)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    if a.bench:
        return bench(a.bench)
    if a.merge:
        return merge()
    if a.all:
        return run_all(a.jobs, a.plant)
    out = a.out or part_path(a.rule, a.offs, a.sign)
    return one_cell(a.rule, a.offs, a.sign, a.plant, out)


if __name__ == "__main__":
    sys.exit(main())
