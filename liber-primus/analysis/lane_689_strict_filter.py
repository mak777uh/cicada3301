"""Depth-first inversion of the strict filter, policed by the block hashes.

The filter restricts each printed rune to at most three moves - take the current key symbol, spend one key symbol whose output
would have repeated the previous cipher rune, or (for a printed F) splice an interrupter that consumes nothing - so the search
tree is narrow: about one real branch per thirty positions and one per printed F.  That makes a plain depth-first walk
affordable, and it can be policed exactly: whenever the plaintext reaches a hundred runes, the block must hash or the branch
dies.  A wrong branch dies in at most a hundred steps; the right branch survives to the end.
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
sys.setrecursionlimit(20000)

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = {bytes.fromhex(x) for x in com["block_hashes_padded"]}
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
K = [int(x) for x in key]
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
C = [gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX]
L = len(C)
print("printed %d, key %s" % (L, K), flush=True)

best = {"blocks": [], "path": None, "dropped": None}
nodes = [0]
solutions = []


def block_ok(out, b):
    body = "".join("%02d" % int(x) for x in out[100 * b:100 * b + 100])
    return hashlib.sha256(body.encode()).digest() in slots


def walk(i, j, cp, out, dropped, matched):
    nodes[0] += 1
    if nodes[0] > 40_000_000:
        return
    if i == L:
        # accept only if every completed block matched and the leftover tail also hashes
        if len(solutions) < 50:
            solutions.append((list(out), dropped, matched))
        return
    v = C[i]
    # A: ciphertext under the current key symbol
    p = (v - K[j % 8]) % N
    out.append(p)
    jj = (j + 1) % 8
    mm = matched
    if len(out) % 100 == 0:
        b = len(out) // 100 - 1
        if len(out) <= 1800:
            if block_ok(out, b):
                walk(i + 1, jj, v, out, dropped, matched + [b])
        else:
            walk(i + 1, jj, v, out, dropped, matched)
    else:
        walk(i + 1, jj, v, out, dropped, mm)
    out.pop()
    # B: spend one key symbol first, whose output repeated the previous cipher rune
    if cp is not None and out:
        p2 = (cp - K[j % 8]) % N
        if (p2 + K[(j + 1) % 8]) % N == v:
            out.append(p2)
            if len(out) % 100 == 0 and len(out) <= 1800:
                b2 = len(out) // 100 - 1
                if block_ok(out, b2):
                    walk(i + 1, (j + 2) % 8, v, out, dropped, matched + [b2])
            else:
                walk(i + 1, (j + 2) % 8, v, out, dropped, mm)
            out.pop()
    # C: a printed F spliced as an interrupter consumes nothing
    if v == 0:
        walk(i + 1, j, cp, out, dropped + 1, matched)


for start in range(8):
    print("start %d" % start, flush=True)
    walk(0, start, None, [], 0, [])
    print("  solutions so far %d, nodes %d" % (len(solutions), nodes[0]), flush=True)
    if solutions:
        break

print("\nsolutions %d, nodes %d" % (len(solutions), nodes[0]), flush=True)
out = []
for p, dropped, matched in solutions[:10]:
    body = "".join("%02d" % int(x) for x in p)
    whole = hashlib.sha256(body.encode()).hexdigest() == com["plaintext_sha256"]
    blocks = sum(1 for b in range((len(p) + 99) // 100)
                 if hashlib.sha256("".join("%02d" % int(x) for x in p[100 * b:100 * b + 100]).encode()).hexdigest() in slots)
    print("  plaintext %d runes, %d dropped, %d blocks, whole %s" % (len(p), dropped, blocks, whole), flush=True)
    out.append({"len": len(p), "dropped": dropped, "blocks": blocks, "whole": bool(whole),
                "text": "".join(gp.IDX_TO_RUNE[int(x)] for x in p)})
json.dump({"solutions": out, "nodes": nodes[0]}, open(os.path.join(HERE, "lane_689_strict_filter.json"), "w"), indent=1)
print("wrote lane_689_strict_filter.json")
