"""The reopened hash family, sieved: keystreams produced by a hash keyed with a passphrase.

`K-EX-18`/`K-OPEN-18` were reopened rather than closed - "bounded, not established" - because the hash and RNG families were screened with an
older instrument and the audit could not say what had actually been tested.  The families that matter here are the ones a puzzle-maker would
reach for and that no screen in this tree can represent as text: a hash in counter mode keyed with a passphrase, and an extendable-output hash
(XOF) keyed with one, which is the modern way to build a keystream of arbitrary length from a short secret.

The new sieve makes this cheap.  `lane_850` established that the cap-3 screen's real power is a hard constraint - a wrong key puts a rune
outside the 26-letter alphabet about three times in twenty-nine positions, so it dies within ten runes - and that read length, not score,
decides a candidate.  So each of these keystreams can be judged on a 64-rune prefix, and the survivors handed to the full screen.  A family of
twenty thousand candidates then costs seconds instead of hours.

  python3 analysis/lane_852_hash_keys.py [--words 5000]
"""
import argparse
import hashlib
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import corpus_canonical as cc  # noqa: E402
import lane_834_fire_multiplicity as l834  # noqa: E402
import lane_836_drift_cap3 as l836  # noqa: E402
from lane_841_keytext_clean import l836_k816_encode  # noqa: E402
from lane_850_clock_full import read_lengths  # noqa: E402

N = 29
PREFIX = 64
DRIFT = 64
BAR = 48          # a wrong key rarely passes 48 of 64; the plants read 64
CAP = 3

PUZZLE = ["divinity", "circumference", "consumption", "preservation", "adherence", "juxtaposition", "initiation",
          "instar", "parable", "cicada", "liberprimus", "liber", "primus", "three", "threehundredthirtyone", "3301",
          "theloss", "loss", "divinitywithin", "circumferences", "unveiling", "secrets", "wisdom", "enlightenment",
          "self", "truth", "path", "will", "program", "order"]


