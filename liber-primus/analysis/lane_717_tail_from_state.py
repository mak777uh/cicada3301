"""Solve the tail from a verified state: the prefix is proved, so only the remainder needs searching.

At 7 splices the decoder matches 13 of 19 blocks, so the first 1 300 plaintext runes are certainly right - a hashed block cannot
be right by accident. At the true 8 splices the same beam matches only 2, which says the ranking, not the model, picks a bad path
somewhere in the last six hundred runes. That is exactly the shape of the tier-1 tail problem that was solved before: once a
prefix is verified, the state after it is known (key index and the last three runes), the remaining splice budget is known, and
the rest is a short search from a fixed start instead of a global one.

So: decode with the book-trained model, keep the longest hash-verified prefix, read the state off it, and beam the remainder with
the splice budget the truth requires. If the tier hashes, the construction is reproduced from the eight-letter word alone.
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


def block_hash(blk):
    return hashlib.sha256("".join("%02d" % int(x) for x in blk).encode()).hexdigest()


def beam(C, K, cap, width=900, init=None):
    """best path with the splice budget capped, optionally starting from a known state"""
    logt = book_logt()
    p = len(K)
    if init is None:
        states = {(0, 3, 3, 3, 0): (0.0, -1)}
    else:
        states = {init: (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, a, b, cc, used), (sc, nid) in states.items():
            base = a * N ** 3 + b * N ** 2 + cc * N
            opts = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < cap:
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
            return None, -1e18, None
    best_state = max(states.items(), key=lambda kv: kv[1][0])
    path, nid = [], best_state[1][1]
    while nid > 0:
        parent, val = back[nid]
        if val is not None:
            path.append(val)
        nid = parent
    return path[::-1], best_state[1][0] / max(1, len(C)), best_state[0]


def main():
    K = keyword_cycle("MARIGOLD")
    meta = com["tiers"]["1"]
    C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    slots = set(meta["block_hashes_padded"])

    plain, score, state = beam(C, K, 12)
    print("global beam: %d runes, splices %d, score %.3f" % (len(plain), state[4], score))

    # longest verified prefix, counted in whole blocks
    length = 0
    for b in range(len(plain) // 100):
        if block_hash(plain[100 * b:100 * b + 100]) in slots:
            length = 100 * (b + 1)
        else:
            break
    print("verified prefix: %d runes (%d blocks)" % (length, length // 100))
    if length == 0:
        print("no verified prefix: nothing to anchor on")
        return

    # the state after the prefix: re-run on the verified prefix alone and take its final state
    plain_pre, _, st_pre = beam(C, K, 12, width=900)
    # find how many printed runes the prefix consumed, by replaying the plaintext/ciphertext alignment
    j, t, used, prev3 = 0, 0, 0, [3, 3, 3]
    i = 0
    while t < length and i < len(C):
        c = C[i]
        x1 = (c - K[j]) % N
        x2 = (c - K[(j + 1) % len(K)]) % N
        if x1 == plain_pre[t]:
            j = (j + 1) % len(K)
        elif x2 == plain_pre[t]:
            j = (j + 2) % len(K)
        elif c == 0:
            used += 1
            i += 1
            continue
        else:
            print("replay diverged at printed %d / plaintext %d" % (i, t))
            break
        prev3 = (prev3 + [plain_pre[t]])[-3:]
        t += 1
        i += 1
    print("replay: %d plaintext runes, %d printed runes, key index %d, splices so far %d" % (t, i, j, used))

    budget = 8 - used
    print("remaining splice budget: %d" % budget)
    tail, tscore, tstate = beam(C[i:], K, budget, init=(j, prev3[0], prev3[1], prev3[2], 0))
    if tail is None:
        print("tail beam died")
        return
    full = plain_pre[:t] + tail
    h = [b for b in range(0, (len(full) + 99) // 100) if block_hash(full[100 * b:100 * b + 100]) in slots]
    whole = hashlib.sha256("".join("%02d" % int(x) for x in full).encode()).hexdigest()
    print("assembled: %d runes (%d tail), splices %d, blocks %d of %d, whole-text match %s"
          % (len(full), len(tail), tstate[4] + used, len(h), (len(full) + 99) // 100,
             whole == meta["plaintext_sha256"]))
    print("  head: %s" % gp.indices_to_translit(full[:70]))
    json.dump({"verified_prefix": length, "assembled": len(full), "splices": tstate[4] + used,
               "blocks": h, "whole": whole == meta["plaintext_sha256"]},
              open(os.path.join(HERE, "lane_717_tail_from_state.json"), "w"), indent=1)
    print("\nwrote lane_717_tail_from_state.json")


if __name__ == "__main__":
    main()
