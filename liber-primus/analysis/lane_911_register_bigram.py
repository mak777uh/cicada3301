"""Both arms of the register question with a bigram decoder: a unigram prose model could not police prose, so it was not policing anything.

`lane_910` gave the register question power on the numeric side (94.2 per cent of a numeric plant) and none on the prose side (16.2 per cent),
because a unigram prose model is barely a decoder. That asymmetry matters: the claim the screen has to support is "the corpus is not a
number list", and a screen whose prose arm cannot read prose cannot tell a prose ciphertext from a numeric one on the merits - it can only
tell when the numeric model happens to win.

The fix is inherent in the drift DP rather than bolted on. With a periodic stream the plaintext at position i is p = (c_i - k_{i+r}) mod 29, so
the previous plaintext is a function of (i-1, r-b) where b is the number of draws burned at i. The bigram therefore costs no extra state: the
residue r stays the only hidden variable, and b enters the emission instead of the state space. So both arms get a bigram for the price of
one, and the two models finally differ in what they know rather than in how well they decode.

    plant numeric + numeric bigram   vs  + prose bigram      does the numeric arm still read a number list?
    plant prose   + prose bigram     vs  + numeric bigram    does the prose arm now read prose?
    real corpus, both models, same key family, plants as the bar

    python3 analysis/lane_911_register_bigram.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_911_register_bigram.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
SUPP = 0.807
PERIOD = 40
BURN = 3
DECOYS = 40
SEED = 3301


def benford_list(n, rng):
    first = [0.301, 0.176, 0.125, 0.097, 0.079, 0.067, 0.058, 0.051, 0.046]
    out = []
    while len(out) < n:
        lead = rng.choices(range(1, 10), weights=first)[0]
        extra = rng.choice([0, 0, 1, 1, 2, 3])
        out.extend([lead] + [rng.randrange(10) for _ in range(extra)])
        out.append(10)
    return out[:n]


def transliterate(n):
    txt = io.open(os.path.join(ROOT, "data", "kjv.txt"), encoding="utf-8", errors="ignore").read().lower()
    trig = {"th": 2, "eo": 12, "ng": 21, "oe": 22, "ae": 25, "ia": 27, "ea": 28}
    let = {"a": 24, "b": 17, "c": 5, "d": 23, "e": 18, "f": 0, "g": 6, "h": 8, "i": 10, "j": 11, "l": 20,
           "m": 19, "n": 9, "o": 3, "p": 13, "r": 4, "s": 15, "t": 16, "u": 1, "w": 7, "x": 14, "y": 26}
    out, i = [], 0
    while len(out) < n and i < len(txt):
        two = txt[i:i + 2]
        if two in trig:
            out.append(trig[two])
            i += 2
        else:
            if txt[i] in let:
                out.append(let[txt[i]])
            i += 1
    if not out:
        raise SystemExit("data/kjv.txt missing")
    while len(out) < n:
        out.extend(out[:n - len(out)])
    return out[:n]


def numeric_bigram():
    """Digits run into digits, a separator closes a number, and a number never starts with the separator."""
    q = np.full((N, N), 1e-4)
    for d in range(10):
        for e in range(10):
            q[d, e] = 0.082
        q[d, 10] = 0.180
    for d in range(10):
        q[10, d] = 0.100
    q[10, 10] = 1e-4
    return q / q.sum(axis=1, keepdims=True)


def prose_bigram(sample):
    counts = np.full((N, N), 0.2)
    a = np.asarray(sample)
    for x, y in zip(a[:-1], a[1:]):
        counts[x, y] += 1.0
    return counts / counts.sum(axis=1, keepdims=True)


def encipher(plain, stream, rng):
    out, j = [], 0
    for p in plain:
        c = (p + stream[j % len(stream)]) % N
        while out and c == out[-1] and rng.random() < SUPP:
            j += 1
            c = (p + stream[j % len(stream)]) % N
        out.append(c)
        j += 1
    return out


def viterbi(ct, stream, Q, burn=BURN):
    """Bigram over the plaintext, residue over the burn count: the state is r, the burn enters the emission."""
    L = len(stream)
    ct = np.asarray(ct)
    st = np.asarray(stream)
    idx = np.arange(L)
    n = len(ct)
    neg = -1e18
    start = np.log(Q.mean(axis=0))
    first_p = (ct[0] - st[idx]) % N
    score = start[first_p]
    ptr = np.zeros((n, L), dtype=np.int8)
    logQ = np.log(Q)
    p = (ct[1:, None] - st[(np.arange(1, n)[:, None] + idx[None, :]) % L]) % N
    for k in range(n - 1):
        i = k + 1
        best = np.full(L, neg)
        arg = np.zeros(L, dtype=np.int8)
        for b in range(burn + 1):
            prev_r = (idx - b) % L
            p_prev = (ct[i - 1] - st[((i - 1) + prev_r) % L]) % N
            cand = score[prev_r] + logQ[p_prev, p[k]]
            take = cand > best
            best = np.where(take, cand, best)
            arg = np.where(take, b, arg)
        score = best
        ptr[i] = arg
    r = int(np.argmax(score))
    total = float(score[r])
    out = [0] * n
    for i in range(n - 1, -1, -1):
        out[i] = int((ct[i] - st[(i + r) % L]) % N)
        if i:
            r = (r - int(ptr[i][r])) % L
    return total / n, out


def recovery(dec, plain):
    return float(np.mean(np.asarray(dec) == np.asarray(plain)))


def read(dec, Q):
    """How readable a decode is under a model, per rune."""
    a = np.asarray(dec)
    return float(np.mean(np.log(Q[a[:-1], a[1:]])))


def main():
    rng = random.Random(SEED)
    corpus, _ = load()
    n = len(corpus)
    Q_num = numeric_bigram()
    Q_pro = prose_bigram(transliterate(60000))

    true_stream = [rng.randrange(N) for _ in range(PERIOD)]
    arms = {}
    for name, plain in (("numeric", benford_list(n, random.Random(11))), ("prose", transliterate(n))):
        ct = encipher(plain, true_stream, random.Random(SEED))
        s_num, d_num = viterbi(ct, true_stream, Q_num)
        s_pro, d_pro = viterbi(ct, true_stream, Q_pro)
        decoys = []
        for _ in range(DECOYS):
            s = [rng.randrange(N) for _ in range(PERIOD)]
            a, _ = viterbi(ct, s, Q_num)
            b, _ = viterbi(ct, s, Q_pro)
            decoys.append(a - b)
        decoys = np.asarray(decoys)
        delta = s_num - s_pro
        arms[name] = {
            "recovery_numeric_model": recovery(d_num, plain),
            "recovery_prose_model": recovery(d_pro, plain),
            "read_numeric_decode_under_prose": read(d_num, Q_pro),
            "read_prose_decode_under_numeric": read(d_pro, Q_num),
            "delta": delta, "decoy_delta_max": float(decoys.max()),
            "decoy_delta_mean": float(decoys.mean()), "decoy_delta_sd": float(decoys.std()),
            "rank_of_true_key": int((decoys > delta).sum()) + 1,
        }

    real = []
    for _ in range(DECOYS):
        s = [rng.randrange(N) for _ in range(PERIOD)]
        a, da = viterbi(corpus, s, Q_num)
        b, db = viterbi(corpus, s, Q_pro)
        real.append([a - b, read(da, Q_pro), read(db, Q_pro)])
    real = np.asarray(real)
    bar = max(arms["numeric"]["decoy_delta_max"], float(real[:, 0].max()))

    result = {
        "plants": arms,
        "real_corpus": {"n_keys": int(len(real)), "delta_max": float(real[:, 0].max()),
                        "delta_mean": float(real[:, 0].mean()), "delta_sd": float(real[:, 0].std()),
                        "read_prose_decode_under_prose_max": float(real[:, 2].max())},
        "bar": bar,
        "note": ("Both arms are bigrams over the same 29-value alphabet, and the previous plaintext is a function of the residue and the burn "
                 "count, so the bigram costs no extra state. read() scores a decode under a model per rune, which is how a decode from one arm "
                 "is judged by the other: the cross-read is what a screen can check when it does not know the register in advance."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    for name in ("numeric", "prose"):
        a = arms[name]
        print("%-8s recovery numeric %.3f prose %.3f | cross-read num->prose %+.3f pro->num %+.3f | delta %+.4f decoy max %+.4f rank %d"
              % (name, a["recovery_numeric_model"], a["recovery_prose_model"],
                 a["read_numeric_decode_under_prose"], a["read_prose_decode_under_numeric"],
                 a["delta"], a["decoy_delta_max"], a["rank_of_true_key"]))
    print("real     delta max %+.4f mean %+.4f sd %.4f | prose-read max %+.3f | bar %+.4f -> %s"
          % (real[:, 0].max(), real[:, 0].mean(), real[:, 0].std(), real[:, 2].max(), bar,
             "BEATS BAR" if real[:, 0].max() > bar else "noise"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
