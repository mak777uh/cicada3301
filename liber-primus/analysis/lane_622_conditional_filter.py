"""The filter as their campaign describes it: skip the key *because* the output would repeat.

lane_503's decoder offers a two-step key advance as a free probabilistic option - the model can skip wherever it likes, and
the quadrugram model decides.  But the LP2 filter is conditional by definition: the key advances *because* the candidate
output would have equalled the previous output.  That difference is not cosmetic.  A free double step can be played as a
wildcard to rescue any rune, while a conditioned one is only legal where the arithmetic says a repeat was imminent.

So this lane rebuilds the decoder with the condition inside the DP:

    single step  - allowed everywhere, cost log(1 - p_f - p_skip)
    F step       - only on a printed F rune, cost log(p_f)
    skip step    - two key symbols, legal only where (ct - key[phase+1]) equals the previous emitted rune, cost log(p_skip)
    strict mode  - where the condition holds, the skip is forced and the single step is forbidden

Swept over the suppression probability and the interrupter rate, hashed the checker's way at every setting.  If the exact
filter is in this family, one setting produces the plaintext and the hash says which.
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
import pscreen  # noqa: E402
from lp import score as _score  # noqa: E402

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
QLOG = pscreen.mixture()
Q = _score.default()
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
KEY = np.asarray([20, 23, 19, 24, 4, 10, 6, 3], dtype=np.int64)


def decode_cond(ct, key, qlog, p_f=0.036, p_skip=0.83, strict=False):
    ct = np.asarray(ct, dtype=np.int64)
    key = np.asarray(key, dtype=np.int64)
    n, Lk = len(ct), len(key)
    P = (ct[:, None] - key[None, :]) % N
    grid = np.arange(Lk)
    S = np.full((Lk, Lk, Lk), -np.inf)
    for a in grid:
        for b in grid:
            for c in grid:
                if (b - a) % Lk <= 2 and (c - b) % Lk <= 2:
                    S[a, b, c] = 0.0
    log_single = np.log(max(1e-9, 1.0 - p_f - p_skip))
    log_skip = np.log(max(1e-9, p_skip))
    log_f = np.log(max(1e-9, p_f))
    args = [None] * n
    for j in range(3, n):
        A_, B_, C_ = P[j - 3], P[j - 2], P[j - 1]
        cur = P[j]
        # the filter's condition, per phase c: would the *next* key symbol have reproduced the previous output?
        prev_out = C_                                        # value emitted at j-1 for phase c
        nxt = cur[(grid + 1) % Lk]                           # what phase c+1 would emit at j
        forced = nxt == prev_out                             # shape (Lk,)
        newS = np.full((Lk, Lk, Lk), -np.inf)
        arg_s = {}

        def place(s, runes, lp, allow_c):
            D_ = runes[(grid + s) % Lk] if s else runes
            idx = (A_[:, None, None] * N ** 3 + B_[None, :, None] * N ** 2
                   + C_[None, None, :] * N + D_[None, None, :])
            tot = S + qlog[idx] + lp
            if allow_c is not None:
                tot = np.where(allow_c[None, None, :], tot, -np.inf)
            arg_s[s] = np.argmax(tot, axis=0)
            newS[grid[:, None], grid[None, :], ((grid + s) % Lk)[None, :]] = np.max(tot, axis=0)

        if strict:
            place(1, cur, log_single, ~forced)               # a single step is illegal where the filter fires
            place(2, cur, log_skip, forced)                  # and the skip is mandatory there
        else:
            place(1, cur, log_single, None)
            place(2, cur, log_skip, forced)                  # still conditional: only where a repeat was imminent
        if ct[j] == F:
            place(0, np.zeros(Lk, dtype=np.int64), log_f, None)
        S = newS
        args[j] = arg_s
    flat = int(np.argmax(S))
    a, b, c = np.unravel_index(flat, (Lk, Lk, Lk))
    phi = [0] * n
    kind = [None] * n
    phi[n - 1], phi[n - 2], phi[n - 3] = int(c), int(b), int(a)
    for j in range(n - 1, 2, -1):
        b_, c_, d_ = phi[j - 2], phi[j - 1], phi[j]
        for s, arg in args[j].items():
            if (c_ + s) % Lk != d_:
                continue
            kind[j] = {0: "F", 1: "turn", 2: "double"}[s]
            phi[j - 3] = int(arg[b_, c_])
            break
    phi = np.asarray(phi, dtype=np.int64)
    plain = (ct - key[phi]) % N
    return plain, phi, kind


def hash_check(plain, kind, label):
    body = np.asarray([int(v) for v, k in zip(plain, kind) if k != "F"], dtype=np.int64)
    withf = np.asarray([F if k == "F" else int(v) for v, k in zip(plain, kind)], dtype=np.int64)
    out = {}
    for name, seq in (("noF", body), ("withF", withf)):
        s = "".join("%02d" % int(v) for v in seq)
        slots = set(com["1"]["block_hashes_padded"])
        hits = [b // 100 for b in range(0, len(seq) - 99, 100)
                if hashlib.sha256("".join("%02d" % int(v) for v in seq[b:b + 100]).encode()).hexdigest() in slots]
        whole = hashlib.sha256(s.encode()).hexdigest() == com["1"]["plaintext_sha256"]
        out[name] = dict(whole=bool(whole), blocks=hits)
        if whole or hits:
            print("  *** %s %s: whole %s blocks %s" % (label, name, whole, hits[:3]))
    return out


rows = []
for p_skip in (0.5, 0.66, 0.83, 0.95):
    for p_f in (0.036, 0.05):
        for strict in (False, True):
            plain, phi, kind = decode_cond(core, KEY, QLOG, p_f=p_f, p_skip=p_skip, strict=strict)
            text = "".join(gp.IDX_TO_TRANS[int(v)] for v, k in zip(plain, kind) if k != "F")
            score = Q.score_norm(text)
            h = hash_check(plain, kind, "p_skip=%.2f p_f=%.3f strict=%s" % (p_skip, p_f, strict))
            doubles = sum(1 for k in kind if k == "double")
            rows.append(dict(p_skip=p_skip, p_f=p_f, strict=strict, score=float(score), doubles=int(doubles),
                             hashes=h))
            print("p_skip %.2f p_f %.3f strict %-5s skips %3d  score_norm %.3f"
                  % (p_skip, p_f, strict, doubles, score))

rows.sort(key=lambda r: -r["score"])
print("\nbest settings by quadgram:")
for r in rows[:5]:
    print("  p_skip %.2f p_f %.3f strict %-5s skips %3d  %.3f" % (r["p_skip"], r["p_f"], r["strict"], r["doubles"],
                                                                 r["score"]))
json.dump(rows, open(os.path.join(HERE, "lane_622_conditional_filter.json"), "w"), indent=1)
print("wrote lane_622_conditional_filter.json")
