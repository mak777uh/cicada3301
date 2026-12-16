"""A register-aware objective, calibrated: the map's screens all ask "is this English?", and nothing has asked "is this a list of numbers?".

`K-OPEN-21` is the one open claim that names a blind spot rather than a hypothesis: every screen in this map scores a decode with a
letter n-gram model of English, so a plaintext that is a number list - ten digit runes and a separator, the shape the silent pages carry -
would score as noise under the true key and no sweep would ever see it. That is not a claim about the book; it is a claim about the
instruments, and it is cheap to settle.

This lane builds the objective and measures its power before it says anything about LP2.

    statistic   LLR = log-likelihood of the decoded text under a numeric register minus the same under prose, both fitted with an
                unknown symbol mapping. Mapping is handled by sorting: the empirical frequencies are sorted descending and aligned with
                the model's own descending frequencies, so a decode is judged by *how its mass is distributed*, not by which rune is
                which digit. Under a wrong key the decode is uniform and the two models tie; under the true key on a numeric plant the
                numeric model wins by a wide margin.
    decoder     the repair-aware greedy of the map's own mechanism: subtract the stream, and when the subtraction would print the
                previous symbol (which the encoder never prints) burn one draw and re-subtract. This is the same repair the corpus's
                doublet rate forces (K-INST-335).
    plants      a Benford number list of the corpus's length and a prose text of the same length, each enciphered with a period-40 key
                under the measured suppression 0.807, each mapped through a random symbol permutation so the mapping is unknown.
    null        the same key family, wrong keys, through the same decoder: 300 decoys, so the bar is a maximum, not a mean.

Nothing is claimed about LP2 here unless the real-corpus arm beats that bar.

    python3 analysis/lane_909_register_objective.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_909_register_objective.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
SUPP = 0.807
PERIOD = 40
DECOYS = 300
SEED = 3301
DIGITS = 10          # a number list uses ten digit symbols and a separator
NUM_BINS = DIGITS + 2  # digits, separator, everything else


def benford_list(n, rng):
    """A number list of length n: Benford leading digits, one to four digits, a separator after each number."""
    first = [0.301, 0.176, 0.125, 0.097, 0.079, 0.067, 0.058, 0.051, 0.046, 0.000]
    out = []
    while len(out) < n:
        lead = rng.choices(range(1, 10), weights=first[1:10])[0]
        extra = rng.choice([0, 0, 1, 1, 2, 3])
        digits = [lead] + [rng.randrange(10) for _ in range(extra)]
        out.extend(digits)
        out.append(10)  # separator
    return out[:n]


def prose(n):
    """Prose in the 29-rune alphabet: the KJV transliterated through the gematria digraph table the map uses."""
    src = os.path.join(ROOT, "data", "kjv.txt")
    txt = io.open(src, encoding="utf-8", errors="ignore").read().lower()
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
            ch = txt[i]
            if ch in let:
                out.append(let[ch])
            i += 1
    if not out:
        raise SystemExit("no prose transliterated: is data/kjv.txt present?")
    while len(out) < n:
        out.extend(out[:n - len(out)])
    return out[:n]


def model_from(sample, bins):
    """Descending reference frequencies over `bins` groups, with the tail lumped into the last one."""
    counts = np.bincount(np.asarray(sample), minlength=N).astype(float)
    counts = np.sort(counts)[::-1]
    if len(counts) > bins:
        head = counts[:bins - 1]
        tail = counts[bins - 1:].sum()
        counts = np.concatenate([head, [tail]])
    q = (counts + 0.5) / (counts.sum() + 0.5 * len(counts))
    return q


def score(decoded, q):
    """Log-likelihood of a decode under a reference whose symbol mapping is unknown: sort and align."""
    counts = np.bincount(np.asarray(decoded), minlength=N).astype(float)
    counts = np.sort(counts)[::-1]
    if len(counts) > len(q):
        counts = np.concatenate([counts[:len(q) - 1], [counts[len(q) - 1:].sum()]])
    return float((counts * np.log(q)).sum() / counts.sum())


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


def decode(cipher, stream):
    """Repair-aware greedy: burn a draw whenever the subtraction would print the previous symbol."""
    out, j = [], 0
    for i, c in enumerate(cipher):
        p = (c - stream[j % len(stream)]) % N
        if out and p == out[-1]:
            j += 1
            p = (c - stream[j % len(stream)]) % N
        out.append(p)
        j += 1
    return out


def recovery(dec, plain):
    return float(np.mean(np.asarray(dec) == np.asarray(plain)))


def main():
    rng = random.Random(SEED)
    runes, pages = load()
    n = len(runes)
    q_num = model_from(benford_list(40000, random.Random(7)), NUM_BINS)
    q_pro = model_from(prose(40000), NUM_BINS)

    def llr(dec):
        return score(dec, q_num) - score(dec, q_pro)

    # the two plants, each through a random symbol permutation so the mapping is not the model's
    true_stream = [rng.randrange(N) for _ in range(PERIOD)]
    arms = {}
    for name, plain, seed in (("numeric", benford_list(n, random.Random(11)), SEED + 1),
                              ("prose", prose(n), SEED + 2)):
        perm = list(range(N))
        random.Random(seed).shuffle(perm)
        mapped = [perm[p] for p in plain]
        ct = encipher(mapped, true_stream, random.Random(SEED))
        dec_true = decode(ct, true_stream)
        decoys = []
        for _ in range(DECOYS):
            s = [rng.randrange(N) for _ in range(PERIOD)]
            decoys.append(llr(decode(ct, s)))
        decoys = np.asarray(decoys)
        true_llr = llr(dec_true)
        arms[name] = {
            "recovery_true_key": recovery(dec_true, mapped),
            "llr_true_key": true_llr,
            "llr_null_max": float(decoys.max()), "llr_null_mean": float(decoys.mean()),
            "llr_null_sd": float(decoys.std()),
            "rank": int((decoys > true_llr).sum()) + 1,
            "ciphertext_doublet_rate": float(np.mean(np.asarray(ct[1:]) == np.asarray(ct[:-1]))),
        }

    # the real corpus, same key family, same decoder, same bar
    real = []
    for k in range(DECOYS):
        s = [rng.randrange(N) for _ in range(PERIOD)]
        real.append(llr(decode(runes, s)))
    real = np.asarray(real)
    bar_num = max(arms["numeric"]["llr_null_max"], float(real.max()))
    result = {
        "plants": arms,
        "real_corpus": {"n_keys": int(len(real)), "llr_max": float(real.max()), "llr_mean": float(real.mean()),
                        "llr_sd": float(real.std())},
        "bar": bar_num,
        "corpus_doublet_rate": float(np.mean(np.asarray(runes[1:]) == np.asarray(runes[:-1]))),
        "models": {"numeric": q_num.tolist(), "prose": q_pro.tolist()},
        "note": ("Both models are fitted with an unknown symbol mapping by rank alignment, so the statistic measures how the decode's "
                 "mass is distributed and not which rune stands for which digit. The bar is the larger of the plant null maximum and "
                 "the real-corpus maximum over the same key family."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    for name in ("numeric", "prose"):
        a = arms[name]
        print("%-8s recovery %.3f  llr %+.4f  null max %+.4f  mean %+.4f sd %.4f  rank %d  ct-doublets %.4f"
              % (name, a["recovery_true_key"], a["llr_true_key"], a["llr_null_max"], a["llr_null_mean"],
                 a["llr_null_sd"], a["rank"], a["ciphertext_doublet_rate"]))
    print("real     llr max %+.4f  mean %+.4f sd %.4f  (corpus doublets %.4f)"
          % (real.max(), real.mean(), real.std(), result["corpus_doublet_rate"]))
    print("bar (max of plant null and real) %+.4f -> real %s" % (bar_num, "BEATS BAR" if real.max() > bar_num else "noise"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
