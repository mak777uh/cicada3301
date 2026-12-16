"""The 27x27 route in one table, and the chain run over it: signatures computed from the corpus, not read from the prose.

`lane_894` implemented the claim's next-key-signature rule and could only test four transitions, because each of the 39 published blocks is prose with its own layout.
This lane builds the table that was missing. For every block it extracts two things - the five ciphertext cells and the three node cells - and then computes the block's
signature **from the corpus runes at the node**, using the claim's own definition: for the derived key `(a, phi(b), c)` the signature holds `mu(phi(.))` of each of its
three indices, the phase is their sum mod 3, and the shared outer value is the sign of the first. Nothing in that depends on what the block's prose asserts, which is
the point: a signature that comes from the corpus is not something the author can choose.

Three parsers run per block, most specific first, and the first that yields five consecutive cells wins:

  * the computation table, whose rows begin `| (14,14) | NG = 21 | X = 14 | ...`;
  * an explicit arrow run, `(14,14) -> (14,15) -> ...`;
  * the start cell named in the section that locates it, plus the direction word in that section.

Nodes come from the bullet lines that name `Left`, `Center`, `Right` or `Top`, `Center`, `Bottom`. Coverage is reported block by block, and the chain is scored over
consecutive blocks only, against a null that keeps the rule, the cells and the state and permutes only the signatures it is scored against.

    python3 analysis/lane_895_c27_route.py
"""
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

BLOCKS = os.path.join(HERE, "c27_claim", "blocks")
TABLE = {(0, 0): (0, 0, 0), (0, 1): (1, 1, 1), (1, 0): (0, 1, 0),
         (1, 1): (1, -1, 1), (2, 0): (0, -1, 0), (2, 1): (1, 0, 1)}
RUNES = cc.RUNES
IDX = cc.IDX
PAIR = re.compile(r"\(\s*(\d{1,2})\s*,\s*(\d{1,2})\s*\)")
ROW = re.compile(r"^\|\s*\((\d{1,2})\s*,\s*(\d{1,2})\)\s*\|", re.M)
BULLET = re.compile(r"\*\*(Left|Right|Center|Top|Bottom):\*\*\s*`?([A-Z\u16A0-\u16FF]{1,3})?\s*\((\d{1,2})\s*,\s*(\d{1,2})\)", re.M)


def mu(n):
    if n <= 0:
        return 0
    x, k, f = n, 0, 2
    while f * f <= x:
        if x % f == 0:
            x //= f
            if x % f == 0:
                return 0
            k += 1
        f += 1
    if x > 1:
        k += 1
    return -1 if k % 2 else 1


def phi(n):
    if n <= 0:
        return 0
    x, out, f = n, n, 2
    res = 1
    while f * f <= x:
        if x % f == 0:
            pk = 1
            while x % f == 0:
                x //= f
                pk *= f
            res *= pk - pk // f
        f += 1
    if x > 1:
        res *= x - 1
    return res


def cells_from(txt):
    """five consecutive cells, by three strategies"""
    rows = [(int(a), int(b)) for a, b in ROW.findall(txt)]
    for i in range(len(rows) - 4):
        w = rows[i:i + 5]
        if collinear(w):
            return w, "table"
    arrows = PAIR.findall(txt)
    seq = [(int(a), int(b)) for a, b in arrows]
    for i in range(len(seq) - 4):
        w = seq[i:i + 5]
        if collinear(w):
            return w, "arrows"
    sec = txt.split("Locate the ciphertext start")[-1] if "Locate the ciphertext start" in txt else ""
    m = PAIR.search(sec)
    if m:
        r0, c0 = int(m.group(1)), int(m.group(2))
        low = sec.lower()
        if " up" in low and "down" not in low:
            dr, dc = -1, 0
        elif "down" in low and " up" not in low:
            dr, dc = 1, 0
        elif "left" in low and "right" not in low:
            dr, dc = 0, -1
        else:
            dr, dc = 0, 1
        w = [(r0 + dr * i, c0 + dc * i) for i in range(5)]
        if all(1 <= r <= 27 and 1 <= c <= 27 for r, c in w):
            return w, "start+direction"
    return None, None


def collinear(w):
    rs = {r for r, _c in w}
    cs = {c for _r, c in w}
    if len(rs) == 1:
        cols = [c for _r, c in w]
        return sorted(cols) == list(range(min(cols), min(cols) + 5))
    if len(cs) == 1:
        rws = [r for r, _c in w]
        return sorted(rws) == list(range(min(rws), min(rws) + 5))
    return False


def node_from(txt):
    got = {}
    for side, rune, r, c in BULLET.findall(txt):
        got[side] = (int(r), int(c), rune or "")
    if all(k in got for k in ("Left", "Center", "Right")):
        order = ("Left", "Center", "Right")
    elif all(k in got for k in ("Top", "Center", "Bottom")):
        order = ("Top", "Center", "Bottom")
    else:
        return None
    return [got[k] for k in order]


