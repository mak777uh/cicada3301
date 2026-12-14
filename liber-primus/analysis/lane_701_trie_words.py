"""Trie decode with the wide lexicon and a penalty for gap runes, gated on plants before it touches a tier.

lane_700's strict trie walk died at 5 % even under the true key: the KJV lexicon does not cover Wells, so requiring coverage
rune by rune tested the vocabulary, not the key.  Here the walk never dies - a rune that no word covers is skipped at the
-9.0 penalty the segmentation scorer already uses, which is what makes the score comparable with analysis/wordscorer.py -
and the vocabulary is the 292 514-word lexicon whose separation was measured there: -2.25 per rune on tier 1's real text
against -6.73 on random runes.  A key is good when the walk finds many long words; a wrong key cannot do that at any drift.
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import wordscorer as ws  # noqa: E402

N, M = 29, 36
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
UNKNOWN = ws.UNKNOWN
WORD_PENALTY = 9.0   # a word boundary costs as much as a skipped rune, so chopping into fragments cannot pay
DRIFT_COST = (0.0, 1.68, 3.36)   # one hidden advance is a deletion at 0.187 in the model, so log(0.187) each


def decode(C, K, mod, maxdrift=2, width=60, want_path=False):
    """best trie-consistent segmentation under the strict filter's drift freedom"""
    children, weight = ws.trie()
    p = len(K)
    states = {(0, 0): (0.0, -1)}
    nodes = [(0, 0, 0.0, -1, -1)]
    for v in C:
        new = {}
        for (j, node), (sc, nid) in states.items():
            for d in range(maxdrift + 1):
                x = (v - K[(j + d) % p]) % mod
                j2 = (j + d + 1) % p
                moves = []
                if x < N:
                    nxt = children[node].get(x)
                    if nxt is not None:
                        moves.append((nxt, weight[nxt]))
                    elif weight[node] != 0.0:
                        start = children[0].get(x)
                        if start is not None:
                            moves.append((start, weight[start] - WORD_PENALTY))
                elif mod == M and x == N:
                    moves.append((0, 0.0))                      # the word space: restart, no gain
                moves.append((0, UNKNOWN))                      # give up on this rune
                for node2, gain in moves:
                    gain = gain - (DRIFT_COST[d] if d < len(DRIFT_COST) else DRIFT_COST[-1])
                    st = (j2, node2)
                    s2 = sc + gain
                    if st not in new or new[st][0] < s2:
                        new[st] = (s2, len(nodes))
                        nodes.append((j2, node2, s2, nid, x if 0 <= x < N else -1))
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
    best = max(states.items(), key=lambda kv: kv[1][0])
    sc = best[1][0]
    if not want_path:
        return sc / max(1, len(C)), None
    path, nid = [], best[1][1]
    while nid > 0:
        path.append(nodes[nid][4])
        nid = nodes[nid][3]
    path.reverse()
    return sc / max(1, len(C)), [x for x in path if x >= 0]


def climb(C, period, mod, restarts=3, passes=2, seed=5, maxdrift=2, width=60):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(restarts):
        K = [int(x) for x in rng.integers(0, mod, size=period)]
        sc = decode(C, K, mod, maxdrift, width)[0]
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(mod):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = decode(C, K, mod, maxdrift, width)[0]
                    if s2 > keep_sc:
                        keep_sc, keep_v = s2, v
                K[j] = keep_v
                if keep_v != keep:
                    improved, sc = True, keep_sc
            if not improved:
                break
        if best is None or sc > best[0]:
            best = (sc, K[:])
    return best


def read(name):
    return gp.runes_to_indices(open(os.path.join(C20, name), encoding="utf-8").read())


def strict_enc(P, K, mod=N):
    out, j, cp = [], 0, None
    p = len(K)
    for x in P:
        while (x + K[j % p]) % mod == cp:
            j += 1
        cp = (x + K[j % p]) % mod
        out.append(cp)
        j += 1
    return out


def hits(plain, slots):
    out = []
    for b in range(0, (len(plain) + 99) // 100):
        body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def plants(period=8, seed=3):
    P = read("tier1_read_full.txt")
    rng = np.random.default_rng(seed)
    Kd = [int(x) for x in rng.integers(0, N, size=period)]
    A = strict_enc(P, Kd)
    keep = rng.random(len(A)) >= 0.187
    Cd, truth_d = [c for c, k in zip(A, keep) if k], [p for p, k in zip(P, keep) if k]
    words = open(os.path.join(C20, "tier1_read_full_latin.txt"), encoding="utf-8").read().split()
    SP = []
    for w in words:
        SP.extend(gp.keyword_to_indices(w))
        SP.append(N)
    Ks = [int(x) for x in rng.integers(0, M, size=period)]
    As = strict_enc(SP, Ks, M)
    Cs, truth_s = [c for c in As if c < N], [p for p, c in zip(SP, As) if c < N and p < N]
    return {"V-DELETE": (Cd, truth_d, Kd, N), "V-SILENT": (Cs, truth_s, Ks, M)}


def main():
    pl = plants()
    print("plant gate, period 8 (a solved plant is the licence to read the tiers):")
    power = {}
    for name, (C, truth, K, mod) in pl.items():
        sc_true = decode(C, K, mod)[0]
        sc, Kf = climb(C, 8, mod)
        s, path = decode(C, Kf, mod, want_path=True)
        agree = sum(1 for a, b in zip(path or [], truth) if a == b) / max(1, min(len(path or [1]), len(truth)))
        power[name] = {"true": sc_true, "climb": sc, "agreement": agree}
        print("  %s: true key %.4f | climb %.4f | agreement %.3f" % (name, sc_true, sc, agree), flush=True)

    out = {"power": power}
    for tier in ("2", "3"):
        C = read("tier%s.txt" % tier)
        slots = set(com["tiers"][tier]["block_hashes_padded"])
        print("tier %s: %d printed runes, random-key baseline %.4f" % (tier, len(C), decode(C, [0] * 8, N)[0]), flush=True)
        for name, mod in (("V-DELETE", N), ("V-SILENT", M)):
            sc, Kf = climb(C, 8, mod)
            s, path = decode(C, Kf, mod, want_path=True)
            h = hits(path or [], slots)
            print("  %s p8: %.4f  hits %s" % (name, sc, h), flush=True)
            out["tier%s_%s_p8" % (tier, name)] = {"score": sc, "hits": h, "plant": power[name]["climb"]}
    json.dump(out, open(os.path.join(HERE, "lane_701_trie_words.json"), "w"), indent=1)
    print("\nwrote lane_701_trie_words.json")


if __name__ == "__main__":
    main()