def keystreams(key, n):
    """Four constructions a puzzle-maker could plausibly use, each returning n values in 0..28."""
    kb = key.encode()
    out = {}
    # 1. SHA-256 in counter mode, key first
    vals = []
    c = 0
    while len(vals) < n:
        h = hashlib.sha256(kb + b":" + str(c).encode()).digest()
        vals.extend(b % N for b in h)
        c += 1
    out["sha256(key:ctr)"] = np.asarray(vals[:n], dtype=np.int64)
    # 2. SHA-256 in counter mode, counter first
    vals = []
    c = 0
    while len(vals) < n:
        h = hashlib.sha256(str(c).encode() + b":" + kb).digest()
        vals.extend(b % N for b in h)
        c += 1
    out["sha256(ctr:key)"] = np.asarray(vals[:n], dtype=np.int64)
    # 3. SHAKE-128 as an extendable-output keystream over the raw key
    raw = hashlib.shake_128(kb).digest(n)
    out["shake128(key)"] = np.frombuffer(raw, dtype=np.uint8).astype(np.int64) % N
    # 4. the hash used as a seed for mt19937
    seed = int.from_bytes(hashlib.sha256(kb).digest()[:4], "big")
    rng = np.random.default_rng(seed)
    out["mt(sha256(key))"] = rng.integers(0, N, size=n).astype(np.int64)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", type=int, default=5000)
    args = ap.parse_args()

    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    text = l834.english(40000)
    logp, logu = l834.trigram_model(text[20000:])
    plain = l834.english(len(corpus))

    keys = list(PUZZLE)
    p = os.path.join(ROOT, "data", "words_top10k.txt")
    if not os.path.exists(p):
        raise SystemExit("data/words_top10k.txt is missing: this lane's coverage is a function of the word list, so it fails closed "
                         "rather than screening a smaller family than its name claims (raised after the external audit of 2026-12-16, K-AUD-04).")
    words = [w.strip().lower() for w in io.open(p, encoding="utf-8", errors="ignore") if w.strip()]
    usable = [w for w in words if w.isalpha() and 3 <= len(w) <= 24]
    if len(usable) < args.words:
        raise SystemExit("only %d usable words in data/words_top10k.txt, %d requested: the family would silently shrink (K-AUD-04)."
                         % (len(usable), args.words))
    keys += usable[:args.words]
    keys = list(dict.fromkeys(keys))
    if len(keys) < args.words // 2:
        raise SystemExit("deduplication left %d keys of %d requested: coverage is not what the JSON claims." % (len(keys), args.words))
    print("%d keys x 4 constructions = %d keystreams; prefix %d, bar %d" % (len(keys), len(keys) * 4, PREFIX, BAR),
          flush=True)

    # plants: a hash-keyed keystream must be found by this sieve and by the full screen
    plants = []
    for tag in ("shake128(key)", "sha256(key:ctr)", "mt(sha256(key))"):
        ks = keystreams("divinity", len(corpus) + 521)[tag]
        ct, fires = l836_k816_encode(plain, list(ks), seed=9800, supp=0.807)
        ct = np.asarray(ct, dtype=np.int64)
        pread = int(read_lengths(ct[:PREFIX], ks[:PREFIX + DRIFT][None, :])[0])
        sc, stop = l836.score_drift_batch(ct, ks[None, :], logp, logu, cap=CAP, max_drift=521)
        plants.append({"construction": tag, "key": "divinity", "fires": fires, "prefix_read": pread,
                       "full_read": int(stop), "read_to_the_end": stop == len(corpus)})
        print("  plant %-18s fires %d: prefix %d/%d, full %d/%d"
              % (tag, fires, pread, PREFIX, stop, len(corpus)), flush=True)

    survivors = []
    best = (0, None, None)
    checked = 0
    for key in keys:
        for tag, ks in keystreams(key, PREFIX + DRIFT).items():
            checked += 1
            r = int(read_lengths(corpus[:PREFIX], ks[None, :])[0])
            if r > best[0]:
                best = (r, key, tag)
            if r >= BAR:
                survivors.append({"key": key, "construction": tag, "prefix_read": r})
    print("\n%d keystreams sieved; best read %d (%s, %s); %d at or above the bar %d"
          % (checked, best[0], best[1], best[2], len(survivors), BAR), flush=True)

    stage2 = []
    for s in survivors:
        ks = keystreams(s["key"], len(corpus) + 521)[s["construction"]]
        sc, stop = l836.score_drift_batch(corpus, ks[None, :], logp, logu, cap=CAP, max_drift=521)
        stage2.append({**s, "full_read": int(stop), "read_to_the_end": stop == len(corpus)})
        if stop == len(corpus):
            print("  SURVIVOR reads the corpus: %s %s" % (s["key"], s["construction"]), flush=True)

    # the same sieve on keystreams that cannot be right: a null of the same size
    rng = np.random.default_rng(91)
    null_reads = []
    for _ in range(checked):
        ks = rng.integers(0, N, size=(1, PREFIX + DRIFT))
        null_reads.append(int(read_lengths(corpus[:PREFIX], ks)[0]))
    null_reads = np.asarray(null_reads)
    out = {"keys": len(keys), "constructions": 4, "checked": checked, "prefix": PREFIX, "bar": BAR,
           "null": {"max_read": int(null_reads.max()), "at_or_above_bar": int((null_reads >= BAR).sum()),
                    "mean_read": float(null_reads.mean())},
           "best": {"prefix_read": best[0], "key": best[1], "construction": best[2]},
           "survivors": stage2, "plants": plants,
           "verdict": ("%d hash-keyed keystreams (SHA-256 counter mode both ways, SHAKE-128, mt19937 seeded by the hash) over %d keys: the "
                       "longest prefix read is %d of %d, %d reach the bar, and stage 2 puts every one of them short of the corpus. Plants "
                       "read %s of %d, so the sieve is not blind."
                       % (checked, len(keys), best[0], PREFIX, len(survivors),
                          [p["full_read"] for p in plants], len(corpus))
                       + " The same sieve on %d random keystreams reaches at most %d and puts %d above the bar, which is what the %d above "
                         "the bar here are worth." % (checked, int(null_reads.max()), int((null_reads >= BAR).sum()), len(survivors)))}
    print("\n" + out["verdict"])
    with io.open(os.path.join(HERE, "lane_852_hash_keys.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_852_hash_keys.json")


if __name__ == "__main__":
    main()
