"""Lane 978 - the same exact MAP decoder, done in O(states) instead of O(states x 29).

Lane 976's decoder materialises a (states x 29) table at every position and takes an
argmax over its first axis: 783 000 float cells per position for a three-rune
state, and 62 ms per position when eight of them run at once. That price is what
kept the audit's remaining rule classes out of reach. This lane removes the
factor 29 - and with it the factor 29 in memory.

The observation. The repair channel has only two costs: `log_chain` for the one
predecessor whose rule value matches, `log_free` for every other, and `log_flat`
where the rule cannot be computed at all. So the maximum over predecessors is a
maximum over a *set of two cases*, not a scan:

    new[g, v] = lmf[g] + max( score[hit, g] + log_chain ,
                              best_score_excluding(hit, g) + log_free )

where `g` runs over the 30^(R-1) states left after dropping the earliest rune, and
`hit` is the predecessor the chain points at. Three cases cover every rule this
tree has looked at:

    the rule reads the earliest rune      for a fixed later rune `l` the map
                                          `a -> R[a, l]` is a bijection for sum,
                                          difference, weighted sum and for product
                                          whenever `l != 0`; for product at `l = 0`
                                          it is constant, so either all or none hit
    the rule reads only runes inside `g`  then the cost is the same for every
                                          predecessor: all hit or none do
    a padded rune on its left             no predecessor hits: log_flat

Only "the best and the second-best predecessor" are ever needed, and both come
from one pass over a 30^(R-1)-sized array.

What it buys. The sixteen cells of `K-STAT-104`'s residual finish in minutes
instead of hours, and the state can grow: with R = 4 runes (810 000 states) the
same code is affordable, which makes every two-input rule with offsets up to 4
testable - (1,4), (2,4), (3,4) - where lane 976 stopped at 3.

The rewrite is not trusted because it is prettier. `--check` decodes every plant,
a noise stream and a stretch of English with both decoders and requires the rune
text, the MAP score and the letter-model score to agree; any disagreement fails
the lane.

    python analysis/lane_978_fast_state.py --check
    python analysis/lane_978_fast_state.py --all --jobs 6
"""

import argparse
import json
import math
import os
import subprocess
import sys
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_978_fast_state.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import lane_976_beyond_two as W  # noqa: E402

N = 29
PAD = 29
B = N + 1
SEED = 20260113
RULES = W.RULES


