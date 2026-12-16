"""A running key from a text a solver can find: the sweep tier 3's disclosure actually invites.

Tier 3's brief says the construction is off every published list, hand-plausible for 2013-era Cicada, and "keyed from something a solver could in principle find".
That last clause is the only handle it offers, and this tree has never pulled it: a running key taken from a text - the book itself, the solved pages, the passage the
other tier uses, a public-domain shelf - at an unknown offset. Fifty-five pages of Liber Primus are 12 956 runes of key material sitting in this repository, and the
same is true of the passage tier 1 handed over: if either was used as a pad, the scan below finds it, because it tries every offset and both combine rules.

What is measured: for each candidate key stream and every offset, decode and score with the mixture table; the maximum over offsets is the statistic, calibrated
against random key streams of the same length (so "the best offset of 12 956 is high" is not mistaken for a signal) and against a plant - English enciphered with a
running key from a known text, which the same scan must recover at the true offset.

    python3 analysis/c20_runningkey_scan.py 3
    python3 analysis/c20_runningkey_scan.py 2
"""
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
import pscreen  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402

N = 29
TIER = sys.argv[1] if len(sys.argv) > 1 else "3"
CHUNK = 1500


def load_tier(tier):
    raw = io.open(os.path.join(HERE, "c20", "tier%s.txt" % tier), encoding="utf-8").read()
    return np.asarray([cc.IDX[ch] for ch in raw if ch in cc.IDX], dtype=np.int64)


def qidx(p):
    return p[..., :-3] * N ** 3 + p[..., 1:-2] * N ** 2 + p[..., 2:-1] * N + p[..., 3:]


def scan(ct, key, QLOG, rule="sub"):
    """best score over every offset of `key`, windows built in chunks to keep memory flat"""
    n = len(ct)
    if len(key) < n:
        key = np.resize(key, n * 3)
    wins = np.lib.stride_tricks.sliding_window_view(key, n)
    m = wins.shape[0]
    best = (-99.0, -1)
    for s in range(0, m, CHUNK):
        blk = wins[s:s + CHUNK]
        p = (ct[None, :] - blk) % N if rule == "sub" else (ct[None, :] + blk) % N
        sc = QLOG[qidx(p)].mean(axis=1)
        j = int(np.argmax(sc))
        if float(sc[j]) > best[0]:
            best = (float(sc[j]), s + j)
    return best


def main():
    QLOG = pscreen.mixture()
    ct = load_tier(TIER)
    out = {"tier": TIER, "runes": int(len(ct)), "keys": {}}
    print("tier %s: %d runes; English scores about -11.5 to -11.7 on this table" % (TIER, len(ct)), flush=True)

    canon, _pages = cc.load()
    keys = {
        "LP2 canon (12 956)": np.asarray(canon, dtype=np.int64),
        "tier1 ciphertext": load_tier("1"),
        "tier2 ciphertext": load_tier("2"),
        "tier3 ciphertext": load_tier("3"),
        "wells prose (20k)": l583.runic(os.path.join(HERE, "c20", "wells.txt"), "collapsed")[:20000],
        "kjv (20k)": l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")[:20000],
    }
    # the tier-1 reading is the passage the benchmark itself used, as runes
    t1 = io.open(os.path.join(HERE, "c20", "tier1_read_full_latin.txt"), encoding="utf-8").read()
    keys["tier1 reading"] = np.asarray(l583.runic_text(t1) if hasattr(l583, "runic_text") else
                                       [cc.IDX[c] for c in t1 if c in cc.IDX], dtype=np.int64)

    rng = np.random.default_rng(31)
    for name, key in keys.items():
        if len(key) < len(ct):
            continue
        row = {}
        for rule in ("sub", "add"):
            sc, at = scan(ct, key, QLOG, rule)
            row[rule] = {"score": round(sc, 4), "offset": int(at)}
        out["keys"][name] = row
        print("  %-20s best sub %.4f at %d | best add %.4f at %d"
              % (name, row["sub"]["score"], row["sub"]["offset"], row["add"]["score"], row["add"]["offset"]), flush=True)

    # null: random key streams of the same length as the shortest candidate, same search over offsets
    null = []
    m = min(len(k) for k in keys.values() if len(k) >= len(ct))
    for _ in range(12):
        r = rng.integers(0, N, m)
        null.append(max(scan(ct, r, QLOG, rule)[0] for rule in ("sub", "add")))
    null = np.asarray(null)
    out["null"] = {"mean": round(float(null.mean()), 4), "max": round(float(null.max()), 4), "sd": round(float(null.std()), 4),
                   "key_length": int(m)}
    print("null over 12 random key streams of %d runes: mean %.3f max %.3f sd %.3f" % (m, null.mean(), null.max(), null.std()), flush=True)

    # plant: English with a running key from the canon, recovered at the true offset
    eng = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")[: len(ct)]
    canon_key = keys["LP2 canon (12 956)"]
    shift = 4321                                   # a non-zero offset, so the plant tests the search and not just the decode
    kk = np.resize(canon_key, shift + len(ct))[shift:shift + len(ct)]
    plant_ct = (eng + kk) % N
    psc, pat = scan(plant_ct, canon_key, QLOG, "sub")
    out["plant_expected_offset"] = shift
    out["plant"] = {"score": round(psc, 4), "offset": int(pat), "english": round(float(QLOG[qidx(eng)].mean()), 4)}
    print("plant: English under the canon as a pad is recovered at %.4f (offset %d; English scores %.4f)"
          % (psc, pat, out["plant"]["english"]), flush=True)

    bar = float(null.max()) + 0.3
    hits = [("%s %s" % (name, rule), row[rule]["score"]) for name, row in out["keys"].items() for rule in ("sub", "add")
            if row[rule]["score"] > bar]
    out["bar"] = round(bar, 4)
    out["verdict"] = ("no running key from the six candidate texts reads tier %s: the best is %.4f against a bar of %.4f, with the plant recovered at %.4f and "
                      "English at %.4f" % (TIER, max(row[rule]["score"] for row in out["keys"].values() for rule in ("sub", "add")), bar, psc,
                                           out["plant"]["english"])
                      if not hits else "flagged for a full read and a commitment check: %s" % hits)
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "c20_runningkey_tier%s.json" % TIER), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_runningkey_tier%s.json" % TIER)


if __name__ == "__main__":
    main()
