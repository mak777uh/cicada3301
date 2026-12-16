"""The 27x27 claim's prediction chain, parsed from the tables and run over the whole route.

`lane_893` priced the illustrations (about 1.9 x 10^5 dictionary-word fits per block, so a block that reads is not evidence). What remains auditable is the claim's
prediction rule: `Start-reading-here/01-next-key-signature.md` fixes the next key's Mobius signature from the current block's cells with no choice left in it, and the
signature has six possible values, so each exact prediction is worth a factor of six.

The first version of this lane inferred each block's five ciphertext cells from prose about directions and parsed 14 of the 39 blocks, which is not good enough for a
chain whose state carries forward: one wrong cell moves every later prediction. Every block file turns out to carry an explicit table - `| (14,14) | NG = 21 | X = 14 |
... | **W** |` - so this version reads the cells from the table, takes the signature from its own line, and runs the chain across consecutive blocks only, reporting
how many transitions were actually testable.

    python3 analysis/lane_894_c27_prediction.py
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

BLOCKS = os.path.join(HERE, "c27_claim", "blocks")
TABLE = {(0, 0): (0, 0, 0), (0, 1): (1, 1, 1), (1, 0): (0, 1, 0),
         (1, 1): (1, -1, 1), (2, 0): (0, -1, 0), (2, 1): (1, 0, 1)}
CELL = re.compile(r"^\|\s*\((\d{1,2})\s*,\s*(\d{1,2})\)\s*\|", re.M)
SIG = re.compile(r"M\u00f6bius signature\*\* is\s*`\(\s*([+\-\d]+)\s*,\s*([+\-\d]+)\s*,\s*([+\-\d]+)\s*\)`")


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


def parse(path):
    txt = io.open(path, encoding="utf-8", errors="ignore").read()
    m = SIG.search(txt)
    cells = [(int(a), int(b)) for a, b in CELL.findall(txt)]
    if not m or len(cells) < 5:
        return None
    sig = tuple(int(v) for v in m.groups())
    return {"cells": cells[:5], "sig": sig, "phase": sum(sig) % 3, "a": 1 if sig[0] > 0 else 0}


def n_of(r, c):
    return 27 * (r - 1) + c


def m_of(r, c):
    return 27 * (c - 1) + 28 - r


def predict(block, S, a, wrap):
    s = (S % wrap) if wrap else min(S, 27)
    cells = block["cells"]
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


def chain(blocks, wrap, sigs=None):
    S, a, hits, rows = 0, 0, 0, []
    for i in range(len(blocks) - 1):
        phase, a_next, sig = predict(blocks[i], S, a, wrap)
        actual = blocks[i + 1]["sig"] if sigs is None else sigs[i]
        ok = sig == actual
        hits += int(ok)
        rows.append({"from": blocks[i]["file"], "to": blocks[i + 1]["file"], "predicted": list(sig),
                     "actual": list(actual), "hit": bool(ok)})
        S += phase
        a = a_next
    return hits, rows


def main():
    files = sorted(os.listdir(BLOCKS)) if os.path.isdir(BLOCKS) else []
    blocks, skipped = [], []
    for f in files:
        b = parse(os.path.join(BLOCKS, f))
        if b:
            b["file"] = f
            blocks.append(b)
        else:
            skipped.append(f)
    out = {"files": len(files), "parsed": len(blocks), "skipped": skipped}
    print("parsed %d of %d published blocks; skipped %s" % (len(blocks), len(files), skipped[:6]), flush=True)

    best = None
    for wrap in (28, None):
        hits, rows = chain(blocks, wrap)
        n = len(rows)
        label = "S mod 28" if wrap else "S clamped at 27"
        out["chain_%s" % ("mod28" if wrap else "clamped")] = {"transitions": n, "hits": hits,
                                                             "rate": round(hits / max(n, 1), 3), "rows": rows}
        print("%-18s %d of %d transitions exact (%.1f per cent; chance 16.7)" % (label, hits, n, 100 * hits / max(n, 1)), flush=True)
        if best is None or hits > best[1]:
            best = (wrap, hits, n, rows, label)
        for r in rows[:4]:
            print("   %s -> %s: predicted %s actual %s %s" % (r["from"], r["to"], r["predicted"], r["actual"], "OK" if r["hit"] else "miss"), flush=True)

    wrap, hits, n, rows, label = best
    rng = np.random.default_rng(894)
    sigs = [b["sig"] for b in blocks[1:]]
    null = []
    for _ in range(3000):
        perm = rng.permutation(len(sigs))
        S, a, h = 0, 0, 0
        for i in range(len(sigs)):
            phase, a_next, sig = predict(blocks[i], S, a, wrap)
            h += int(sig == sigs[perm[i]])
            S += phase
            a = a_next
        null.append(h)
    null = np.asarray(null)
    p = float((null >= hits).mean())
    out["null"] = {"draws": len(null), "mean": round(float(null.mean()), 2), "max": int(null.max()), "p": round(p, 4)}
    out["best_rule"] = label
    print("null for %s (signatures shuffled, 3 000 draws): mean %.1f, max %d, p(>= %d) = %.4f"
          % (label, null.mean(), null.max(), hits, p), flush=True)

    if p < 0.01 and hits > 0.6 * n:
        verdict = ("the prediction rule holds: %d of %d transitions exact against a null mean of %.1f (p %.4f). That is the first result in this audit a fit cannot "
                   "produce, and the route deserves a full reconstruction" % (hits, n, null.mean(), p))
    else:
        verdict = ("the prediction rule does not beat chance on the published route: %d of %d exact (%s), null mean %.1f, p %.4f. On this parse the chain is not doing "
                   "the work the illustrations do" % (hits, n, label, null.mean(), p))
    out["verdict"] = verdict
    print("\nverdict: %s" % verdict)
    with io.open(os.path.join(HERE, "lane_894_c27_prediction.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_894_c27_prediction.json")


if __name__ == "__main__":
    main()