def signature_from_corpus(a, node):
    """the claim's definition, on the runes the corpus actually holds at the node"""
    idx = []
    for r, c, _name in node:
        p = 27 * (r - 1) + c - 1
        if not (0 <= p < len(a)):
            return None
        idx.append(int(a[p]))
    derived = [idx[0], phi(idx[1]) % 29, idx[2]]
    sig = tuple(mu(phi(k % 29)) for k in derived)
    return sig


def n_of(r, c):
    return 27 * (r - 1) + c


def m_of(r, c):
    return 27 * (c - 1) + 28 - r


def predict(cells, S, a):
    s = S % 28
    if s < 7:
        phase = (1 + sum(mu(n_of(r, c)) for r, c in cells)) % 3
    elif s < 14:
        phase = sum(mu(730 - n_of(r, c)) for r, c in cells) % 3
    elif s < 21:
        phase = (1 + sum(mu(730 - n_of(r, c)) for r, c in cells)) % 3
    else:
        phase = sum(mu(n_of(r, c)) for r, c in cells) % 3
    col = min(c for _r, c in cells)
    bottom = max(r for r, c in cells if c == col)
    a_next = (a + (0 if mu(m_of(bottom, col)) == 0 else 1)) % 2
    return phase, a_next, TABLE[(phase % 3, a_next)]


def main():
    runes, _pages = cc.load()
    a_corp = np.asarray(runes, dtype=np.int64)
    files = sorted(os.listdir(BLOCKS)) if os.path.isdir(BLOCKS) else []
    blocks, log = [], []
    for f in files:
        txt = io.open(os.path.join(BLOCKS, f), encoding="utf-8", errors="ignore").read()
        cells, how = cells_from(txt)
        node = node_from(txt)
        sig = signature_from_corpus(a_corp, node) if node else None
        entry = {"file": f, "cells": cells, "how": how,
                 "node": node, "sig_corpus": list(sig) if sig else None}
        log.append(entry)
        if cells and sig:
            blocks.append({"file": f, "cells": cells, "sig": sig, "node": node})
    out = {"files": len(files), "usable": len(blocks), "log": log}
    print("usable blocks (five cells + a node whose runes give a signature): %d of %d" % (len(blocks), len(files)), flush=True)
    miss = [e["file"] for e in log if not (e["cells"] and e["sig_corpus"])]
    print("missing: %s%s" % (miss[:8], " ..." if len(miss) > 8 else ""), flush=True)

    S, a, hits, rows = 0, 0, 0, []
    for i in range(len(blocks) - 1):
        phase, a_next, sig = predict(blocks[i]["cells"], S, a)
        actual = blocks[i + 1]["sig"]
        ok = sig == actual
        hits += int(ok)
        rows.append({"from": blocks[i]["file"], "to": blocks[i + 1]["file"], "predicted": list(sig),
                     "actual": list(actual), "hit": bool(ok)})
        S += phase
        a = a_next
    n = len(rows)
    out["chain"] = {"transitions": n, "hits": hits, "rate": round(hits / max(n, 1), 3), "rows": rows}
    print("chain: %d of %d transitions exact (%.1f per cent; chance 16.7)" % (hits, n, 100 * hits / max(n, 1)), flush=True)
    for r in rows[:8]:
        print("   %s -> %s: predicted %s actual %s %s" % (r["from"], r["to"], r["predicted"], r["actual"], "OK" if r["hit"] else "miss"), flush=True)

    rng = np.random.default_rng(895)
    sigs = [b["sig"] for b in blocks[1:]]
    null = []
    for _ in range(3000):
        perm = rng.permutation(len(sigs))
        S, a, h = 0, 0, 0
        for i in range(len(sigs)):
            phase, a_next, sig = predict(blocks[i]["cells"], S, a)
            h += int(sig == sigs[perm[i]])
            S += phase
            a = a_next
        null.append(h)
    null = np.asarray(null)
    p = float((null >= hits).mean())
    out["null"] = {"draws": 3000, "mean": round(float(null.mean()), 2), "max": int(null.max()), "p": round(p, 5)}
    print("null (signatures permuted, 3 000 draws): mean %.2f, max %d, p(>= %d) = %.5f" % (null.mean(), null.max(), hits, p), flush=True)
    out["verdict"] = ("the rule survives the corpus-derived test: %d of %d transitions exact, null mean %.2f, p %.5f" % (hits, n, null.mean(), p)
                      if p < 0.01 and hits > 0.6 * n else
                      "with signatures computed from the corpus and %d parseable transitions, the rule is exact %d times (null mean %.2f, p %.4f)" % (n, hits, null.mean(), p))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_895_c27_route.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_895_c27_route.json")


if __name__ == "__main__":
    main()