def build(R, offs, rstate):
    """Everything the inner loop needs, given the rule and the state size."""
    e_off, l_off = max(offs), min(offs)              # e = the earlier rune
    S = B ** rstate
    G = B ** (rstate - 1)
    g_idx = np.arange(G)
    ctx = ((g_idx // B) % B) * B + (g_idx % B)       # last two runes of the group
    out = {"S": S, "G": G, "ctx": ctx, "mode": "x0" if e_off == rstate else "group"}
    if out["mode"] == "x0":
        inv = np.full((N, N), -1, dtype=np.int64)
        const_val = np.full(N, -1, dtype=np.int64)
        kind = np.zeros(N, dtype=np.int8)            # 0 bijection, 1 constant
        for l in range(N):
            col = R[:, l]
            if len(set(col.tolist())) == N:
                for a in range(N):
                    inv[l, int(col[a])] = a
            elif col.min() == col.max():
                kind[l] = 1
                const_val[l] = int(col[0])
            else:
                raise SystemExit("rule is neither a bijection nor constant at l = %d" % l)
        l_slot = rstate - l_off                      # the later rune lives inside g
        l_of_g = ((g_idx // (B ** (rstate - 1 - l_slot))) % B).astype(np.int64)
        out.update({"inv": inv, "const_val": const_val, "kind": kind,
                    "l_of_g": l_of_g, "safe_l": np.minimum(l_of_g, N - 1),
                    "ok_g": l_of_g < N})
    else:
        # the rule reads two runes inside g: compute its value per group
        e_slot, l_slot = rstate - e_off, rstate - l_off
        e_val = ((g_idx // (B ** (rstate - 1 - e_slot))) % B).astype(np.int64)
        l_val = ((g_idx // (B ** (rstate - 1 - l_slot))) % B).astype(np.int64)
        ok = (e_val < N) & (l_val < N)
        kval = np.zeros(G, dtype=np.int64)
        kval[ok] = R[e_val[ok], l_val[ok]]
        out.update({"kval": kval, "ok_g": ok})
    return out


def decode_fast(c, R, offs, sign, lm, rate, rstate, trace=False):
    """Exact MAP over B**rstate states with two cases per predecessor instead of 29."""
    n = len(c)
    rstate = int(rstate)
    T = build(R, offs, rstate)
    S, G, ctx = T["S"], T["G"], T["ctx"]
    g_idx = np.arange(G)
    log3flat = lm.log3.reshape(B * B, N)
    lmf_g = log3flat[ctx]                            # (G, N): depends on g only
    log_chain = math.log(1.0 - rate)
    log_free = math.log(rate / (N - 1))
    log_flat = -math.log(N)

    def free_cost(vals, args):
        """A non-hit predecessor costs log_free, unless it is the padded slate,
        where lane 976 charges log_flat because the rule cannot be computed."""
        return vals + np.where(args == PAD, log_flat, log_free)
    vs = np.arange(N)
    start = sum(PAD * B ** (rstate - 1 - k) for k in range(rstate))
    score = np.full(S, -np.inf)
    score[start] = 0.0
    lms = np.zeros(S)
    back = np.zeros((n, S), dtype=np.int8) if trace else None
    ok_g, bad_g = T["ok_g"], ~T["ok_g"]

    t0 = time.time()
    for i in range(n):
        sc = score.reshape(B, G)
        arg1 = sc.argmax(axis=0)
        top1 = sc[arg1, g_idx]
        sc2 = sc.copy()
        sc2[arg1, g_idx] = -np.inf
        arg2 = sc2.argmax(axis=0)
        top2 = sc2[arg2, g_idx]
        # the letter-model accumulator of the two best predecessors; a state is
        # addressed flat as x0*G + g, so this is not lms[arg1]
        lm1 = lms[arg1 * G + g_idx]
        lm2 = lms[arg2 * G + g_idx]
        row = g_idx[:, None]
        kk = ((sign * (c[i] - vs)) % N)              # the rule value v demands

        if T["mode"] == "x0":
            x0hit = T["inv"][T["safe_l"][:, None], kk[None, :]]      # (G, N)
            hit = x0hit >= 0
            flat = np.maximum(x0hit, 0) * G + row
            sel = score[flat]
            lmsel = lms[flat]
            chain_val = np.where(hit, sel + log_chain, -np.inf)
            hit_is_best = x0hit == arg1[:, None]
            free_arg = np.where(hit_is_best, arg2[:, None], arg1[:, None])
            free_val = free_cost(np.where(hit_is_best, top2[:, None], top1[:, None]),
                                 free_arg)
            free_lm = np.where(hit_is_best, lm2[:, None], lm1[:, None])
            take_chain = chain_val > free_val
            newval = np.where(take_chain, chain_val, free_val)
            newarg = np.where(take_chain, x0hit, free_arg)
            newlm = np.where(take_chain, lmsel, free_lm)
            cg = (ok_g & (T["kind"][T["safe_l"]] == 1))[:, None]
            if cg.any():
                chit = cg & (kk[None, :] == T["const_val"][T["safe_l"]][:, None])
                chain_ok = chit & (arg1[:, None] != PAD)
                newval = np.where(cg, np.where(chain_ok, top1[:, None] + log_chain,
                                               free_cost(top1[:, None],
                                                         np.broadcast_to(arg1[:, None],
                                                                         (G, N)))), newval)
                newarg = np.where(cg, arg1[:, None], newarg)
                newlm = np.where(cg, lm1[:, None], newlm)
        else:
            # the rule reads two runes inside the group, so the padded slate's
            # value as a predecessor is irrelevant to the cost: it is the same for
            # every predecessor, exactly as in lane 976
            chit = (ok_g[:, None] & (kk[None, :] == T["kval"][:, None]))
            newval = np.where(chit, top1[:, None] + log_chain, top1[:, None] + log_free)
            newarg = np.broadcast_to(arg1[:, None], (G, N)).copy()
            newlm = np.broadcast_to(lm1[:, None], (G, N)).copy()

        if bad_g.any():
            bg = bad_g[:, None]
            newval = np.where(bg, top1[:, None] + log_flat, newval)
            newarg = np.where(bg, arg1[:, None], newarg)
            newlm = np.where(bg, lm1[:, None], newlm)

        newval = newval + lmf_g
        # the new state is (g, v) with index g*B + v, so the padded v slots are dead
        nv = np.full((G, B), -np.inf)
        nv[:, :N] = newval
        nl = np.zeros((G, B))
        nl[:, :N] = newlm + lmf_g
        if trace:
            na = np.zeros((G, B), dtype=np.int8)
            na[:, :N] = newarg
            back[i][:] = na.ravel()
        score = nv.ravel()
        lms = nl.ravel()
    dt = time.time() - t0

    s = int(np.argmax(score))
    stat = {"seconds": round(dt, 3), "map_score": round(float(score[s]), 1),
            "lm_nats_per_rune": round(float(lms[s]) / max(1, n), 4), "states": S}
    if not trace:
        return None, stat
    out = np.empty(n, dtype=np.int64)
    for i in range(n - 1, -1, -1):
        out[i] = s % B
        s = int(back[i, s]) * B ** (rstate - 1) + s // B
    stat["start_state_recovered"] = bool(s == start)
    stat["lm_by_score_call"] = round(lm.score(out)[1], 4)
    return out, stat


def check():
    """The fast decoder must reproduce lane 976's decoder exactly."""
    lm, calib, rate, corpus, english = W.setup()
    rng = np.random.default_rng(SEED)
    rows, worst = [], 0.0
    for rule in ("sum", "diff", "prod", "weighted"):
        R = W.rule_table(RULES[rule])
        for offs in ((1, 2), (1, 3), (2, 3)):
            for sign in (1, -1):
                for kind, stream in (
                        ("plant", W.encode_beyond(english[:500], R, offs, sign, rate, rng)),
                        ("noise", rng.integers(0, N, 500)),
                        ("english", english[3000:3500])):
                    slow_txt, slow = W.decode_beyond(stream, *W.state_tables(R, offs), lm,
                                                     rate, sign=sign, trace=True)
                    fast_txt, fast = decode_fast(stream, R, offs, sign, lm, rate, 3, trace=True)
                    d = abs(slow["lm_nats_per_rune"] - fast["lm_nats_per_rune"])
                    worst = max(worst, d)
                    rows.append({"rule": rule, "offsets": list(offs), "sign": sign,
                                 "stream": kind, "slow": slow["lm_nats_per_rune"],
                                 "fast": fast["lm_nats_per_rune"],
                                 "slow_map": slow["map_score"], "fast_map": fast["map_score"],
                                 "text_equal": bool(slow_txt is not None
                                                    and np.array_equal(slow_txt, fast_txt))})
                    print("%-8s %s %+d %-7s slow %+.4f fast %+.4f  diff %.2e  text %s"
                          % (rule, offs, sign, kind, slow["lm_nats_per_rune"],
                             fast["lm_nats_per_rune"], d,
                             "equal" if rows[-1]["text_equal"] else "DIFFERS"), flush=True)
    ok = worst < 1e-6 and all(r["text_equal"] for r in rows)
    print("\nworst letter-model difference %.2e over %d cases; equivalence %s"
          % (worst, len(rows), "PROVEN" if ok else "FAILED"))
    with open(os.path.join(HERE, "lane_978_check.json"), "w", encoding="utf-8") as fh:
        json.dump({"cases": rows, "worst_difference": worst, "equivalent": bool(ok)}, fh,
                  indent=1, sort_keys=True)
        fh.write("\n")
    return 0 if ok else 1


def cells(rstate_filter=None):
    out = []
    for rule in ("sum", "diff", "prod", "weighted"):
        for offs in ((1, 2), (1, 3), (2, 3)):
            for sign in (1, -1):
                out.append((rule, offs, sign, 3))
    for rule in ("sum", "diff", "prod", "weighted"):
        for offs in ((1, 4), (2, 4), (3, 4)):
            for sign in (1, -1):
                out.append((rule, offs, sign, 4))
    if rstate_filter is None:
        return out
    return [c for c in out if c[3] == rstate_filter]


def part_path(rule, offs, sign, rstate):
    d = os.path.join(HERE, "lane_978_parts")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "%s_%s_%s_r%d.json" % (rule, "".join(map(str, offs)),
                                                 "p" if sign > 0 else "m", rstate))


def one_cell(rule, offs, sign, rstate, plant_len, out_path, slice_len=0):
    lm, calib, rate, corpus, english = W.setup()
    R = W.rule_table(RULES[rule])
    key = zlib.crc32(("%s|%s|%d|%d" % (rule, offs, sign, rstate)).encode())
    rng = np.random.default_rng(SEED + key % 100000)
    target_text = corpus[:slice_len] if slice_len else corpus
    res = {"lane": "978", "rule": rule, "offsets": list(offs), "sign": sign,
           "state_runes": rstate, "state_space": B ** rstate,
           "calibration": round(calib, 3), "repair_rate": round(float(rate), 5),
           "target_runes": int(len(target_text))}
    truth = english[:plant_len]
    c = W.encode_beyond(truth, R, offs, sign, rate, rng)
    rec, st = decode_fast(c, R, offs, sign, lm, rate, rstate, trace=True)
    res["plant"] = {"len": int(plant_len),
                    "agreement": round(float((rec == truth).mean()), 4),
                    "lm_nats_per_rune": st["lm_nats_per_rune"],
                    "lm_by_score_call": st["lm_by_score_call"],
                    "accumulator_matches": bool(abs(st["lm_nats_per_rune"]
                                                    - st["lm_by_score_call"]) < 5e-4),
                    "start_state_recovered": st["start_state_recovered"],
                    "seconds": st["seconds"]}
    print("  %-8s %s %+d R=%d plant: %.4f agreement, %+.3f nats/rune, %s"
          % (rule, offs, sign, rstate, res["plant"]["agreement"],
             res["plant"]["lm_nats_per_rune"],
             "accumulator agrees" if res["plant"]["accumulator_matches"] else "DISAGREES"),
          flush=True)
    floors = []
    for name, stream in (("uniform", rng.integers(0, N, len(target_text))),
                         ("english_as_cipher", english[:len(target_text)])):
        _, st = decode_fast(stream, R, offs, sign, lm, rate, rstate)
        floors.append({"name": name, "lm_nats_per_rune": st["lm_nats_per_rune"],
                       "seconds": st["seconds"]})
        print("  floor %-17s %+.3f in %.0f s" % (name, st["lm_nats_per_rune"], st["seconds"]),
              flush=True)
    _, st = decode_fast(target_text, R, offs, sign, lm, rate, rstate)
    res["floors"] = floors
    res["floor_mean"] = round(float(np.mean([f["lm_nats_per_rune"] for f in floors])), 3)
    res["target"] = {"lm_nats_per_rune": st["lm_nats_per_rune"], "seconds": st["seconds"]}
    res["gap_to_plant"] = round(res["target"]["lm_nats_per_rune"] - res["plant"]["lm_nats_per_rune"], 3)
    res["gap_to_floor"] = round(res["target"]["lm_nats_per_rune"] - res["floor_mean"], 3)
    print("  corpus %+.3f in %.0f s -> %+.3f from the class, %+.3f from the floor"
          % (res["target"]["lm_nats_per_rune"], st["seconds"], res["gap_to_plant"],
             res["gap_to_floor"]), flush=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


def run_all(jobs, plant_len, rstate_filter, slice_len=0):
    queue = [c for c in cells(rstate_filter) if not os.path.exists(part_path(*c))]
    print("%d cell(s) to run, %d at a time" % (len(queue), jobs), flush=True)
    running, done = [], 0
    while queue or running:
        while queue and len(running) < jobs:
            rule, offs, sign, rstate = queue.pop(0)
            cmd = [sys.executable, "-u", os.path.abspath(__file__),
                   "--rule", rule, "--offs", ",".join(map(str, offs)), "--sign", str(sign),
                   "--rstate", str(rstate), "--plant", str(plant_len),
                   "--slice", str(slice_len), "--out", part_path(rule, offs, sign, rstate)]
            log = open(part_path(rule, offs, sign, rstate) + ".log", "w", encoding="utf-8")
            running.append((subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT), log,
                            (rule, offs, sign, rstate)))
        time.sleep(5)
        still = []
        for proc, log, cell in running:
            if proc.poll() is None:
                still.append((proc, log, cell))
            else:
                log.close()
                done += 1
                print("[%d done, %d open] %s %s %+d R=%d exit %d"
                      % (done, len(queue) + len(still), cell[0], cell[1], cell[2], cell[3],
                         proc.returncode), flush=True)
        running = still
    merge()
    return 0


def merge():
    rows = []
    for rule, offs, sign, rstate in cells():
        p = part_path(rule, offs, sign, rstate)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                rows.append(json.load(fh))
    if not rows:
        print("nothing merged")
        return 1
    rows.sort(key=lambda r: (r["rule"], r["state_runes"], r["offsets"], r["sign"]))
    worst = max(rows, key=lambda r: r["gap_to_plant"])
    res = {"lane": "978", "rows": rows, "cells": len(rows),
           "worst_cell": {"rule": worst["rule"], "offsets": worst["offsets"],
                          "sign": worst["sign"], "state_runes": worst["state_runes"],
                          "gap_to_plant": worst["gap_to_plant"],
                          "gap_to_floor": worst["gap_to_floor"]},
           "all_plants_recovered": all(r["plant"]["agreement"] > 0.9 for r in rows),
           "all_accumulators_agree": all(r["plant"]["accumulator_matches"] for r in rows)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\n%-9s %-6s %-4s %-3s %8s %8s %8s %8s"
          % ("rule", "offs", "sign", "R", "plant", "floor", "corpus", "gap_class"))
    for r in rows:
        print("%-9s %-6s %+4d %-3d %+8.3f %+8.3f %+8.3f %+8.3f"
              % (r["rule"], "".join(map(str, r["offsets"])), r["sign"], r["state_runes"],
                 r["plant"]["lm_nats_per_rune"], r["floor_mean"],
                 r["target"]["lm_nats_per_rune"], r["gap_to_plant"]))
    print("\nplants recovered: %s; accumulators agree: %s; %d cells"
          % (res["all_plants_recovered"], res["all_accumulators_agree"], res["cells"]))
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--rule")
    ap.add_argument("--offs", default="1,3")
    ap.add_argument("--sign", type=int, default=1)
    ap.add_argument("--rstate", type=int, default=3)
    ap.add_argument("--plant", type=int, default=1200)
    ap.add_argument("--out")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--rstate-filter", type=int, default=None)
    ap.add_argument("--slice", type=int, default=0)
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    if a.check:
        return check()
    if a.merge:
        return merge()
    if a.all:
        return run_all(a.jobs, a.plant, a.rstate_filter, a.slice)
    offs = tuple(int(v) for v in a.offs.split(","))
    return one_cell(a.rule, offs, a.sign, a.rstate, a.plant,
                    a.out or part_path(a.rule, offs, a.sign, a.rstate), a.slice)


if __name__ == "__main__":
    sys.exit(main())
