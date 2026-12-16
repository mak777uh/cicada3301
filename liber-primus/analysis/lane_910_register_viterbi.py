"""The register objective with a decoder that can carry the repair: measured on plants before it is pointed at the book.

`K-OPEN-21` names a blind spot in the instruments rather than in the book: every screen here scores a decode as English, so a plaintext
that is a number list - ten digit runes and a separator, the shape the silent pages carry - would be scored as noise under the true key
and no sweep would ever see it. `lane_909` built the statistic and could not test it, because the repair-aware *greedy* decodes a plant
at 3.7 per cent: a null from an objective whose decoder cannot read its own plant is unreadable, which is the U column of the closure map.

This lane removes that blocker the way the map's own fast DP does it: with a period-L stream the only hidden state is how many draws were
burned, so the decoder is a Viterbi over the residue r = burned-so-far modulo L, and a fire at a position is a transition r -> r + b. The
emission is the register model's own log-probability of the plaintext value the subtraction yields, which makes the objective *and* the
decoder the same object: the numeric model decodes numerics and the prose model decodes prose, and a decode is judged by which model's
best path scores higher.

    plant numeric  + numeric model   -> recovery and score: does the objective see a number list at all?
    plant numeric  + prose model     -> what an English screen would have said about the same ciphertext
    plant prose    + prose model     -> the control that the machinery is not simply blind
    plant prose    + numeric model   -> the other direction of the same question

Then the real corpus, through both models on the same key family, with the plants' decoy distributions as the bar.

    python3 analysis/lane_910_register_viterbi.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_910_register_viterbi.json")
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


def prose(n):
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


def numeric_model():
    """A number list by value: digits 0-9, a separator at 10, everything else rare."""
    q = np.full(N, 1e-3)
    digits = np.array([0.117, 0.114, 0.111, 0.108, 0.105, 0.102, 0.099, 0.096, 0.093, 0.090])
    q[:10] = digits * 0.82
    q[10] = 0.18
    return q / q.sum()


def prose_model(sample):
    counts = np.bincount(np.asarray(sample), minlength=N).astype(float) + 0.5
    return counts / counts.sum()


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


def viterbi(ct, stream, q, burn=BURN):
    """Best path over the burn residue. Returns (score per rune, decoded plaintext)."""
    L = len(stream)
    ct = np.asarray(ct)
    st = np.asarray(stream)
    idx = np.arange(L)
    neg = -1e18
    first = (ct[0] - st[idx]) % N
    score = np.log(q[first])
    ptr = np.zeros((len(ct), L), dtype=np.int8)
    for i in range(1, len(ct)):
        p = (ct[i] - st[(i + idx) % L]) % N
        em = np.log(q[p])
        best = np.full(L, neg)
        arg = np.zeros(L, dtype=np.int8)
        for b in range(burn + 1):
            cand = np.roll(score, b) + em
            take = cand > best
            best = np.where(take, cand, best)
            arg = np.where(take, b, arg)
        score = best
        ptr[i] = arg
    r = int(np.argmax(score))
    total = float(score[r])
    out = [0] * len(ct)
    for i in range(len(ct) - 1, -1, -1):
        out[i] = int((ct[i] - st[(i + r) % L]) % N)
        r = (r - int(ptr[i][r])) % L
    return total / len(ct), out


def recovery(dec, plain):
    return float(np.mean(np.asarray(dec) == np.asarray(plain)))


def main():
    rng = random.Random(SEED)
    corpus, _ = load()
    n = len(corpus)
    q_num = numeric_model()
    q_pro = prose_model(prose(40000))

    true_stream = [rng.randrange(N) for _ in range(PERIOD)]
    arms = {}
    for name, plain in (("numeric", benford_list(n, random.Random(11))), ("prose", prose(n))):
        ct = encipher(plain, true_stream, random.Random(SEED))
        s_num, d_num = viterbi(ct, true_stream, q_num)
        s_pro, d_pro = viterbi(ct, true_stream, q_pro)
        decoys = []
        for _ in range(DECOYS):
            s = [rng.randrange(N) for _ in range(PERIOD)]
            a, _ = viterbi(ct, s, q_num)
            b, _ = viterbi(ct, s, q_pro)
            decoys.append(a - b)
        decoys = np.asarray(decoys)
        delta = s_num - s_pro
        arms[name] = {
            "recovery_numeric_model": recovery(d_num, plain),
            "recovery_prose_model": recovery(d_pro, plain),
            "score_numeric_model": s_num, "score_prose_model": s_pro, "delta": delta,
            "decoy_delta_max": float(decoys.max()), "decoy_delta_mean": float(decoys.mean()),
            "decoy_delta_sd": float(decoys.std()),
            "rank_of_true_key": int((decoys > delta).sum()) + 1,
            "ciphertext_doublets": float(np.mean(np.asarray(ct[1:]) == np.asarray(ct[:-1]))),
        }

    real = []
    for _ in range(DECOYS):
        s = [rng.randrange(N) for _ in range(PERIOD)]
        a, da = viterbi(corpus, s, q_num)
        b, db = viterbi(corpus, s, q_pro)
        real.append([a - b, recovery(da, corpus), recovery(db, corpus)])
    real = np.asarray(real)
    bar = max(arms["numeric"]["decoy_delta_max"], float(real[:, 0].max()))

    result = {
        "plants": arms,
        "real_corpus": {"n_keys": int(len(real)), "delta_max": float(real[:, 0].max()),
                        "delta_mean": float(real[:, 0].mean()), "delta_sd": float(real[:, 0].std())},
        "bar": bar,
        "corpus_doublets": float(np.mean(np.asarray(corpus[1:]) == np.asarray(corpus[:-1]))),
        "models": {"numeric": q_num.tolist(), "prose": q_pro.tolist()},
        "note": ("Both models are held fixed by value (digits 0-9, separator 10) so that the objective and the decoder are one object; "
                 "the price is that the plant's own symbol mapping is the model's, which is stated rather than hidden. Decoys are random "
                 "period-40 streams; delta = numeric score minus prose score on the same ciphertext, so each key is its own control."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    for name in ("numeric", "prose"):
        a = arms[name]
        print("%-8s recovery: numeric model %.3f, prose model %.3f | delta %+.4f, decoys mean %+.4f sd %.4f max %+.4f, rank %d"
              % (name, a["recovery_numeric_model"], a["recovery_prose_model"], a["delta"],
                 a["decoy_delta_mean"], a["decoy_delta_sd"], a["decoy_delta_max"], a["rank_of_true_key"]))
    print("real     delta max %+.4f mean %+.4f sd %.4f  | bar %+.4f -> %s"
          % (real[:, 0].max(), real[:, 0].mean(), real[:, 0].std(), bar,
             "BEATS BAR" if real[:, 0].max() > bar else "noise"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
