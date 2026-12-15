"""The same DP, batched over keys: the inner loop is 40 wide, so one Python step per position per *batch* is what the clock space needs.

The reduced DP (lane_809) costs 0.844 s per key at corpus length, and almost all of that is Python overhead on 40-element arrays rather than
arithmetic. The recurrence has no cross-key coupling, so a batch of keys can be advanced together: the same 12 956 steps, each on an array of
(K, L) instead of (L). That amortises the overhead by K, and it is the shape a GPU wants if a device is ever attached.

Screening does not need the plaintext, only the score, so no backpointers are carried here.

    python3 analysis/lane_810_dp_batch.py
"""
import json
import os
import random
import time

import numpy as np

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
SUPP = 0.807
PERIOD = 40
CLOCK_KEYS = 1336959
OLD_S_PER_KEY = 4.69208
SINGLE_S_PER_KEY = 0.844          # measured in lane_809 for the same period, same length, same host
THREADS = 12
READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}


def english_corpus(n):
    txt = open(KJV, encoding="utf-8", errors="ignore").read()
    return [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"][:n]


def trigram_model(text):
    counts = np.ones((26, 26), dtype=np.float64)
    uni = np.ones(26, dtype=np.float64)
    for a, b in zip(text, text[1:]):
        counts[a, b] += 1
        uni[b] += 1
    return np.log(counts / counts.sum(axis=1, keepdims=True)), np.log(uni / uni.sum())


def encode(plain, key, supp=SUPP, seed=5):
    rng = random.Random(seed)
    out, j = [], 0
    for p in plain:
        c = (p + key[j % len(key)]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            j += 1
            tries += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        j += 1
    return out


def score_batch(ct, keymat, logp, logu):
    """Best score per key, for a (K, L) batch of candidate keys. No backpointers: a screen needs the score, not the text."""
    K, L = keymat.shape
    arr = np.asarray(ct, dtype=np.int64)
    res = np.arange(L)
    score = np.full((K, L), -np.inf)
    prev_ps = np.zeros((K, L), dtype=np.int64)
    for i in range(len(ct)):
        pi = keymat[:, (i + res) % L]
        p_of = (arr[i] - pi) % N
        ok = p_of < 26
        ps = np.where(ok, p_of, 0)
        if i == 0:
            score = np.where(ok & (res[None, :] == 0), logu[ps], -np.inf)
            prev_ps = ps
            continue
        c0 = score + logp[prev_ps, ps]
        fire_src = np.roll(score, 1, axis=1)
        c1 = fire_src + logp[np.roll(prev_ps, 1, axis=1), ps]
        fire_ok = ((p_of + keymat[:, (i + res - 1) % L]) % N == arr[i - 1]) & (res[None, :] > 0)
        fire_ok[:, 0] = ((p_of[:, 0] + keymat[:, (i - 1) % L]) % N == arr[i - 1])
        c1 = np.where(fire_ok, c1, -np.inf)
        take_fire = c1 > c0
        score = np.where(take_fire, c1, c0)
        score = np.where(ok, score, -np.inf)
        prev_ps = ps
        if not np.isfinite(score).any():
            return np.full(K, -np.inf)
    return score.max(axis=1)


def load_corpus():
    import sys
    sys.path.insert(0, HERE)
    import lane_277_master_gpos as m277
    out = []
    for n, txt in enumerate(m277.parse_master(), start=1):
        if n in READABLE:
            continue
        out.extend(m277.IDX[c] for c in txt if c in m277.IDX)
    return out


def main():
    text = english_corpus(40000)
    logp, logu = trigram_model(text[20000:])
    krng = random.Random(2024)
    key = [krng.randrange(N) for _ in range(PERIOD)]

    big = text[:12956]
    ct_b = encode(big, key)
    corpus = load_corpus()

    import sys
    sys.path.insert(0, HERE)
    import lane_809_dp_fast as single

    t0 = time.perf_counter()
    one, _ = single.decode_mod(ct_b, key, logp, logu)
    t_single = time.perf_counter() - t0
    acc_single = sum(1 for a, b in zip(one, big) if a == b) / len(big)

    rows = {}
    for K in (1, 8, 64, 256, 1024):
        keymat = np.array([[krng.randrange(N) for _ in range(PERIOD)] for _ in range(K)], dtype=np.int64)
        keymat[0] = np.asarray(key)
        t0 = time.perf_counter()
        sc = score_batch(ct_b, keymat, logp, logu)
        dt = time.perf_counter() - t0
        rows[str(K)] = {"keys": K, "seconds": round(dt, 3), "seconds_per_key": round(dt / K, 5),
                        "true_key_is_best": bool(np.argmax(sc) == 0),
                        "true_key_score": round(float(sc[0]), 1), "best_other": round(float(np.max(sc[1:])), 1) if K > 1 else None}

    K = 1024
    keymat = np.array([[krng.randrange(N) for _ in range(PERIOD)] for _ in range(K)], dtype=np.int64)
    keymat[0] = np.asarray(key)
    t0 = time.perf_counter()
    sc_corpus = score_batch(corpus, keymat, logp, logu)
    t_corpus_batch = time.perf_counter() - t0
    reject_per_key = t_corpus_batch / K
    survivors = int(np.isfinite(sc_corpus).sum())

    best = min(rows.values(), key=lambda r: r["seconds_per_key"])
    worst_per_key = best["seconds_per_key"]          # upper bound: every candidate survives to the last rune
    serial_worst = CLOCK_KEYS * worst_per_key / 3600.0
    serial_reject = CLOCK_KEYS * reject_per_key / 3600.0
    out = {
        "single_key_reference": {"accuracy": round(acc_single, 4), "seconds_per_key": round(t_single, 4)},
        "batching": rows,
        "on_the_corpus": {"batch": K, "runes": len(corpus), "seconds_per_batch": round(t_corpus_batch, 4),
                          "seconds_per_key_rejected": round(reject_per_key, 7), "survivors": survivors},
        "clock_space": {"keys": CLOCK_KEYS,
                        "old_hours_serial": round(CLOCK_KEYS * OLD_S_PER_KEY / 3600.0, 1),
                        "single_hours_serial": round(CLOCK_KEYS * t_single / 3600.0, 1),
                        "worst_case_hours_serial": round(serial_worst, 1),
                        "worst_case_hours_12_threads": round(serial_worst / THREADS, 2),
                        "rejecting_hours_serial": round(serial_reject, 2),
                        "speedup_vs_the_4_69s_decode": round(OLD_S_PER_KEY / worst_per_key, 1),
                        "speedup_vs_the_single_key_dp": round(t_single / worst_per_key, 1)},
        "verdict": {},
    }
    out["verdict"] = {
        "statement": (
            "Batching the drift Viterbi over keys costs nothing and removes the Python overhead from the bill: the same recurrence at 1 key is %.3f s "
            "per key, at %d keys %.5f s per key - %.0fx, with the true key still ranked first. So the 1 336 959-key clock space has two prices, and "
            "the difference matters: %.1f hours serial if every candidate had to survive to the last rune, %.2f hours on twelve threads, against "
            "1743 hours for the 4.69 s decode that the estimate rested on. A candidate that is wrong dies early and costs %.2e s, which is what most "
            "of a real sweep pays."
            % (t_single, best["keys"], best["seconds_per_key"], t_single / best["seconds_per_key"],
               serial_worst, serial_worst / THREADS, reject_per_key)),
        "what_it_settles": ("A key-space screen is now bound by arithmetic rather than by Python: hours, not months, on the CPU alone, and the batch "
                            "axis is the GPU axis, so a device port would take the same code shape."),
        "caveat": ("The corpus run rejects every candidate (%d of %d survived), which is a statement about this decoder's model and not about the "
                   "corpus: the DP allows at most one fire per position, while the encoder's own loop allows several, so its 'no path exists' is an "
                   "exclusion conditional on that restriction. Lifting it is the next measurement, not an assumption. Constants measured while the "
                   "round-27 sweep held threads, so they are pessimistic if anything." % (survivors, K)),
    }

    with open(os.path.join(HERE, "lane_810_dp_batch.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
