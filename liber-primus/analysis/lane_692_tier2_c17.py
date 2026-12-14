"""Tier 2 lives in C17's construction space; tier 3 does not. Try the space anyway, cheapest variant first.

Tier 1 is now read end to end, so the family is fixed for tier 2: the maker says tier 2 is "a member of C17's known
construction space".  What that space is spelled out in their own challenges/c11_alt_constructions.py, and it is small:
KEYSKIP (strict LP2 doublet filter: spend key symbols until the cipher symbol differs from the previous one), V-DELETE
(the same filter, then delete printed runes at 0.187, taking their plaintext and key symbol with them), V-SILENT
(arithmetic mod 36 over a 36-symbol alphabet, of which 29..35 are silent and never printed), V-TWOLAYER (a second
additive layer).  Each of those is a deterministic decode given the key, so the key is the only thing to search, and the
language score is the only guide: it proposes, the block hashes decide.

This lane runs the variant whose decode is branch-free and therefore cheap to search honestly - V-SILENT - and, because
it costs nothing extra, the same search on tier 3, which the maker says is not on any published list.  A negative here is
a measured statement about that space at periods 8..32, not about the tier.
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
M = 36
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
tab = np.exp(qscreen.quad_table())
tab /= tab.sum()
logt = np.log(tab + 1e-12)


def quad(seq):
    """mean quadgram log probability over the runes only, spaces and silent symbols dropped"""
    a = np.asarray([x for x in seq if x <= 28], dtype=np.int64)
    if a.size < 4:
        return -1e9
    idx = a[:-3] * N ** 3 + a[1:-2] * N ** 2 + a[2:-1] * N + a[3:]
    return float(logt[idx].mean())


def hits(plain, slots):
    """every way the commitment might serialise the plaintext: as decoded, and with spaces stripped"""
    out = []
    for name, seq in (("raw", plain), ("nospace", [x for x in plain if x != 29])):
        for b in range(0, (len(seq) + 99) // 100):
            blk = seq[100 * b:100 * b + 100]
            body = "".join("%02d" % int(x) for x in blk)
            if hashlib.sha256(body.encode()).hexdigest() in slots:
                out.append((name, b))
    return out


def cipher(tier):
    m = com["tiers"][tier]
    txt = open(os.path.join(C20, m["cipher_file"]), encoding="utf-8").read()
    return np.array(gp.runes_to_indices(txt), dtype=np.int64), m


def decode_silent(C, K):
    p = len(K)
    idx = np.arange(C.size) % p
    x = (C - np.asarray(K)[idx]) % M
    return x


def climb_silent(C, period, restarts=6, passes=3, seed=11):
    rng = np.random.default_rng(seed)
    best = None
    for r in range(restarts):
        K = rng.integers(0, M, size=period).astype(np.int64)
        sc = quad(decode_silent(C, K))
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(M):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = quad(decode_silent(C, K))
                    if s2 > keep_sc:
                        keep_sc, keep_v = s2, v
                K[j] = keep_v
                if keep_v != keep:
                    improved, sc = True, keep_sc
            if not improved:
                break
        if best is None or sc > best[0]:
            best = (sc, K.copy())
        print("    restart %d: %.4f" % (r, sc), flush=True)
    return best


def main(tiers, periods):
    out = {}
    for tier in tiers:
        C, meta = cipher(tier)
        slots = set(meta["block_hashes_padded"])
        print("\n=== tier %s: %d printed runes, commitment %s" % (tier, C.size, meta["plaintext_sha256"][:16]), flush=True)
        for period in periods:
            sc, K = climb_silent(C, period)
            plain = [int(x) for x in decode_silent(C, K)]
            h = hits(plain, slots)
            print("  V-SILENT period %d: best %.4f, hits %s" % (period, sc, h), flush=True)
            head = "".join(gp.IDX_TO_TRANS.get(int(x), " ") for x in plain[:120])
            print("    head: %s" % head, flush=True)
            out["tier%s_silent_p%d" % (tier, period)] = {"score": sc, "key": [int(x) for x in K], "hits": h, "head": head}
    json.dump(out, open(os.path.join(HERE, "lane_692_tier2_c17.json"), "w"), indent=1)
    print("\nwrote lane_692_tier2_c17.json")


if __name__ == "__main__":
    main(("2",), (8, 16, 32))
