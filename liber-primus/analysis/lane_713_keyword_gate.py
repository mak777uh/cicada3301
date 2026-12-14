"""Tier 1 from the keyword alone: if duplications are free, the text must fall out of MARIGOLD.

EXP-624 and EXP-625 excluded every condition on when a key symbol is duplicated, on one and on two symbols of history. What
remains is the null those hunts could not reject: the maker's key stream was MARIGOLD repeated, with a per-symbol duplication
drawn at about 2.7 %, and no condition at all. If that is the mechanism, then tier 1 is reproducible from the word alone - the
plaintext is forced by the ciphertext once the duplication placements are chosen, and the placements can be searched rather than
known.

This is the gate the keyword sweep of tiers 2 and 3 has been missing. The beam walks the printed ciphertext, at each rune
choosing between spending one key symbol and spending two (the second being a duplicate), plus the option that the rune is a
spliced interrupter that consumes nothing; the plaintext follows from the key, so the score only ranks trajectories and the
block hashes decide. If this recovers tier 1, the model is confirmed and a sweep over keywords becomes evidence. If it does not,
the model is wrong and the keyword sweep stays withheld.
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
KEYWORD = "MARIGOLD"
SPLICE_COST = -5.6      # log(8/1889): interrupters are rare
QUAD_MEAN = -7.5098    # mean log probability of a quadgram cell: each emitted rune is scored against this null,
                       # so a rune and a splice are compared as log-likelihood ratios instead of apples and oranges


def keyword_cycle(word):
    return [gp.keyword_to_indices(word)[i] for i in range(len(gp.keyword_to_indices(word)))]


def beam_decode(C, K, width=200, allow_splice=True):
    """states are (key index mod len(K), last three plaintext runes); moves are one key symbol, two, or a splice"""
    p = len(K)
    states = {(0, 3, 3, 3): (0.0, None)}
    back = []                       # (parent node id, plaintext rune or None for a splice)
    paths = {}
    node = 0
    for i, c in enumerate(C):
        new = {}
        for (j, a, b, cc), (sc, nid) in states.items():
            base = a * N ** 3 + b * N ** 2 + cc * N
            moves = []
            x1 = (c - K[j]) % N
            moves.append((x1, (j + 1) % p, None))
            x2 = (c - K[(j + 1) % p]) % N
            moves.append((x2, (j + 2) % p, None))          # one duplicate symbol spent
            if allow_splice and c == 0:
                moves.append((-1, j, "splice"))            # an interrupter: no key symbol, no plaintext rune
            for x, j2, tag in moves:
                if x == -1:
                    s2, st = sc + SPLICE_COST, (j2, a, b, cc)   # 8 of 1889 printed runes are splices: charge them
                    val = None
                else:
                    s2 = sc + (logt[base + x] - QUAD_MEAN)
                    st = (j2, b, cc, x)
                    val = x
                if st not in new or new[st][0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return None, -1e18
    best = max(states.values(), key=lambda t: t[0])
    out, nid = [], best[1]
    while nid is not None and nid >= 0:
        parent, val = back[nid]
        if val is not None:
            out.append(val)
        nid = parent
    return out[::-1], best[0] / max(1, len(C))


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle(KEYWORD)
    print("keyword %s -> %s (%d runes)" % (KEYWORD, K, len(K)))
    for tier in ("1", "2", "3"):
        meta = com["tiers"][tier]
        C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
        plain, score = beam_decode(C, K)
        if plain is None:
            print("tier %s: the beam died" % tier)
            continue
        h = hits(plain, set(meta["block_hashes_padded"]))
        whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        print("tier %s: %d printed runes -> %d plaintext runes, score %.4f, blocks %d, whole-text match %s"
              % (tier, len(C), len(plain), score, len(h), whole == meta["plaintext_sha256"]))
        print("   head: %s" % gp.indices_to_translit(plain[:90]))
        json.dump({"tier": tier, "keyword": KEYWORD, "blocks": h, "score": score,
                   "whole": whole == meta["plaintext_sha256"], "head": gp.indices_to_translit(plain[:120])},
                  open(os.path.join(HERE, "lane_713_keyword_gate_tier%s.json" % tier), "w"), indent=1)


if __name__ == "__main__":
    main()
