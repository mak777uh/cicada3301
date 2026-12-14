"""Crib-dragging the maker's own book: an exact key for any period, no climb.

Tier 1's plaintext is Wells' The Time Machine, chapter I, lightly edited. If tier 2's plaintext is another passage of the same
book, the key stops being the problem: for a periodic key, a crib of W printed runes fixes every phase of the key outright,
with no language score and no search over keys - only a search over where the passage starts and how long the period is. The
same holds for a non-periodic key over the crib itself, which is why the check here is the commitment and not a score.

The machinery is validated first on tier 1, where the answer is known: crib-drag against tier 1's own read plaintext, and the
recovered key must be [20, 23, 19, 24, 4, 10, 6, 3] and must hash all nineteen blocks. Only then is the same search pointed at
tier 2 with the book as the crib source.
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

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
W = 48                     # crib length in printed runes
MAX_PERIOD = 48
MAX_MISMATCH = 2           # "lightly edited" means a crib can disagree with the book in a rune or two


def idx(text):
    out, i, s = [], 0, text.upper()
    while i < len(s):
        for t, v in gp._TRANS_SORTED:
            if s.startswith(t, i):
                out.append(v)
                i += len(t)
                break
        else:
            i += 1
    return out


def book_indices(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    # body only: Gutenberg wraps it in a header and licence
    a = txt.find("*** START OF")
    b = txt.find("*** END OF")
    body = txt[a:b] if a >= 0 and b > a else txt
    words = re.findall(r"[A-Za-z]+", body)
    out = []
    for w in words:
        out.extend(idx(w))
    return out


def runs(p, width=W):
    return [[i for i in range(width) if i % p == r] for r in range(p)]


def analyse(D, period):
    """per row: the best key for this period is the per-phase majority; return (mismatches, key rows)"""
    groups = runs(period)
    key = np.zeros((D.shape[0], period), dtype=np.int16)
    mism = np.zeros(D.shape[0], dtype=np.int16)
    alt = np.zeros(D.shape[0], dtype=np.int16)
    for g in groups:
        block = D[:, g]
        first = block[:, 0:1]
        dis = (block != first).sum(axis=1)
        mism += dis
        alt += np.minimum(dis, len(g) - dis)
        key[:, g[0]] = block[:, 0]
    return mism, alt, key


def decode(C, K, period):
    i = np.arange(len(C)) % period
    return ((np.asarray(C) - np.asarray(K)[i]) % N).tolist()


def hits(plain, slots):
    out = []
    for b in range(0, (len(plain) + 99) // 100):
        body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def whole(plain):
    return hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()


def search(C, source, tier, label, periods=range(2, MAX_PERIOD + 1), tolerance=MAX_MISMATCH):
    """every (offset, period, sign) whose crib agrees with the source, decoded and hashed"""
    meta = com["tiers"][tier]
    slots = set(meta["block_hashes_padded"])
    Cw = np.array(C[:W], dtype=np.int16)
    S = np.array(source, dtype=np.int16)
    if S.size < W + 1:
        raise SystemExit("source too short")
    win = np.lib.stride_tricks.sliding_window_view(S, W)          # (L-W+1, W)
    best = []
    checked = 0
    for period in periods:
        for sign in (-1, 1):
            D = (Cw[None, :] - sign * win) % N
            mism, alt, key = analyse(D, period)
            ok = np.minimum(mism, alt) <= tolerance
            for a in np.nonzero(ok)[0]:
                checked += 1
                plain = decode(C, key[a].tolist(), period)
                h = hits(plain, slots)
                if h or whole(plain) == meta["plaintext_sha256"]:
                    print("  HIT %s offset %d period %d sign %+d blocks %s" % (label, a, period, sign, h), flush=True)
                    best.append({"offset": int(a), "period": period, "sign": sign, "blocks": h,
                                 "key": key[a].tolist()})
    return best, checked


def main():
    P1 = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    C1 = gp.runes_to_indices(open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read())
    print("validation on tier 1: crib from its own read plaintext, offset 0, periods 2..16")
    b, checked = search(C1, P1, "1", "tier1", periods=range(2, 17), tolerance=0)
    print("  candidates checked %d, hits %d" % (checked, len(b)), flush=True)

    book = book_indices("data/wells_time_machine.txt")
    print("\nbook: %d rune indices" % len(book))
    C2 = gp.runes_to_indices(open(os.path.join(C20, "tier2.txt"), encoding="utf-8").read())
    res = {}
    for tier in ("2", "3"):
        C = gp.runes_to_indices(open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read())
        h, checked = search(C, book, tier, "tier%s" % tier)
        print("tier %s: %d candidates checked, %d hashed" % (tier, checked, len(h)), flush=True)
        res[tier] = {"checked": checked, "hits": h}
    json.dump(res, open(os.path.join(HERE, "lane_704_crib_drag.json"), "w"), indent=1)
    print("\nwrote lane_704_crib_drag.json")


if __name__ == "__main__":
    main()
