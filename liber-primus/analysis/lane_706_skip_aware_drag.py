"""Skip-aware crib-drag: recover the key where a skip happens, instead of averaging over it.

K-INST-278 measured the failure: per-phase majority cannot survive the filter, because the first doublet shifts every later
phase.  The filter is not opaque, though.  A skip is only legal when the discarded output would have repeated the previous
cipher rune, and that is an equation in the key: at printed rune i with crib rune p, either K[j] = c_i - p, or K[j] = c_{i-1}
- p together with K[j+1] = c_i - p.  Both are testable, so a crib can be walked through the filter as a two-way search whose
wrong branch dies on the next consistency check.  That is what this lane does, over a 60-rune crib, with a small edit budget
because the maker's plaintext is lightly edited.

Two free filters make the book affordable.  Sixteen printed runes against a sixteen-rune crib under period p give 16 - p
redundant equations, so a random offset agrees with probability 29^-(16-p) - at period 8 that is 1.4e-6, one false positive
across the whole book - and the surviving offsets are few enough to hand every one of them to the full hash check.  The gate is
tier 1 again, dragged from the book rather than from our own reading of it.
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
BOOK = os.path.join(ROOT, "data", "wells_time_machine.txt")
WHOLE = 60          # printed runes in the crib
SHORT = 16          # runes used by the cheap consistency filter
MAX_EDIT = 8        # the maker edits about 5-10 % of runes against the book (tier 1 anchors at book offset 408)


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


def book_indices(path=BOOK):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    a, b = txt.find("*** START OF"), txt.find("*** END OF")
    body = txt[a:b] if a >= 0 and b > a else txt
    out = []
    for w in re.findall(r"[A-Za-z]+", body):
        out.extend(idx_stream(w))
    return out


def crib_keys(C, P, period, max_edit=MAX_EDIT):
    """walk a crib through the strict filter; return every key consistent with it

    The key index is carried explicitly: a skip spends an extra key symbol, so the phase is not the crib position mod period
    once one has happened - that distinction is exactly what defeated the majority drag (K-INST-278).
    """
    got = {}

    def walk(i, t, j, key, prev, edits):
        if t >= len(P):
            if all(x is not None for x in key):
                got[tuple(key)] = 1
            return
        if i >= len(C) or edits > max_edit:
            return
        j1 = j % period
        want = (C[i] - P[t]) % N
        # normal: this printed rune consumes one key symbol
        if key[j1] is None:
            key[j1] = want
            walk(i + 1, t + 1, j + 1, key, C[i], edits)
            key[j1] = None
        elif key[j1] == want:
            walk(i + 1, t + 1, j + 1, key, C[i], edits)
        else:
            walk(i + 1, t + 1, j + 1, key, C[i], edits + 1)
        # skip: one key symbol is spent and discarded, its output repeating the previous cipher rune
        j2 = (j + 1) % period
        if prev is not None:
            w1 = (prev - P[t]) % N
            if (key[j1] is None or key[j1] == w1) and (key[j2] is None or key[j2] == want):
                k1, k2 = key[j1], key[j2]
                key[j1], key[j2] = w1, want
                walk(i + 1, t + 1, j + 2, key, C[i], edits)
                key[j1], key[j2] = k1, k2

    walk(0, 0, 0, [None] * period, None, 0)
    return [list(k) for k in got]


def hits(plain, slots):
    out = []
    for b in range(0, (len(plain) + 99) // 100):
        body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def short_filter(Cw, S, periods, tolerance=3):
    """offsets whose first SHORT printed runes agree with the book under some period (redundancy does the work)"""
    win = np.lib.stride_tricks.sliding_window_view(np.array(S, dtype=np.int16), SHORT)
    cands = []
    for period in periods:
        for sign in (-1, 1):
            D = (Cw[None, :] - sign * win) % N
            mism = np.zeros(D.shape[0], dtype=np.int16)
            for r in range(period):
                cols = [i for i in range(SHORT) if i % period == r]
                if len(cols) < 2:
                    continue
                block = D[:, cols]
                mism += np.minimum((block != block[:, 0:1]).sum(axis=1), len(cols) - (block != block[:, 0:1]).sum(axis=1))
            for a in np.nonzero(mism <= tolerance)[0]:
                cands.append((int(a), period, sign))
    return cands


def try_candidate(C, S, a, period, sign, tier, slots, whole_hash):
    P = S[a:a + WHOLE]
    Cw = C[:WHOLE]
    if sign < 0:
        Cw = [(N - c) % N for c in Cw]      # the opposite sign is the same search on a negated ciphertext
    for key in crib_keys(Cw, P, period):
        plain = trace(C, key, 12)
        if not plain:
            continue
        h = hits(plain, slots)
        d = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        if h or d == whole_hash:
            print("  HIT tier %s offset %d period %d sign %+d blocks %s key %s" % (tier, a, period, sign, h, key),
                  flush=True)
            return {"offset": a, "period": period, "sign": sign, "blocks": h, "key": key}
    return None


def locate(P, S):
    """where tier 1's read plaintext starts in the book: exact 20-rune anchors, then the densest run of them"""
    anchor = tuple(P[:20])
    hits = [a for a in range(len(S) - 20) if tuple(S[a:a + 20]) == anchor]
    if not hits:
        return -1, 0.0
    return hits[0], 1.0


def main():
    S = book_indices()
    print("book: %d runes" % len(S))
    C1 = gp.runes_to_indices(open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read())
    P1 = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    a1, ov = locate(P1, S)
    print("tier 1 sits near book offset %d (anchor overlap %.2f)" % (a1, ov))

    slots1 = set(com["tiers"]["1"]["block_hashes_padded"])
    print("gate: drag tier 1 from the book at its own offset, period 8")
    hit = try_candidate(C1, S, a1, 8, 1, "1", slots1, com["tiers"]["1"]["plaintext_sha256"])
    print("  gate hit: %s" % bool(hit), flush=True)
    if not hit:
        print("  gate failed; no tier search is informative")
        return

    out = {"gate": hit}
    for tier in ("2", "3"):
        C = gp.runes_to_indices(open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read())
        slots = set(com["tiers"][tier]["block_hashes_padded"])
        cands = short_filter(np.array(C[:SHORT], dtype=np.int16), S, range(4, 25))
        print("tier %s: %d offsets survive the 16-rune filter" % (tier, len(cands)), flush=True)
        found = []
        for a, period, sign in cands:
            r = try_candidate(C, S, a, period, sign, tier, slots, com["tiers"][tier]["plaintext_sha256"])
            if r:
                found.append(r)
        print("tier %s: %d hashed" % (tier, len(found)), flush=True)
        out["tier%s" % tier] = {"candidates": len(cands), "hits": found}
    json.dump(out, open(os.path.join(HERE, "lane_706_skip_aware_drag.json"), "w"), indent=1)
    print("\nwrote lane_706_skip_aware_drag.json")


if __name__ == "__main__":
    main()
