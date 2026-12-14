"""Wordhood as a state, not a score: a trie decoder that dies on a wrong phase.

EXP-614 showed a quadgram beam cannot police free phase choices - 3^1897 trajectories contain English-looking ones whatever the
key is.  Words do not have that tolerance: a wrong phase breaks every word it touches within a few runes, so a decoder that
must stay inside a dictionary trie either reaches the end or dies early, and where it dies is a measure of how wrong the key
is.  State is (key phase, trie node); a printed rune may be preceded by 0..maxdrift hidden key advances, its plaintext rune
must be a child of the node, and a completed word may restart at the root (and, in the mod-36 variant, a word-space rune
forces that restart).  Score is the log frequency of the words completed, plus the fraction of the ciphertext survived, which
turns "died at rune 40" into a gradient the climb can follow.

Plant gate first: the same decoder on plants whose plaintext is known must recover the text, or nothing below counts.
"""
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N, M = 29, 36
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
DIE = -1e12
_TRIE = None
_FREQ = None


def _word_idx(w):
    out, i = [], 0
    while i < len(w):
        for t, idx in gp._TRANS_SORTED:
            if w.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            return None
    return tuple(out)


def trie():
    """(children, terminal_weight) per node, from the KJV word list"""
    global _TRIE, _FREQ
    if _TRIE is not None:
        return _TRIE, _FREQ
    txt = open(os.path.join(ROOT, "data", "kjv.txt"), encoding="utf-8", errors="ignore").read(4_000_000)
    counts = {}
    for w in re.findall(r"[A-Za-z]+", txt):
        r = _word_idx(w.upper())
        if r and 2 <= len(r) <= 15:
            counts[r] = counts.get(r, 0) + 1
    total = sum(counts.values())
    children, weight = [{}], [0.0]
    for seq, k in counts.items():
        node = 0
        for x in seq:
            nxt = children[node].get(x)
            if nxt is None:
                children.append({})
                weight.append(0.0)
                nxt = len(children) - 1
                children[node][x] = nxt
            node = nxt
        weight[node] = math.log(k / total)
    _TRIE, _FREQ = (children, weight), total
    return _TRIE, _FREQ


def decode(C, K, mod, maxdrift=2, width=40, want_path=False):
    """trie-constrained decode; returns (survived fraction, word score per rune, plaintext or None)"""
    (children, weight), _ = trie()
    p = len(K)
    # state: (phase, node, in_word?) -> (score, path id)
    states = {(0, 0): (0.0, -1)}
    nodes = [(0, 0, 0.0, -1, -1)] if want_path else None
    for i, v in enumerate(C):
        new = {}
        dead = True
        for (j, node), (sc, nid) in states.items():
            for d in range(maxdrift + 1):
                x = (v - K[(j + d) % p]) % mod
                j2 = (j + d + 1) % p
                if x < N:
                    nxt = children[node].get(x)
                    gain, node2 = 0.0, None
                    if nxt is not None:
                        node2 = nxt
                        if weight[nxt] != 0.0:
                            gain = weight[nxt]                       # this rune completes a word
                            if want_path:
                                pass
                    elif weight[node] != 0.0:                        # previous rune ended a word: start another
                        nxt = children[0].get(x)
                        if nxt is not None:
                            node2 = nxt
                            if weight[nxt] != 0.0:
                                gain = weight[nxt]
                    if node2 is None:
                        continue
                    st = (j2, node2)
                    s2 = sc + gain
                    if want_path:
                        nodes.append((j2, node2, s2, nid, x))
                        cand = (s2, len(nodes) - 1)
                    else:
                        cand = (s2, None)
                    if st not in new or new[st][0] < s2:
                        new[st] = cand
                    dead = False
                elif mod == M and x == N:                            # the word space: forces a restart
                    st = (j2, 0)
                    cand = (sc, None) if not want_path else (sc, len(nodes))
                    if want_path:
                        nodes.append((j2, 0, sc, nid, -1))
                        cand = (sc, len(nodes) - 1)
                    if st not in new or new[st][0] < sc:
                        new[st] = cand
                    dead = False
                # x > N (or >= 30) is outside the plaintext alphabet: this drift is impossible
        if dead:
            return i / max(1, len(C)), DIE, None
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
    best = max(states.items(), key=lambda kv: kv[1][0])
    sc = best[1][0]
    path = None
    if want_path:
        path, nid = [], best[1][1]
        while nid > 0:
            path.append(nodes[nid][4])
            nid = nodes[nid][3]
        path.reverse()
    return 1.0, sc / max(1, len(C)), path


def objective(C, K, mod, maxdrift=2, width=40):
    frac, ws, _ = decode(C, K, mod, maxdrift, width)
    if ws == DIE:
        return frac - 2.0                       # dying early is bad, dying later is less bad: a gradient
    return 1.0 + ws


def climb(C, period, mod, restarts=3, passes=2, seed=5, maxdrift=2, width=40):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(restarts):
        K = [int(x) for x in rng.integers(0, mod, size=period)]
        sc = objective(C, K, mod, maxdrift, width)
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(mod):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = objective(C, K, mod, maxdrift, width)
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
    seq = [x for x in plain if 0 <= x < N]
    out = []
    for b in range(0, (len(seq) + 99) // 100):
        body = "".join("%02d" % int(x) for x in seq[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def plants(period=8, seed=3):
    """V-DELETE plant: survivors' runes are the truth. V-SILENT plant: visible non-space runes are the truth"""
    P = read("tier1_read_full.txt")
    rng = np.random.default_rng(seed)
    Kd = [int(x) for x in rng.integers(0, N, size=period)]
    A = strict_enc(P, Kd)
    keep = rng.random(len(A)) >= 0.187
    Cd = [c for c, k in zip(A, keep) if k]
    truth_d = [p for p, k in zip(P, keep) if k]
    words = open(os.path.join(C20, "tier1_read_full_latin.txt"), encoding="utf-8").read().split()
    SP = []
    for w in words:
        SP.extend(gp.keyword_to_indices(w))
        SP.append(N)
    Ks = [int(x) for x in rng.integers(0, M, size=period)]
    As = strict_enc(SP, Ks, M)
    Cs = [c for c in As if c < N]
    truth_s = [p for p, c in zip(SP, As) if c < N and p < N]
    return (Cd, truth_d, Kd, N, False), (Cs, truth_s, Ks, M, True)


def main():
    (children, weight), total = trie()
    print("trie: %d nodes, %d word tokens" % (len(children), total))
    (Cd, truth_d, Kd, modd, spd), (Cs, truth_s, Ks, mods, sps) = plants()
    for name, C, truth, K, mod, sp in (("V-DELETE", Cd, truth_d, Kd, modd, spd),
                                       ("V-SILENT", Cs, truth_s, Ks, mods, sps)):
        print("\n%s plant: %d printed runes, truth %d runes" % (name, len(C), len(truth)))
        print("  true key: objective %.4f" % objective(C, K, mod, 2, 60), flush=True)
        sc, Kf = climb(C, 8, mod, restarts=3, passes=2, width=60)
        frac, ws, path = decode(C, Kf, mod, 2, 60, want_path=True)
        pl = [x for x in (path or []) if 0 <= x < N]
        agree = sum(1 for a, b in zip(pl, truth) if a == b) / max(1, min(len(pl), len(truth)))
        print("  climb: %.4f, survived %.2f, word %.4f, agreement %.3f" % (sc, frac, ws, agree), flush=True)


if __name__ == "__main__":
    main()
