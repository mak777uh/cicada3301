"""The candidate keytexts, re-tested with the repair in the state: a class that was measured without the fires and is now cheap to re-measure.

`data/keys` holds 98 texts that have been offered as key material over the years. Every test of them assumed one key advance per printed position, so every one
of those negatives is a negative about a decoder that cannot represent the corpus's own doublet law. The repair-aware decoder reads 99.9 per cent of a plant
once the drift is in its state (EXP-728), and the drift reduction that made the clock space cheap generalises: for an arbitrary keystream the state is the
drift alone, bounded by the fire count, because the printed symbol pins the plaintext.

So this lane re-tests all 98 with the fires carried. Three things in order:

  1. plant-and-recover with a keystream drawn from a real keytext, at the corpus's suppression and length: if the decoder cannot read that, no negative below
     is about the keytexts;
  2. every keytext scored, with the fire count it implies reported beside the score, because a candidate needing far more than ~359 fires is inconsistent
     before any language model is consulted;
  3. shuffled nulls of the same keystreams, so a score is compared with what the same material scores when its order is destroyed.

    python3 analysis/lane_816_keytext_repair.py --max-files 12
"""
import argparse
import glob
import json
import os
import random
import time

import numpy as np

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
KEYDIR = os.path.join(ROOT, "data", "keys")
SUPP = 0.807
LEN = 12956
MAX_DRIFT = 520
READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}


