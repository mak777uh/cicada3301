"""With the key in hand, does the repair stop a decoder? A DP that carries the fire state, measured on a plant.

The decoder lane has been ranked first for three cycles on one argument: the drift decoders recover 2 and 4 per cent of a plant, so a negative from
them is blind rather than empty. But there are two reasons a decoder can be blind, and they call for different work:

  * the key is unknown, and the search over key material is what costs - which is a compute question, already priced;
  * the *repair* is unknown, and every fire shifts the key by one, so a decoder that assumes one key advance per printed position reads
    garbage even with the right key.

Only the second one is a decoder problem, and it is measurable in isolation: give the decoder the key and hide only the fire pattern. This lane
does that on a plant, with a DP whose state is (previous printed symbol, key-index drift), scored by a trigram model built from the same English
corpus the plant is drawn from. Three readings, each against a baseline that isolates one variable:

  * key known, fires hidden          - the repair's own cost
  * key known, fires assumed zero    - the cost of ignoring the repair, which is what the existing decoders do
  * key unknown (search over period) - not attempted here; that is the priced item

    python3 analysis/lane_808_repair_decode.py
"""
import json
import os
import random

import numpy as np

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
SUPP = 0.807
PERIOD = 40
MAX_DRIFT = 3  # how far the key index may run ahead of the position because of fires, per position budget


def english_corpus(n):
    txt = open(KJV, encoding="utf-8", errors="ignore").read()
    return [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"][:n]


def trigram_model(text):
    """log P(b | a) over 26 letters with add-one smoothing, and a log P(first) from the unigram."""
    counts = np.ones((26, 26), dtype=np.float64)
    uni = np.ones(26, dtype=np.float64)
    for a, b in zip(text, text[1:]):
        counts[a, b] += 1
        uni[b] += 1
    logp = np.log(counts / counts.sum(axis=1, keepdims=True))
    logu = np.log(uni / uni.sum())
    return logp, logu


def encipher(plain, key, supp=SUPP, seed=5):
    rng = random.Random(seed)
    out, j, trace = [], 0, []
    for p in plain:
        c = (p + key[j % len(key)]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            j += 1
            tries += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        trace.append(j)
        j += 1
    return out, trace, j


def decode(ct, key, logp, logu, max_drift=None):
    """DP over positions with state (key drift, last emitted plaintext symbol).

    The previous *printed* symbol is always ct[i-1], so it does not belong in the state. A fire at position i means the encoder advanced the
    key once, which is only possible if the unadvanced print would have equalled ct[i-1] - that is the whole constraint, and it is why a
    decoder that assumes one advance per position reads garbage even with the right key.
    """
    L = len(key)
    max_drift = max_drift if max_drift is not None else len(ct)
    best = {(0, None): 0.0}
    back = []
    for i, c in enumerate(ct):
        cur, bk = {}, {}
        for (drift, last), score in best.items():
            for fire in (0, 1):
                d2 = drift + fire
                if d2 > max_drift:
                    continue
                j = i + d2
                p = (c - key[j % L]) % N
                if p >= 26:
                    continue
                if fire:
                    if i == 0:
                        continue
                    if (p + key[(j - 1) % L]) % N != ct[i - 1]:
                        continue
                add = logu[p] if last is None else logp[last, p]
                st = (d2, p)
                if st not in cur or score + add > cur[st]:
                    cur[st] = score + add
                    bk[st] = (drift, last, p)
        back.append(bk)
        best = cur
        if not best:
            return None, float("-inf")
    (drift, last), score = max(best.items(), key=lambda kv: kv[1])
    out = []
    st = (drift, last)
    for i in range(len(ct) - 1, -1, -1):
        drift_p, last_p, p = back[i][st]
        out.append(p)
        st = (drift_p, last_p)
    return list(reversed(out)), score


def decode_naive(ct, key, logp, logu):
    """The existing decoders' assumption: one key advance per printed position, no repair."""
    out, prev = [], None
    for i, c in enumerate(ct):
        p = (c - key[i % len(key)]) % N
        out.append(p if p < 26 else 0)
    return out


def accuracy(a, b):
    return sum(1 for x, y in zip(a, b) if x == y) / max(len(b), 1)


def main():
    text = english_corpus(6000)
    model_text = text[4000:]
    plain = text[:4000]
    krng = random.Random(2024)
    key = [krng.randrange(N) for _ in range(PERIOD)]
    ct, trace, end_j = encipher(plain, key)
    logp, logu = trigram_model(model_text)
    dec, score = decode(ct, key, logp, logu)
    naive = decode_naive(ct, key, logp, logu)
    fires = end_j - len(plain)
    out = {
        "plant": {"runes": len(plain), "period": PERIOD, "supp": SUPP, "fires": fires,
                  "doublets": sum(1 for a, b in zip(ct, ct[1:]) if a == b),
                  "doublet_rate": round(sum(1 for a, b in zip(ct, ct[1:]) if a == b) / (len(ct) - 1), 5)},
        "decode": {
            "repair_aware": {"accuracy": round(accuracy(dec, plain), 4) if dec else None,
                             "score": round(score, 1)},
            "ignoring_repair": {"accuracy": round(accuracy(naive, plain), 4)},
        },
        "verdict": {},
    }
    acc_r = out["decode"]["repair_aware"]["accuracy"] or 0.0
    acc_n = out["decode"]["ignoring_repair"]["accuracy"]
    out["verdict"] = {
        "statement": (
            ("With the key known and only the fire pattern hidden, a DP that carries (last symbol, key drift) recovers %.1f per cent of the "
             "plant, against %.1f per cent for the same decode that assumes one key advance per position. So the repair is what blinds the "
             "existing decoders: the key is not the only obstacle, and a decoder that ignores the fires cannot read even a stream it has the key "
             "for." % (100 * acc_r, 100 * acc_n))
            if acc_r > acc_n + 0.10 else
            ("The repair is not what blinds the decoders: with the key known, carrying the fire state gives %.1f per cent against %.1f per cent "
             "without it, a difference too small to explain the 2 and 4 per cent recovery the drift decoders report. The obstacle is the key "
             "search, and the decoder lane should be ranked as a compute item rather than an instrument item."
             % (100 * acc_r, 100 * acc_n))),
    }
    open(os.path.join(HERE, "lane_808_repair_decode.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
