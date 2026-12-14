"""Two rewards at once: prefix-count word model plus the book quadgrams, and the count of committed blocks decides.

lane_727 was the first word-level decoder in this thread to get the *shape* of tier 1 right - 1889 printed runes to 1881
plaintext letters with exactly 8 interrupters, the same counts the published solution has - and its opening forty runes are the
true text letter for letter. It reached 4 of 19 committed blocks, against 13 for the quadgram beam of lane_715. The two rewards
measure different things: quadgrams know this book, the trie knows English words. So this lane adds them, with the quadgram term
weighted, and lets the block count choose.

Duplicates stay free, interrupters cost log(8/1889), word ends cost their terminal mass. The judge is unchanged.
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
from lane_713_keyword_gate import keyword_cycle, SPLICE_COST  # noqa: E402
from prefixmodel import model  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
QUAD = None


def quad_table():
    global QUAD
    if QUAD is None:
        from lane_715_book_model import book_logt
        QUAD = book_logt()
    return QUAD


def decode(C, K, width=400, max_splices=40, wq=1.0):
    pm = model()
    logt = quad_table() if wq else None
    p = len(K)
    states = {(0, 0, ()): (0.0, ())}

    def push(new, st, sc, path):
        cur = new.get(st)
        if cur is None or cur[0] < sc:
            new[st] = (sc, path)

    for c in C:
        new = {}
        for (j, used, buf), (sc, path) in states.items():
            tail = path[-3:] if len(path) >= 3 else (3,) * (3 - len(path)) + path
            base = tail[0] * N ** 3 + tail[1] * N ** 2 + tail[2] * N
            moves = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < max_splices:
                moves.append((-1, j, used + 1))
            for x, j2, u2 in moves:
                if x == -1:
                    push(new, (j2, u2, buf), sc + SPLICE_COST, path)
                    if buf:
                        push(new, (j2, u2, ()), sc + SPLICE_COST + pm.stop(buf), path)
                else:
                    s2 = sc + pm.step(buf, x)
                    if logt is not None:
                        s2 += wq * logt[base + x]
                    buf2 = (buf + (x,))[-14:]
                    path2 = path + (x,)
                    push(new, (j2, u2, buf2), s2, path2)
                    push(new, (j2, u2, ()), s2 + pm.stop(buf2), path2)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return None, -1e18, 0
    best = max(states.items(), key=lambda kv: kv[1][0])
    return list(best[1][1]), best[1][0] / max(1, len(C)), best[0][1]


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    meta = com["tiers"]["1"]
    C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    slots = set(meta["block_hashes_padded"])
    out = {}
    for wq in (0.5, 1.0, 2.0, 4.0):
        plain, sc, used = decode(C, K, wq=wq)
        h = hits(plain, slots)
        whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        print("wq=%.1f: %d letters, %d interrupters, score %.3f, blocks %2d of 19, whole %s | %s"
              % (wq, len(plain), used, sc, len(h), whole == meta["plaintext_sha256"],
                 gp.indices_to_translit(plain[:40])), flush=True)
        out["wq%.1f" % wq] = {"letters": len(plain), "blocks": h, "interrupters": used, "score": sc,
                              "whole": whole == meta["plaintext_sha256"],
                              "head": gp.indices_to_translit(plain[:120])}
    json.dump(out, open(os.path.join(HERE, "lane_728_combined.json"), "w"), indent=1)
    print("\nwrote lane_728_combined.json")


if __name__ == "__main__":
    main()
