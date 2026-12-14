"""The model the maker's prose deserves: book-trained quadgrams, and a hard cap on splices.

K-INST-286 named the blocker in one sentence - the decoder ranks Wells' prose with quadgrams counted in the KJV, and spends 25
splices where the truth has 8. Both halves are fixable and neither is speculative. The book the maker drew on is staged
(131 669 runes of The Time Machine), so a quadgram table can be counted in the same register as the plaintext instead of in
seventeenth-century English; and the splice count is a parameter the search can be made to respect instead of a price it can
trade away, by carrying the number of splices used in the state and refusing moves that exceed the cap.

The caveat is stated where it belongs: the table is counted in the same book tier 1 was taken from, which flatters tier 1 and
does not flatter tiers 2 and 3. If the gate opens, the honest next question is whether a table built from *other* public-domain
prose still opens it.
"""
import hashlib
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_713_keyword_gate import keyword_cycle  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
BOOK = os.path.join(ROOT, "data", "wells_time_machine.txt")
_TAB = None


def book_logt():
    """mean-centred quadgram log probabilities counted in the book's rune stream"""
    global _TAB
    if _TAB is not None:
        return _TAB
    txt = open(BOOK, encoding="utf-8", errors="ignore").read()
    a, b = txt.find("*** START OF"), txt.find("*** END OF")
    body = txt[a:b] if a >= 0 and b > a else txt
    up = body.upper()
    runes, i = [], 0
    while i < len(up):
        for t, v in gp._TRANS_SORTED:
            if up.startswith(t, i):
                runes.append(v)
                i += len(t)
                break
        else:
            i += 1
    s = np.array(runes, dtype=np.int64)
    tab = np.ones(N ** 4, dtype=np.float64)                      # add-one smoothing: a rune sequence of 131 669 has 29^4 cells
    idx = s[:-3] * N ** 3 + s[1:-2] * N ** 2 + s[2:-1] * N + s[3:]
    np.add.at(tab, idx, 1.0)
    logt = np.log(tab / tab.sum())
    _TAB = logt - logt.mean()
    print("book quadgram table: %d runes, mean-centred" % len(s))
    return _TAB


def beam(C, K, cap, width=800, splice_cost=-5.6, allow_splice=True):
    """states carry (key index, last three plaintext runes, splices used); moves above the cap are refused"""
    logt = book_logt()
    p = len(K)
    states = {(0, 3, 3, 3, 0): (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, a, b, cc, used), (sc, nid) in states.items():
            base = a * N ** 3 + b * N ** 2 + cc * N
            opts = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if allow_splice and c == 0 and used < cap:
                opts.append((-1, j, used + 1))
            for x, j2, u2 in opts:
                if x == -1:
                    s2, st, val = sc + splice_cost, (j2, a, b, cc, u2), None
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
            return None, -1e18, 0
    best = max(states.items(), key=lambda kv: kv[1][0])
    out, nid = [], best[1][1]
    while nid > 0:
        parent, val = back[nid]
        if val is not None:
            out.append(val)
        nid = parent
    return out[::-1], best[1][0] / max(1, len(C)), best[0][4]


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
        print("\ntier %s (%d printed runes), keyword MARIGOLD" % (tier, len(C)))
        best = None
        for cap in (8, 10, 12, 16):
            plain, sc, used = beam(C, K, cap)
            if plain is None:
                print("   cap %2d: beam died" % cap)
                continue
            h = hits(plain, slots)
            whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
            print("   cap %2d: %d runes, %d splices used, blocks %2d, whole %s | %s"
                  % (cap, len(plain), used, len(h), whole == meta["plaintext_sha256"],
                     gp.indices_to_translit(plain[:48])), flush=True)
            if best is None or len(h) > len(best[3]):
                best = (cap, plain, sc, h, used)
        if best:
            out["tier%s" % tier] = {"cap": best[0], "runes": len(best[1]), "splices": best[4],
                                    "blocks": best[3], "score": best[2]}
    json.dump(out, open(os.path.join(HERE, "lane_715_book_model.json"), "w"), indent=1)
    print("\nwrote lane_715_book_model.json")


if __name__ == "__main__":
    main()
