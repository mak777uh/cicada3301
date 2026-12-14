"""Local re-sync: phase repair with short lookahead instead of a global beam.

The within-word bigram run (lane_721) recovered the correct phase from the first rune - "SSEXPOUNDINGARECONDITE MATTER TO US"
against the true "WASEXPOUNDINGARECONDITE..." - with zero duplications, while the trie decoder with word-level reward never did.
What it cannot do is repair a phase that has drifted, because the global beam prefers the continuous path: it charges the splice
immediately and collects its benefit tens of runes later, which is the same delayed-reward asymmetry K-INST-289 named, one level
down.

So this lane does the opposite of a global search: walk the ciphertext once, and at every rune compare the two admissible next
phases - advance one key symbol, or duplicate the current one - by the bigram score of the *next few* emissions under each
hypothesis, with a fixed lookahead. The decision is local, paid and collected inside the same window, and the splice cost is the
only global term. If the phase truly needs 51 duplications over 1881 runes, a windowed decision should find them, because the
wrong phase is punished on the second rune of every word.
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
from lane_713_keyword_gate import keyword_cycle  # noqa: E402
from lane_721_word_bigram import bigram  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def lookahead(big, K, C, j, pos, L, prev):
    """bigram score of the next L emissions if we jump to key index j and walk forward without further splices"""
    p, s = len(K), 0.0
    for t in range(L):
        if pos + t >= len(C):
            break
        x = (C[pos + t] - K[(j + t) % p]) % N
        s += big[prev, x]
        prev = x
    return s


def resync(C, K, L=12, splice_cost=-8.0, max_splices=64):
    big = bigram()
    p, j, prev, out, used = len(K), 0, N, [], 0
    for pos, c in enumerate(C):
        if used < max_splices:
            a = lookahead(big, K, C, j + 1, pos, L, prev)
            b = lookahead(big, K, C, j + 2, pos, L, prev) + splice_cost
            j = j + 2 if b > a else j + 1
            if b > a:
                used += 1
        else:
            j += 1
        x = (c - K[j % p]) % N
        out.append(x)
        prev = x
    score = sum(big[0, 0] for _ in ()) or 0.0
    return out, used, score


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    out = {}
    for L in (6, 12, 24, 48):
        for cost in (-8.0, -4.0):
            print("\n=== resync lookahead %d, splice cost %.1f ===" % (L, cost), flush=True)
            for tier in ("1", "2", "3"):
                meta = com["tiers"][tier]
                C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
                slots = set(meta["block_hashes_padded"])
                plain, used, _ = resync(C, K, L=L, splice_cost=cost)
                h = hits(plain, slots)
                whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
                print("   tier %s: %d runes, %d splices, blocks %2d, whole %s | %s"
                      % (tier, len(plain), used, len(h), whole == meta["plaintext_sha256"],
                         gp.indices_to_translit(plain[:44])), flush=True)
                out["tier%s_L%d_c%.1f" % (tier, L, cost)] = {
                    "runes": len(plain), "blocks": h, "splices": used, "whole": whole == meta["plaintext_sha256"]}
    json.dump(out, open(os.path.join(HERE, "lane_722_resync.json"), "w"), indent=1)
    print("\nwrote lane_722_resync.json")


if __name__ == "__main__":
    main()
