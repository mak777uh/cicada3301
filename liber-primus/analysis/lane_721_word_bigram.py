"""Pay the letter, not the word: a within-word bigram model that makes the reward immediate.

K-INST-289 diagnosed the failure of the trie decoder as delayed reward - letters free, price at the word boundary - and named the
fix: a per-letter within-word model. This builds it. Every rune sequence in the 292 514-word lexicon contributes to bigram counts
weighted by how frequent that word is, with a start marker so that word-initial letters are scored too; the score of emitting a
rune is then log P(rune | previous rune of the same word), available the instant the rune is produced.

That removes the asymmetry that broke the beam: a wrong phase is punished on its second rune instead of at the end of a word it
never finishes. The decoder state is (key index, splices used, previous rune) and the score is a sum of those log probabilities
plus the splice cost; the committed blocks are the judge, and tier 1 is the gate.
"""
import hashlib
import json
import math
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
START = N            # word-initial marker
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
SPLICE_COST = -8.0
_BIG = None


def bigram():
    """log P(rune | previous rune within the same word), estimated over the lexicon weighted by word frequency"""
    global _BIG
    if _BIG is not None:
        return _BIG
    V = ws.vocab()
    counts = np.zeros((N + 1, N), dtype=np.float64)
    for seq, logp in V.items():
        w = math.exp(logp)
        prev = START
        for x in seq:
            counts[prev, x] += w
            prev = x
    counts += 0.5                                         # smoothing so an unseen bigram is expensive but not infinite
    probs = counts / counts.sum(axis=1, keepdims=True)
    _BIG = np.log(probs)
    print("within-word bigrams: %d words, %d rows" % (len(V), probs.shape[0]))
    return _BIG


def decode(C, K, max_splices=14, width=600, use_quad=False, quad_weight=1.0):
    big = bigram()
    logt = None
    if use_quad:
        from lane_715_book_model import book_logt
        logt = book_logt()
    p = len(K)
    states = {(0, 0, START, 3, 3, 3): (0.0, -1)}          # key, splices, prev-in-word, last3
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, used, prev, a, b, cc), (sc, nid) in states.items():
            moves = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < max_splices:
                moves.append((-1, j, used + 1))
            for x, j2, u2 in moves:
                if x == -1:
                    s2, st, val = sc + SPLICE_COST, (j2, u2, prev, a, b, cc), None
                else:
                    gain = big[prev, x]
                    if logt is not None:
                        gain += quad_weight * logt[a * N ** 3 + b * N ** 2 + cc * N + x]
                    s2, st, val = sc + gain, (j2, u2, x, b, cc, x), x
                if st not in new or new[st][0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return None, -1e18, 0
    best = max(states.items(), key=lambda kv: kv[1][0])
    out, nid = [], best[1][1]
    while nid > 0:
        parent, val = back[nid]
        if val is not None:
            out.append(val)
        nid = parent
    return out[::-1], best[1][0] / max(1, len(C)), best[0][1]


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    out = {}
    for use_quad, weight in ((False, 0.0), (True, 1.0), (True, 3.0)):
        print("\n=== within-word bigrams%s ===" % (" + book quadgrams x%.1f" % weight if use_quad else " only"))
        for tier in ("1", "2", "3"):
            meta = com["tiers"][tier]
            C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
            slots = set(meta["block_hashes_padded"])
            plain, sc, used = decode(C, K, use_quad=use_quad, quad_weight=weight)
            if plain is None:
                print("   tier %s: beam died" % tier)
                continue
            h = hits(plain, slots)
            whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
            print("   tier %s: %d runes, %d splices, score %.3f, blocks %2d, whole %s | %s"
                  % (tier, len(plain), used, sc, len(h), whole == meta["plaintext_sha256"],
                     gp.indices_to_translit(plain[:44])), flush=True)
            out["tier%s_%s" % (tier, "both" if use_quad else "bigram")] = {
                "runes": len(plain), "blocks": h, "splices": used, "score": sc,
                "whole": whole == meta["plaintext_sha256"]}
    json.dump(out, open(os.path.join(HERE, "lane_721_word_bigram.json"), "w"), indent=1)
    print("\nwrote lane_721_word_bigram.json")


if __name__ == "__main__":
    main()