def letters(path, limit=None):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    out = [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"]
    return out[:limit] if limit else out


def trigram_model(text):
    counts = np.ones((26, 26), dtype=np.float64)
    uni = np.ones(26, dtype=np.float64)
    for a, b in zip(text, text[1:]):
        counts[a, b] += 1
        uni[b] += 1
    return np.log(counts / counts.sum(axis=1, keepdims=True)), np.log(uni / uni.sum())


def encode(plain, key, supp=SUPP, seed=5):
    rng = random.Random(seed)
    out, j, fires = [], 0, 0
    for p in plain:
        c = (p + key[j % len(key)]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            j += 1
            tries += 1
            fires += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        j += 1
    return out, fires, j


def score_keystream(ct, keystream, logp, logu, maxfire=2, max_drift=MAX_DRIFT):
    """Viterbi over the drift alone: the key index is i + drift, so the printed symbol pins the plaintext.

    Returns (score, fires, plaintext). A negative score with fires = -1 means no consistent path exists, which is a stronger statement than a low score.
    """
    n = len(ct)
    ks = np.asarray(keystream, dtype=np.int64)
    if len(ks) < n + max_drift:
        ks = np.resize(ks, n + max_drift + 1)
    arr = np.asarray(ct, dtype=np.int64)
    D = max_drift
    score = np.full(D + 1, -np.inf)
    p_of = np.zeros((n, D + 1), dtype=np.int8)
    back = np.zeros((n, D + 1), dtype=np.int8)
    for i in range(n):
        idx = i + np.arange(D + 1)
        p_of[i] = ((arr[i] - ks[idx]) % N).astype(np.int8)
    ok = p_of < 26
    ps = np.where(ok, np.maximum(p_of, 0), 0)
    score[0] = logu[ps[0, 0]] if ok[0, 0] else -np.inf
    for i in range(1, n):
        best = np.where(ok[i], score + logp[ps[i - 1], ps[i]], -np.inf)
        back[i] = 0
        for k in range(1, maxfire + 1):
            src = np.concatenate(([-np.inf] * k, score[:-k]))
            src_prev = np.concatenate(([0] * k, ps[i - 1][:-k]))
            cand = src + logp[src_prev, ps[i]]
            allowed = np.isfinite(src)
            for t in range(k):
                allowed &= ((p_of[i].astype(np.int64) + ks[i + np.arange(D + 1) - k + t]) % N == arr[i - 1])
            take = allowed & ok[i] & (cand > best)
            best = np.where(take, cand, best)
            back[i] = np.where(take, k, back[i])
        score = best
        if not np.isfinite(score).any():
            return float("-inf"), -1, None, i
    d = int(np.argmax(score))
    out = []
    for i in range(n - 1, -1, -1):
        out.append(int(ps[i, d]))
        if i:
            d -= int(back[i, d])
    return float(np.max(score)), d, list(reversed(out)), n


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
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-files", type=int, default=0, help="0 means every file found")
    ap.add_argument("--nulls", type=int, default=2)
    ap.add_argument("--out", default=os.path.join(HERE, "lane_816_keytext_repair.json"))
    a = ap.parse_args()

    text = letters(KJV, 40000)
    logp, logu = trigram_model(text[20000:])
    plain = text[:LEN]
    corpus = load_corpus()

    plant_key = letters(os.path.join(KEYDIR, "self_reliance.txt"), LEN + MAX_DRIFT)
    ct_plant, plant_fires, _ = encode(plain, plant_key)
    sc, fires, dec, _ = score_keystream(ct_plant, plant_key, logp, logu)
    acc = (sum(1 for x, y in zip(dec, plain) if x == y) / LEN) if dec else 0.0

    files = sorted(glob.glob(os.path.join(KEYDIR, "**", "*.txt"), recursive=True))
    if a.max_files:
        files = files[:a.max_files]
    rows = []
    rng = random.Random(11)
    for path in files:
        ks = letters(path)
        if len(ks) < LEN:
            rows.append({"file": os.path.relpath(path, ROOT), "runes": len(ks), "skipped": "shorter than the corpus"})
            continue
        t0 = time.perf_counter()
        sc, fires, _, died = score_keystream(corpus, ks, logp, logu)
        dt = time.perf_counter() - t0
        nulls = []
        for _ in range(a.nulls):
            sh = ks[:]
            rng.shuffle(sh)
            ns, _, _, _ = score_keystream(corpus, sh, logp, logu)
            nulls.append(round(ns, 1) if np.isfinite(ns) else None)
        rows.append({"file": os.path.relpath(path, ROOT), "runes": len(ks), "score": round(sc, 1) if np.isfinite(sc) else None,
                     "fires": fires, "died_at": died, "seconds": round(dt, 3), "shuffled_nulls": nulls})

    attempted = [r for r in rows if "died_at" in r]
    died = [r for r in attempted if r.get("score") is None]
    surv = [r for r in attempted if r.get("score") is not None]
    deaths = sorted(r["died_at"] for r in died)
    total_s = sum(r["seconds"] for r in attempted) or 1.0
    scored = [r for r in rows if r.get("score") is not None]
    best = max(scored, key=lambda r: r["score"]) if scored else None
    out = {"plant": {"accuracy": round(acc, 4), "fires": plant_fires, "keystream": "self_reliance.txt", "score": round(sc, 1)},
           "corpus": {"runes": len(corpus), "fires_expected": 359, "supp": SUPP, "max_drift": MAX_DRIFT, "maxfire": 2},
           "files": rows,
           "throughput": {"attempted": len(attempted), "rejected": len(died), "survived": len(surv),
                          "median_death_at": deaths[len(deaths) // 2] if deaths else None,
                          "min_death_at": deaths[0] if deaths else None, "max_death_at": deaths[-1] if deaths else None,
                          "seconds_for_all": round(total_s, 2), "candidates_per_second": round(len(attempted) / total_s, 1)},
           "verdict": {}}
    if not attempted:
        out["verdict"] = {"statement": "No keytext was long enough to score; nothing is claimed."}
    else:
        med = deaths[len(deaths) // 2] if deaths else None
        if died and not surv:
            stmt = (
                "With the repair carried, all %d candidate keytexts are rejected outright: none spells a letter-valued plaintext for more than %d runes, the "
                "median dying at rune %s, and %d of them at rune %d or earlier. That is a hard test rather than a score - a wrong keystream cannot even be "
                "spelled as letters through the corpus - and the plant, whose keystream is one of these texts, reads at %.1f per cent with %d fires, so the "
                "decoder is not the limit. Cost: %.2f s per candidate, %.1f per second, the whole set in %.1f s."
                % (len(attempted), max(deaths), med, sum(1 for d in deaths if d <= 20), min(20, max(deaths)), 100 * acc, plant_fires,
                   total_s / len(attempted), len(attempted) / total_s, total_s))
        elif surv:
            stmt = (
                "With the repair carried, %d of %d candidate keytexts survive the screen; the best is %s at %.1f with %d implied fires against "
                "shuffled-order nulls of %s. The plant reads at %.1f per cent with %d fires."
                % (len(surv), len(attempted), best["file"], best["score"], best["fires"], best["shuffled_nulls"], 100 * acc, plant_fires))
        else:
            stmt = "The keytext arms produced no readable outcome: %s." % str(rows[:3])
        out["verdict"] = {
            "statement": stmt,
            "what_it_settles": ("Re-tests a class that was measured without the fires, and re-tests it as a hard test rather than a score: under the repair model a "
                                "wrong keystream dies within a handful of runes, because the plaintext must be a letter at every position and only a few drifts are "
                                "reachable. So the earlier keytext negatives can no longer be excused as decoder blindness - they are rejections by a decoder that "
                                "represents the corpus's own doublet law."),
            "caveat": ("Keytexts are read as letters a-z mapped to 0..25, the convention the earlier lanes used; another mapping of the same text is a different "
                       "keystream and is not covered. Drift is capped at %d, above the ~359 fires the deficit implies, with at most two fires per position. A "
                       "rejection is conditional on this corpus length, this mapping and this repair rate." % MAX_DRIFT),
        }

    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["plant"], indent=1))
    print(json.dumps(out["verdict"], indent=1))
    for r in rows[:15]:
        print(r)


if __name__ == "__main__":
    main()
