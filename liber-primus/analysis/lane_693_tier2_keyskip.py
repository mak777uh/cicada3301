"""Strict-filter decode with a beam, for tier 2's KEYSKIP variant.

Under the strict LP2 rule a printed rune is (plaintext + key symbol) mod 29, except that wherever the result would repeat
the previous cipher rune the generator spends one more key symbol and prints the new result instead.  That is the rule
that produced tier 1's unreadable last block, and it is the rule C17's KEYSKIP names.  Given the key, the printed text is
inverted by walking it: at each position either the current key symbol applies, or a skipped symbol is spent first and
the discarded output had to equal the previous cipher rune.  The second option is only legal where that equation holds,
so the branching is sparse but real, and a beam over the state (key phase, last three plaintext runes) keeps every
surviving trajectory instead of committing at the first fork.

Score of a trajectory is the sum of quadgram log probabilities of the plaintext it produces.  The climb never decides
anything on its own: the best key it proposes is then hashed against tier 2's committed blocks.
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
import qscreen  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
tab = np.exp(qscreen.quad_table())
tab /= tab.sum()
logt = np.log(tab + 1e-12)


def beam(C, K, width=8):
    """best score over trajectories; the phase and the last three plaintext runes are the state"""
    p = len(K)
    states = {(0, 3, 3, 3): 0.0}
    prev = None
    for i, v in enumerate(C):
        new = {}
        for (j, a, b, c), sc in states.items():
            opts = [((v - K[j % p]) % N, (j + 1) % p)]
            if prev is not None:
                p2 = ((prev - K[j % p]) % N, (j + 2) % p)
                if (p2[0] + K[(j + 1) % p]) % N == v:
                    opts.append(p2)
            base = a * N ** 3 + b * N ** 2 + c * N
            for val, jj in opts:
                s2 = sc + logt[base + val]
                st = (jj, b, c, val)
                if st not in new or new[st] < s2:
                    new[st] = s2
        if len(new) > width:
            items = sorted(new.items(), key=lambda kv: -kv[1])[:width]
            new = dict(items)
        states = new
        prev = v
        if not states:
            return -1e18
    return max(states.values()) / max(1, len(C))


def trace(C, K, width=8):
    """the plaintext of the best trajectory, with parent links kept"""
    p = len(K)
    nodes = [(0, 3, 3, 3, 0.0, -1, -1)]      # j,a,b,c,score,parent,val
    states = {(0, 3, 3, 3): (0.0, 0)}
    prev = None
    for i, v in enumerate(C):
        new = {}
        for (j, a, b, c), (sc, nid) in states.items():
            opts = [((v - K[j % p]) % N, (j + 1) % p)]
            if prev is not None:
                p2 = ((prev - K[j % p]) % N, (j + 2) % p)
                if (p2[0] + K[(j + 1) % p]) % N == v:
                    opts.append(p2)
            base = a * N ** 3 + b * N ** 2 + c * N
            for val, jj in opts:
                s2 = sc + logt[base + val]
                st = (jj, b, c, val)
                if st not in new or new[st][0] < s2:
                    nodes.append((jj, b, c, val, s2, nid, val))
                    new[st] = (s2, len(nodes) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        prev = v
        if not states:
            return None
    best = max(states.values(), key=lambda t: t[0])
    out, nid = [], best[1]
    while nid > 0:
        out.append(nodes[nid][6])
        nid = nodes[nid][5]
    return out[::-1]


def hits(plain, slots):
    out = []
    for b in range(0, (len(plain) + 99) // 100):
        blk = plain[100 * b:100 * b + 100]
        body = "".join("%02d" % int(x) for x in blk)
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def climb(tier, period, restarts=3, passes=2, seed=5, width=8):
    meta = com["tiers"][tier]
    slots = set(meta["block_hashes_padded"])
    txt = open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read()
    C = gp.runes_to_indices(txt)
    rng = np.random.default_rng(seed)
    best = None
    for r in range(restarts):
        K = [int(x) for x in rng.integers(0, N, size=period)]
        sc = beam(C, K, width)
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(N):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = beam(C, K, width)
                    if s2 > keep_sc:
                        keep_sc, keep_v = s2, v
                K[j] = keep_v
                if keep_v != keep:
                    improved, sc = True, keep_sc
            if not improved:
                break
        plain = trace(C, K, width)
        h = hits(plain, slots) if plain else []
        print("  restart %d: %.4f  key %s  hits %s" % (r, sc, K, h), flush=True)
        print("    head: %s" % "".join(gp.IDX_TO_TRANS[int(x)] for x in (plain or [])[:110]), flush=True)
        if best is None or sc > best[0]:
            best = (sc, K[:], h, plain)
        if h:
            break
    return best


if __name__ == "__main__":
    arg = sys.argv[1:] or ["2"]
    tier = arg[0]
    periods = [int(x) for x in arg[1:]] or [8, 16]
    out = {}
    for period in periods:
        print("\n=== tier %s, KEYSKIP (strict filter), period %d" % (tier, period), flush=True)
        sc, K, h, plain = climb(tier, period)
        out["tier%s_keyskip_p%d" % (tier, period)] = {"score": sc, "key": K, "hits": h,
                                                      "head": "".join(gp.IDX_TO_TRANS[int(x)] for x in (plain or [])[:300])}
    path = os.path.join(HERE, "lane_693_tier2_keyskip.json")
    json.dump(out, open(path, "w"), indent=1)
    print("\nwrote %s" % path)
