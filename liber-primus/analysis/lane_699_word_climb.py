"""Climb the key with wordhood and quadgrams together, on a filter-aware decode.

EXp-612 established that a quadgram climb finds a period-8 key on a plant and misses tier 2 by two to three nats; K-INST-275
established that quadgrams alone cannot police a decoder with free phase choices.  Wordhood supplies what quadgrams cannot: a
decode that breaks words is rejected wholesale.  The plant separates the two scores cleanly - real English scores -3.34 per
rune under the word model against -8.4 for noise, a wider margin than the quadgram gap - so the climb here scores each
candidate key by the strict-filter beam's best trajectory under both models and adds them.  Same gate as before: the plant
must come out right, or the tier readings mean nothing.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_693_tier2_keyskip import trace  # noqa: E402
from lane_698_wordscore import word_score  # noqa: E402
import qscreen  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
tab = np.exp(qscreen.quad_table())
tab /= tab.sum()
logt = np.log(tab + 1e-12)


def quad(seq):
    a = np.asarray(seq, dtype=np.int64)
    if a.size < 4:
        return -1e9
    idx = a[:-3] * N ** 3 + a[1:-2] * N ** 2 + a[2:-1] * N + a[3:]
    return float(logt[idx].mean())


def score(C, K, lam=1.0):
    """combined score of the best trajectory under both models, plus the trajectory itself"""
    pl = trace(C, K)
    if not pl:
        return -1e18, None
    q, w = quad(pl), word_score(pl)
    return q + lam * w, pl


def climb(C, period, restarts=2, passes=2, seed=5, lam=1.0):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(restarts):
        K = [int(x) for x in rng.integers(0, N, size=period)]
        sc, _ = score(C, K, lam)
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(N):
                    if v == keep:
                        continue
                    K[j] = v
                    s2, _ = score(C, K, lam)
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


def read(name):
    return gp.runes_to_indices(open(os.path.join(C20, name), encoding="utf-8").read())


def strict_enc(P, K):
    out, j, cp = [], 0, None
    p = len(K)
    for x in P:
        while (x + K[j % p]) % N == cp:
            j += 1
        cp = (x + K[j % p]) % N
        out.append(cp)
        j += 1
    return out


def main():
    P = read("tier1_read_full.txt")
    rng = np.random.default_rng(11)
    print("plant gate, period 8:")
    K = [int(x) for x in rng.integers(0, N, size=8)]
    Cp = strict_enc(P, K)
    sc_true, pl_true = score(Cp, K)
    print("  true key: combined %.4f (quad %.4f, word %.4f)" % (sc_true, quad(pl_true), word_score(pl_true)))
    sc, Kf = climb(Cp, 8)
    _, plf = score(Cp, Kf)
    agree = sum(1 for a, b in zip(plf, P) if a == b) / max(1, len(plf))
    print("  climb: %.4f, agreement %.3f" % (sc, agree), flush=True)

    out = {"plant": {"true": sc_true, "climb": sc, "agreement": agree}}
    for tier in ("2", "3"):
        C = read("tier%s.txt" % tier)
        slots = set(com["tiers"][tier]["block_hashes_padded"])
        print("tier %s (%d runes), ciphertext word score %.4f" % (tier, len(C), word_score(list(C))), flush=True)
        for period in (8, 12):
            sc, Kf = climb(C, period)
            s, pl = score(C, Kf)
            h = []
            for b in range(0, (len(pl) + 99) // 100):
                body = "".join("%02d" % int(x) for x in pl[100 * b:100 * b + 100])
                if __import__("hashlib").sha256(body.encode()).hexdigest() in slots:
                    h.append(b)
            print("  period %d: combined %.4f (quad %.4f, word %.4f) hits %s"
                  % (period, sc, quad(pl), word_score(pl), h), flush=True)
            out["tier%s_p%d" % (tier, period)] = {"combined": sc, "quad": quad(pl), "word": word_score(pl),
                                                  "hits": h, "key": Kf}
    json.dump(out, open(os.path.join(HERE, "lane_699_word_climb.json"), "w"), indent=1)
    print("\nwrote lane_699_word_climb.json")


if __name__ == "__main__":
    main()
