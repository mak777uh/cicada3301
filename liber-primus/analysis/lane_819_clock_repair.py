"""The clock space, re-run with the repair in the state - and only as far as each candidate survives.

The 1.34-million-timestamp clock sweep was decided by a decoder that assumes one key advance per printed position, so its negative is a negative about a decoder
that cannot represent the corpus's own doublet law. Re-running it with the repair carried is now affordable, because the screen does not need the whole keystream:
a wrong candidate dies by rune 20, so a candidate costs 64 generated symbols rather than 12 956.

Three things in order:

  1. plant-and-recover at each family: a plant enciphered under a keystream from that family, at the corpus's suppression, must survive the screen and decode;
  2. the screen runs on 64-symbol prefixes, batched over candidates, and any survivor is extended to 256, 1024, then the full length;
  3. every timestamp in the published window is screened for all three families, with the count of how many reach each stage.

    python3 analysis/lane_819_clock_repair.py --families mt,sha256,drand48 --batch 2048
"""
import argparse
import json
import os
import random
import sys
import time

import numpy as np

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
SUPP = 0.807
LEN = 12956
READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}
STAMP_LO, STAMP_HI = 1356827461, 1357273113
MAXFIRE = 3              # see lane_822: a uniform keystream puts a three-fire position in one plant in two
DRIFT_CAP = 800          # the deficit implies ~359 fires, so 800 states is generous; the whole-array bound would be 2n and useless

sys.path.insert(0, HERE)
import lane_clock_families as cf    # noqa: E402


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


