"""Deletion and silent variants: the phase drifts, and V-SILENT gets a constraint that no language model can fake.

Both hidden-symbol variants move the key on without printing anything, so the first thing their decoders need is drift: at
each printed rune the key index may have advanced by more than one since the previous printed rune.  In V-DELETE the extra
advances come from deleted runes and the committed plaintext is the survivors' runes, so a decode of the printed text is
exactly what a block hash checks.  In V-SILENT the extra advances come from silent cipher symbols, and there the arithmetic
is mod 36 while plaintext can only be 0..29 - so a correct key must never decode a printed rune to 30 or above, and a wrong
key does so about one time in six.  That count is a discriminator independent of English, which is worth more here than the
quadgrams.

Every period is calibrated against a plant built from tier 1's read plaintext, so each negative carries its own power.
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
PENALTY = -18.0          # per symbol decoded outside the plaintext alphabet (only reachable in V-SILENT)


def drift_beam(C, K, mod, space, width=8, maxdrift=2):
    """best score over trajectories; a hidden advance of 0..maxdrift key symbols may precede each printed rune"""
    p = len(K)
    states = {(0, 3, 3, 3): 0.0}
    for v in C:
        new = {}
        for (j, a, b, c), sc in states.items():
            for d in range(maxdrift + 1):
                x = (v - K[(j + d) % p]) % mod
                base = a * N ** 3 + b * N ** 2 + c * N
                if x < N:
                    s2 = sc + logt[base + x]
                    st = ((j + d + 1) % p, b, c, x)
                elif space and x == N:
                    s2 = sc                      # the word space: carries no quadgram information, breaks no state
                    st = ((j + d + 1) % p, a, b, c)
                else:
                    s2 = sc + PENALTY            # outside the plaintext alphabet: impossible under the right key
                    st = ((j + d + 1) % p, a, b, c)
                if st not in new or new[st] < s2:
                    new[st] = s2
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1])[:width])
        states = new
        if not states:
            return -1e18, 0
    return max(states.values()) / max(1, len(C)), 0


def trace(C, K, mod, space, width=8, maxdrift=2):
    p = len(K)
    nodes = [(0, 3, 3, 3, 0.0, -1, -1)]
    states = {(0, 3, 3, 3): (0.0, 0)}
    for v in C:
        new = {}
        for (j, a, b, c), (sc, nid) in states.items():
            for d in range(maxdrift + 1):
                x = (v - K[(j + d) % p]) % mod
                base = a * N ** 3 + b * N ** 2 + c * N
                if x < N:
                    s2, st, out = sc + logt[base + x], ((j + d + 1) % p, b, c, x), x
                elif space and x == N:
                    s2, st, out = sc, ((j + d + 1) % p, a, b, c), N
                else:
                    s2, st, out = sc + PENALTY, ((j + d + 1) % p, a, b, c), N
                if st not in new or new[st][0] < s2:
                    nodes.append((st[0], st[1], st[2], st[3], s2, nid, out))
                    new[st] = (s2, len(nodes) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
    best = max(states.values(), key=lambda t: t[0])
    out, nid = [], best[1]
    while nid > 0:
        out.append(nodes[nid][6])
        nid = nodes[nid][5]
    return out[::-1]


def hits(plain, slots):
    seq = [x for x in plain if x < N]                 # the commitment holds runes; V-SILENT drops its word spaces
    out = []
    for b in range(0, (len(seq) + 99) // 100):
        body = "".join("%02d" % int(x) for x in seq[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def climb(C, period, mod, space, restarts=2, passes=2, seed=5, width=8, maxdrift=2):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(restarts):
        K = [int(x) for x in rng.integers(0, mod, size=period)]
        sc = drift_beam(C, K, mod, space, width, maxdrift)[0]
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(mod):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = drift_beam(C, K, mod, space, width, maxdrift)[0]
                    if s2 > keep_sc:
                        keep_sc, keep_v = s2, v
                K[j] = keep_v
                if keep_v != keep:
                    improved, sc = True, keep_sc
            if not improved:
                break
        if best is None or sc > best[0]:
            best = (sc, K[:])
    return best


def rune_text(name):
    return gp.runes_to_indices(open(os.path.join(C20, name), encoding="utf-8").read())


def latin_words(name):
    return open(os.path.join(C20, name), encoding="utf-8").read().split()


def spaced_plaintext():
    """tier 1's read plaintext with its word spaces restored from the transliteration, as V-SILENT's plants need"""
    words = latin_words("tier1_read_full_latin.txt")
    out = []
    for w in words:
        out.extend(gp.keyword_to_indices(w))
        out.append(N)
    return out


def main():
    slots = {t: set(com["tiers"][t]["block_hashes_padded"]) for t in ("2", "3")}
    P = rune_text("tier1_read_full.txt")
    SP = spaced_plaintext()

    # plants: V-DELETE prints a subset of the strict stream, V-SILENT prints only the sub-29 symbols
    rng = np.random.default_rng(3)
    Kd = [int(x) for x in rng.integers(0, N, size=8)]
    from lane_694_calibrate import strict_enc
    A = strict_enc(P, Kd)
    keep = rng.random(len(A)) >= 0.187
    Cd = [c for c, k in zip(A, keep) if k]
    truth_d = [p for p, k in zip(P, keep) if k]
    print("V-DELETE plant: %d printed runes, committed plaintext %d runes" % (len(Cd), len(truth_d)))
    sc, Kf = climb(Cd, 8, N, False)
    pl = [x for x in trace(Cd, Kf, N, False) if x < N]
    agree = sum(1 for a, b in zip(pl, truth_d) if a == b) / max(1, min(len(pl), len(truth_d)))
    print("  climb %.4f, agreement %.3f  (power: the search either finds this or does not)" % (sc, agree), flush=True)

    Ks = [int(x) for x in rng.integers(0, M, size=8)]
    As = []
    j, cp = 0, None
    for p in SP:
        while (p + Ks[j % 8]) % M == cp:
            j += 1
        cp = (p + Ks[j % 8]) % M
        As.append(cp)
        j += 1
    Cs = [c for c in As if c < N]
    truth_s = [p for p, c in zip(SP, As) if c < N and p < N]
    print("V-SILENT plant: %d printed runes, committed plaintext %d runes" % (len(Cs), len(truth_s)))
    sc, Kf = climb(Cs, 8, M, True)
    pl = [x for x in trace(Cs, Kf, M, True) if x < N]
    agree = sum(1 for a, b in zip(pl, truth_s) if a == b) / max(1, min(len(pl), len(truth_s)))
    print("  climb %.4f, agreement %.3f" % (sc, agree), flush=True)

    out = {}
    for tier in ("2", "3"):
        C = rune_text("tier%s.txt" % tier)
        for name, mod, space in (("V-DELETE", N, False), ("V-SILENT", M, True)):
            for period in (8, 16):
                sc, Kf = climb(C, period, mod, space)
                plain = trace(C, Kf, mod, space)
                h = hits(plain, slots[tier])
                print("  tier %s %s period %d: %.4f  hits %s" % (tier, name, period, sc, h), flush=True)
                out["tier%s_%s_p%d" % (tier, name, period)] = {"score": sc, "key": Kf, "hits": h}
    json.dump(out, open(os.path.join(HERE, "lane_696_drift.json"), "w"), indent=1)
    print("\nwrote lane_696_drift.json")


if __name__ == "__main__":
    main()
