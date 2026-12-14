"""Crib-drag that survives the filter: majority key from the crib, phase path from the beam.

The naive drag assumes printed position i uses key symbol i mod p, and tier 1 refutes it in its first three runes: a skip at
printed 2 shifts every later phase, so per-residue constancy fails and the drag finds nothing even against the plaintext it
knows.  The fix keeps the economy of the idea.  The crib still proposes a key - the majority value at each phase, since skips
are rare and most positions align - and the strict-filter beam then recovers the phase path the skips destroyed.  Because a
wrong offset scatters residues almost uniformly over the 29 symbols (a mismatch rate near 96 %), a threshold on residue
margin keeps the number of candidates small enough to hash every one of them.

Gate: the same search on tier 1, crib from its own read plaintext, must find the key and hash all nineteen blocks.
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
from lane_693_tier2_keyskip import trace  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
W = 60                 # crib length in printed runes
MAX_PERIOD = 40
MARGIN = 10            # mismatches tolerated inside a 60-rune crib (skips, and the maker's light edits)


def idx_stream(text):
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
    a, b = txt.find("*** START OF"), txt.find("*** END OF")
    body = txt[a:b] if a >= 0 and b > a else txt
    out = []
    for w in re.findall(r"[A-Za-z]+", body):
        out.extend(idx_stream(w))
    return out


def groups_of(p):
    return [[i for i in range(W) if i % p == r] for r in range(p)]


def score_rows(D, groups):
    """(mismatches, key row) per offset: majority per phase, first value as the reference"""
    key = np.zeros((D.shape[0], len(groups)), dtype=np.int16)
    mism = np.zeros(D.shape[0], dtype=np.int16)
    for g in groups:
        block = D[:, g]
        first = block[:, 0:1]
        dis = (block != first).sum(axis=1)
        mism += np.minimum(dis, len(g) - dis)
        key[:, g[0]] = block[:, 0]
    return mism, key


def decode_plain(C, K):
    i = np.arange(len(C)) % len(K)
    return ((np.asarray(C) - np.asarray(K)[i]) % N).tolist()


def hits(plain, slots):
    out = []
    for b in range(0, (len(plain) + 99) // 100):
        body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def search(C, source, tier, label, periods, margin=MARGIN, beam_width=12, use_beam=True):
    meta = com["tiers"][tier]
    slots = set(meta["block_hashes_padded"])
    Cw = np.array(C[:W], dtype=np.int16)
    S = np.array(source, dtype=np.int16)
    win = np.lib.stride_tricks.sliding_window_view(S, W)
    found, checked = [], 0
    for period in periods:
        groups = groups_of(period)
        for sign in (-1, 1):
            D = (Cw[None, :] - sign * win) % N
            mism, key = score_rows(D, groups)
            for a in np.nonzero(mism <= margin)[0]:
                checked += 1
                K = [int(x) for x in key[a]]
                plain = trace(C, K, beam_width) if use_beam else decode_plain(C, K)
                if not plain:
                    continue
                h = hits(plain, slots)
                if h:
                    print("  HIT %s offset %d period %d sign %+d blocks %s key %s" % (label, a, period, sign, h, K),
                          flush=True)
                    found.append({"offset": int(a), "period": period, "sign": sign, "blocks": h, "key": K})
    return found, checked


def main():
    C1 = gp.runes_to_indices(open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read())
    P1 = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    print("gate: tier 1, crib from its own read plaintext, periods 4..12, margin %d" % MARGIN)
    f, c = search(C1, P1, "1", "tier1", periods=range(4, 13))
    print("  candidates %d, hits %d" % (c, len(f)), flush=True)
    if not f:
        print("  gate failed: the drag does not reproduce a known answer, so tier readings below would mean nothing")
        return

    book = book_indices("data/wells_time_machine.txt")
    print("\nbook: %d runes" % len(book))
    res = {"gate_tier1": f}
    for tier in ("2", "3"):
        C = gp.runes_to_indices(open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read())
        f2, c2 = search(C, book, tier, "tier%s" % tier, periods=range(4, MAX_PERIOD + 1))
        print("tier %s: %d candidates, %d hashed" % (tier, c2, len(f2)), flush=True)
        res["tier%s" % tier] = {"checked": c2, "hits": f2}
    json.dump(res, open(os.path.join(HERE, "lane_705_crib_filter.json"), "w"), indent=1)
    print("\nwrote lane_705_crib_filter.json")


if __name__ == "__main__":
    main()