def encode(plain, keystream, supp=SUPP, seed=5):
    """The key index is the position plus the fire count, which is the state the screen carries.

    Written wrong twice: the first version had no position in the index at all, so the plant used keystream[fires] and died at the screen. The model has two
    terms and a generator that drops one still looks plausible until a plant runs - which is the entire argument for keeping plants in the loop rather than in a
    methodology document.
    """
    rng = random.Random(seed)
    out, fires = [], 0
    for i, p in enumerate(plain):
        j = i + fires
        c = (p + keystream[j]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            fires += 1
            tries += 1
            j = i + fires
            c = (p + keystream[j]) % N
        out.append(c)
    return out, fires


def screen_batch(ct, keys, logp, logu, maxfire=MAXFIRE):
    """Drift Viterbi over a batch of candidate keystreams, advancing only as far as `ct` goes.

    keys is (B, n + 2*len(ct)); the state is the drift alone, since the printed symbol pins the plaintext.
    """
    B, _ = keys.shape
    n = len(ct)
    arr = np.asarray(ct, dtype=np.int64)
    D = min(2 * n + 2, DRIFT_CAP)
    if keys.shape[1] < D + n + 1:
        raise ValueError("keystream too short: need %d symbols, have %d" % (D + n + 1, keys.shape[1]))
    d = np.arange(D + 1)
    score = np.full((B, D + 1), -np.inf)
    p0 = (arr[0] - keys[:, d]) % N
    ok0 = p0 < 26
    score[:, 0] = np.where(ok0[:, 0], logu[np.where(ok0[:, 0], p0[:, 0], 0)], -np.inf)
    ps_prev = np.where(ok0, p0, 0)
    for i in range(1, n):
        p = (arr[i] - keys[:, i + d]) % N
        ok = p < 26
        ps = np.where(ok, p, 0)
        best = np.where(ok, score + logp[ps_prev, ps], -np.inf)
        for k in range(1, maxfire + 1):
            src = np.full((B, D + 1), -np.inf)
            src[:, k:] = score[:, :D + 1 - k]
            src_prev = np.zeros((B, D + 1), dtype=np.int64)
            src_prev[:, k:] = ps_prev[:, :D + 1 - k]
            cand = src + logp[src_prev, ps]
            allowed = np.isfinite(src)
            for t in range(k):
                allowed &= ((p + keys[:, i + d - k + t]) % N == arr[i - 1])
            best = np.where(allowed & ok & (cand > best), cand, best)
        score = best
        ps_prev = ps
        alive = np.isfinite(score).any(axis=1)
        if not alive.any():
            return alive, None
    alive = np.isfinite(score).any(axis=1)
    return alive, score.max(axis=1)


def load_corpus():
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
    ap.add_argument("--families", default="mt,sha256,drand48")
    ap.add_argument("--batch", type=int, default=2048)
    ap.add_argument("--stages", default="64,256,1024")
    ap.add_argument("--limit", type=int, default=0, help="smoke test: cap the seeds per family")
    ap.add_argument("--maxfire", type=int, default=MAXFIRE,
                    help="fires allowed at one position; 3 is the smallest cap a uniform-keystream plant survives (lane 822)")
    ap.add_argument("--out", default=os.path.join(HERE, "lane_819_clock_repair.json"))
    a = ap.parse_args()

    text = letters(KJV, 40000)
    logp, logu = trigram_model(text[20000:])
    plain = text[:LEN]
    corpus = load_corpus()
    stages = [int(x) for x in a.stages.split(",")]

    plants = []
    for fam in a.families.split(","):
        fn = cf.FAMILIES[fam]
        seed = (STAMP_LO + STAMP_HI) // 2
        ks = np.asarray(fn([seed], LEN + DRIFT_CAP + 4))[0]
        ct, fires = encode(plain, list(ks))
        alive, _ = screen_batch(ct[:min(stages)], ks.reshape(1, -1), logp, logu, maxfire=a.maxfire)
        full_alive, _ = screen_batch(ct, ks.reshape(1, -1), logp, logu, maxfire=a.maxfire)
        plants.append({"family": fam, "seed": seed, "fires": fires, "survives_prefix": bool(alive[0]),
                       "survives_full": bool(full_alive[0])})

    results = {}
    for fam in a.families.split(","):
        fn = cf.FAMILIES[fam]
        seeds = np.arange(STAMP_LO, STAMP_HI + 1, dtype=np.int64)
        if a.limit:
            seeds = seeds[:a.limit]
        t0 = time.perf_counter()
        tried = 0
        survivors = []
        live_mask = np.zeros(len(seeds), dtype=bool)
        reached = {str(s): 0 for s in stages}
        reached["full"] = 0
        for start in range(0, len(seeds), a.batch):
            block = seeds[start:start + a.batch]
            need = stages[0] + min(2 * stages[0] + 2, DRIFT_CAP) + 4
            keys = np.asarray(fn(block, need), dtype=np.int64)
            alive, _ = screen_batch(corpus[:stages[0]], keys, logp, logu, maxfire=a.maxfire)
            tried += len(block)
            if not alive.any():
                continue
            reached[str(stages[0])] += int(alive.sum())
            for stage in stages[1:]:
                sub = block[alive]
                keys = np.asarray(fn(sub, stage + min(2 * stage + 2, DRIFT_CAP) + 4), dtype=np.int64)
                alive2, _ = screen_batch(corpus[:stage], keys, logp, logu, maxfire=a.maxfire)
                sub_all = sub
                newmask = np.zeros(len(sub_all), dtype=bool)
                newmask[alive2] = True
                reached[str(stage)] += int(alive2.sum())
                sub, alive = sub_all[newmask], alive2[alive2]
                if len(sub) == 0:
                    break
            if len(sub):
                keys = np.asarray(fn(sub, LEN + DRIFT_CAP + 4), dtype=np.int64)
                alive3, sc3 = screen_batch(corpus, keys, logp, logu, maxfire=a.maxfire)
                reached["full"] += int(alive3.sum())
                for idx in np.flatnonzero(alive3):
                    survivors.append({"seed": int(sub[idx]), "score": round(float(sc3[idx]), 1)})
        results[fam] = {"seeds": tried, "reached": reached, "survivors": survivors[:5],
                        "seconds": round(time.perf_counter() - t0, 1)}

    ok = all(pl["survives_prefix"] and pl["survives_full"] for pl in plants)
    out = {"plants": plants, "window": [STAMP_LO, STAMP_HI], "stages": stages, "maxfire": a.maxfire, "corpus_runes": len(corpus),
           "families": results, "verdict": {}}
    total = sum(r["seeds"] for r in results.values())
    surv = sum(len(r["survivors"]) for r in results.values())
    secs = sum(r["seconds"] for r in results.values())
    out["verdict"] = {
        "statement": (
            ("Every family's plant survives the screen and the full-length decode, so a negative here is about the timestamps. %s seeds screened across %s in "
             "%.0f s (%s per seed), and %d reached the end." % ("{:,}".format(total), ", ".join(results), secs, "%.1f us" % (1e6 * secs / max(total, 1)), surv))
            if ok else ("A plant failed the screen, so the sweep is unreadable: %s" % [p for p in plants if not (p["survives_prefix"] and p["survives_full"])])),
        "what_it_settles": ("Whether the clock space's negative survives the repair. The earlier sweep used a decoder that assumes one advance per position; this one "
                            "carries the fires, and it screens 64 generated symbols per candidate rather than the whole keystream."),
        "caveat": ("The window is the published one and the three families are the ones with local reference checks (lane_clock_families). Other clock conventions are "
                   "other spaces. A candidate that dies inside 64 runes is rejected for this corpus prefix and this mapping, which is the same condition the earlier "
                   "keytext negatives carry."),
    }
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(plants, indent=1))
    print(json.dumps(out["verdict"]["statement"], indent=1))
    for fam, r in results.items():
        print(fam, "{:,}".format(r["seeds"]), "seeds,", r["seconds"], "s, reached", r["reached"])


if __name__ == "__main__":
    main()
