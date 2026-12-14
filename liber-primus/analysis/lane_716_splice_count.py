"""Force the splice count and ask each candidate: which number of splices matches the most committed blocks?

With the book-trained model tier 1 reaches 13 of 19 blocks but decodes 1 882 runes against the true 1 881 - one rune too many,
which shifts everything after it and breaks the tail. The splice count is a free parameter the score trades away (it prefers 7
where the truth has 8), and it is also the parameter that decides length. So this lane keeps the best path *per splice count*
instead of the best overall, hashes every one of them, and reports the block count as a function of splices used.

This is the cheapest possible way to find out whether the remaining six blocks are a counting problem or a ranking problem: if
one splice count reaches 19 of 19, tier 1 is reproduced from MARIGOLD alone and the keyword sweep of tiers 2 and 3 becomes
evidence. If every count plateaus below 19, the ranking is wrong and the model needs to be better, not the count.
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
from lane_715_book_model import book_logt  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
SPLICE_COST = -5.6


def beam_by_splices(C, K, max_splices=14, width=900):
    """the best path for every splice count that survives, returned as {count: (score, plaintext)}"""
    logt = book_logt()
    p = len(K)
    states = {(0, 3, 3, 3, 0): (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, a, b, cc, used), (sc, nid) in states.items():
            base = a * N ** 3 + b * N ** 2 + cc * N
            opts = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < max_splices:
                opts.append((-1, j, used + 1))
            for x, j2, u2 in opts:
                if x == -1:
                    s2, st, val = sc + SPLICE_COST, (j2, a, b, cc, u2), None
                else:
                    s2 = sc + logt[base + x]
                    st, val = (j2, b, cc, x, u2), x
                if st not in new or new[st][0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return {}
    best = {}
    for (j, a, b, cc, used), (sc, nid) in states.items():
        if used in best and best[used][0] >= sc:
            continue
        path, node = [], nid
        while node > 0:
            parent, val = back[node]
            if val is not None:
                path.append(val)
            node = parent
        best[used] = (sc / max(1, len(C)), path[::-1])
    return best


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
        best = beam_by_splices(C, K)
        print("\ntier %s: %d printed runes, %d splice counts survived" % (tier, len(C), len(best)))
        rows = []
        for used in sorted(best):
            sc, plain = best[used]
            h = hits(plain, slots)
            whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
            rows.append({"splices": used, "runes": len(plain), "blocks": len(h), "score": sc,
                         "whole": whole == meta["plaintext_sha256"]})
            print("   splices %2d: %4d runes, score %6.3f, blocks %2d" % (used, len(plain), sc, len(h)), flush=True)
        out["tier%s" % tier] = {"printed": len(C), "rows": rows}
    json.dump(out, open(os.path.join(HERE, "lane_716_splice_count.json"), "w"), indent=1)
    print("\nwrote lane_716_splice_count.json")


if __name__ == "__main__":
    main()
