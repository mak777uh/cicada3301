"""Wordhood as a constraint inside the search: trie state carried beside the key index.

K-INST-288 concluded that a re-ranking cannot fix tier 1's residual because it only chooses among paths the quadgram model already
kept, and named the alternative: carry the dictionary trie in the search state, so a path that leaves the lexicon is dropped as it
is walked rather than penalised afterwards. State becomes (key index, splices used, trie node); every emitted rune must extend a
word or start one, and the score is a sum - log frequency of each completed word, a fixed penalty per word boundary so chopping
does not pay, a fixed cost per gap rune that no word covers, and the splice cost. Sums are used rather than per-rune averages
because EXP-628 measured how a per-rune average flatters a path that deletes awkward runes.

The gate is the same as always: tier 1 must reach 19 of 19 committed blocks from MARIGOLD alone, or the instrument is not ready to
say anything about tiers 2 and 3.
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
from lane_713_keyword_gate import keyword_cycle  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
WORD_PEN = 9.0        # per word boundary, so a path of two-rune "words" cannot outscore real ones
GAP_COST = -9.0       # per rune no dictionary word covers
SPLICE_COST = -8.0    # per spliced interrupter, charged above its true rate to stop the beam eating text


def trie_decode(C, K, max_splices=12, width=400):
    children, weight = ws.trie()
    p = len(K)
    states = {(0, 0, 0): (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, used, node), (sc, nid) in states.items():
            opts = [(c - K[j]) % N, (c - K[(j + 1) % p]) % N, None, None]
            opts[2] = (c - K[j]) % N          # same rune, but treated as a gap rather than a word letter
            if c == 0 and used < max_splices:
                moves = [((c - K[j]) % N, (j + 1) % p, used, False),
                         ((c - K[(j + 1) % p]) % N, (j + 2) % p, used, False),
                         (-1, j, used + 1, False)]
            else:
                moves = [((c - K[j]) % N, (j + 1) % p, used, False),
                         ((c - K[(j + 1) % p]) % N, (j + 2) % p, used, False)]
            for x, j2, u2, _ in moves:
                if x == -1:
                    cand = (sc + SPLICE_COST, (j2, u2, node), None)
                else:
                    cands = []
                    nxt = children[node].get(x)
                    if nxt is not None:
                        gain = weight[nxt] - WORD_PEN if weight[nxt] != 0.0 else 0.0
                        cands.append((gain, nxt, x))
                    if weight[node] != 0.0:                      # this rune starts a new word
                        start = children[0].get(x)
                        if start is not None:
                            gain = weight[start] - WORD_PEN if weight[start] != 0.0 else 0.0
                            cands.append((gain, start, x))
                    cands.append((GAP_COST, 0, x))               # uncovered rune: allowed, and charged
                    for gain, node2, val in cands:
                        st = (j2, u2, node2)
                        s2 = sc + gain
                        if st not in new or new[st][0] < s2:
                            back.append((nid, val))
                            new[st] = (s2, len(back) - 1)
                    continue
                st, s2 = cand[1], cand[0]
                if st not in new or new[st][0] < s2:
                    back.append((nid, None))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return None, -1e18
    best = max(states.values(), key=lambda t: t[0])
    out, nid = [], best[1]
    while nid > 0:
        parent, val = back[nid]
        if val is not None:
            out.append(val)
        nid = parent
    return out[::-1], best[0]


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    out = {}
    for tier in ("1", "2", "3"):
        meta = com["tiers"][tier]
        C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
        slots = set(meta["block_hashes_padded"])
        plain, sc = trie_decode(C, K)
        if plain is None:
            print("tier %s: the trie beam died" % tier)
            continue
        h = hits(plain, slots)
        whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        print("tier %s: %d printed -> %d plaintext runes, score %.1f, blocks %d, whole %s"
              % (tier, len(C), len(plain), sc, len(h), whole == meta["plaintext_sha256"]))
        print("   head: %s" % gp.indices_to_translit(plain[:80]), flush=True)
        out["tier%s" % tier] = {"runes": len(plain), "blocks": h, "score": sc,
                                "whole": whole == meta["plaintext_sha256"]}
    json.dump(out, open(os.path.join(HERE, "lane_720_trie_state.json"), "w"), indent=1)
    print("\nwrote lane_720_trie_state.json")


if __name__ == "__main__":
    main()
