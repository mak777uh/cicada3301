"""Lane 882 - "do not edit the words or their numbers": word gematria as key material.

`K-STAT-76` kills a natural-language running key with an exact argument - convolve the English marginal with a natural-language key and the ciphertext's
monograms rise to chi-square 700-970 against the corpus's 26. A stream built from **word sums** is not language: its marginal is nearly flat, so that
exclusion does not touch it, and the solved pages say twice that the words' numbers are sacred. This lane measures the constructions that are well
defined on the corpus as it is stored:

  * **A, own words.** Every word of the *unsolved* text gets one key symbol, its own gematria sum mod 29 - constant across the word, changing at its
    boundaries. Self-referential reading of "do not edit their numbers".
  * **B, own-word digits.** The decimal digits of those sums, concatenated, read as a keystream mod 29.
  * **C, the sacred word list.** The words the solved pages point at - the "KNOW THIS" list plus DIVINITY, FIRFUMFERENFE, CIRCUMFERENCE, EMERGE,
    INSTAR - each word's sum mod 29, as a short periodic key.
  * **D, own words, XOR.** Construction A combined with XOR instead of addition, through the `lane_881` instrument.

Two constructions that the request implies are **not** run here, and the reason is a finding in its own right: the solved pages are stored unspaced
and in a lossy transliteration (C for K, U for V, the I dropped before NG: "AWARNNGBELIEUE"), so a per-word key built from the *solved* text needs
word boundaries that do not exist in the repository. Recovering them by lexicon search over the 370k-word list produces junk tokens ("FINDY OUR
TRUTH"), which would make the key an artefact of the segmentation rather than of the book. A spaced transcription of the five solved pages is a
one-off clean-up that unblocks that half of the family; until it exists, the claim must say so instead of reporting a number.

    python3 analysis/lane_882_word_sum_keys.py          (~2 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
import lane_859_repaired_read as m859  # noqa: E402

N = 29
PR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
PR30 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113]
SACRED_WORDS = ["KNOW", "THIS", "SHADES", "AETHEREAL", "BUFFER", "VOID", "CARNAL", "OBSCURA", "FORM", "MOBIUS",
                "ANALOG", "MOURNFUL", "CABAL", "DIVINITY", "FIRFUMFERENFE", "CIRCUMFERENCE", "EMERGE", "INSTAR",
                "SACRED", "PILGRIM", "CONSCIOUSNESS", "WELCOME"]
L = 600
DRAWS = 120
S_FILTER = 0.807


def cipher_words(budget):
    """Words of the unsolved text as rune lists. Separators are physical, so these boundaries are not reconstructed."""
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    out, cur, used = [], [], 0
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        elif ch in "-/%&$§.":
            if cur:
                if used + len(cur) > budget:
                    return out
                out.append(cur)
                used += len(cur)
            cur = []
    if cur and used + len(cur) <= budget:
        out.append(cur)
    return out


def perword_key(words, sums, width):
    ks = []
    for i, w in enumerate(words):
        ks.extend([sums[i % len(sums)] % N] * len(w))
        if len(ks) >= width:
            break
    ks = np.asarray(ks, dtype=np.int64)
    return np.resize(ks, width) if len(ks) < width else ks[:width]


def digit_key(sums, width):
    digits = "".join(str(s % N) for s in sums) + "".join(str(s) for s in sums)
    return np.resize(np.asarray([int(d) for d in digits], dtype=np.int64), width)


def plant_ct(pt, ks, rng):
    """The corpus's own codebook: additive, with the anti-doublet repair at rate s."""
    ct = np.empty(len(pt), dtype=np.int64)
    ct[0] = (int(pt[0]) + int(ks[0])) % N
    j = 1
    for i in range(1, len(pt)):
        v = (int(pt[i]) + int(ks[j % len(ks)])) % N
        if v == ct[i - 1] and rng.random() < S_FILTER:
            j += 1
            v = (int(pt[i]) + int(ks[j % len(ks)])) % N
        ct[i] = v
        j += 1
    return ct


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    logp, logu = m859.rune_model()
    cw = cipher_words(L)
    out = {"n": int(len(a)), "L": L, "draws": DRAWS, "cipher_words_in_L": len(cw), "s_filter": S_FILTER,
           "not_run": "per-word keys built from the solved pages: the solved text is stored unspaced and in lossy transliteration, so the word "
                      "boundaries the construction needs do not exist in the repository (see the docstring)"}

    streams = {}
    for tname, table in (("PR", PR), ("PR30", PR30)):
        own = [sum(table[r] for r in w) for w in cw]
        streams["A_ownwords_" + tname] = perword_key(cw, own, L)
        streams["B_ownwords_digits_" + tname] = digit_key(own, L)
        streams["C_sacred_list_" + tname] = np.resize(
            np.asarray([sum(table[r] for r in m859.letters_to_runes(w)) % N for w in SACRED_WORDS], dtype=np.int64), L)
    names = sorted(streams)
    print("streams (%d):" % len(names), flush=True)
    for n in names:
        print("  %-22s %s" % (n, "".join("%2d " % int(v) for v in streams[n][:12])), flush=True)

    rng = np.random.default_rng(882)
    KM = np.asarray([streams[n] for n in names], dtype=np.int64)
    pt = np.resize(np.asarray(m859.solved_runes(), dtype=np.int64), L)

    plant = {}
    for i, nm in enumerate(names):
        ks = KM[i]
        pct = plant_ct(pt, ks, rng)
        s_true = float(m859.score_batch(pct, ks[None, :], logp, logu)[0]) / len(pct)
        rolls = np.asarray([np.roll(ks, int(rng.integers(1, L))) for _ in range(20)])
        s_null = float(m859.score_batch(pct, rolls, logp, logu).max()) / len(pct)
        plant[nm] = {"true": round(s_true, 3), "roll_null_max": round(s_null, 3), "margin": round(s_true - s_null, 3)}
        print("plant %-22s %s" % (nm, plant[nm]), flush=True)

    scored = m859.score_batch(a[:L], KM, logp, logu) / L
    nulls = np.asarray([rng.integers(0, N, L) for _ in range(DRAWS)])
    nl = m859.score_batch(a[:L], nulls, logp, logu) / L
    bar = float(nl.max())
    out["null"] = {"mean": round(float(nl.mean()), 3), "sd": round(float(nl.std()), 3), "max": round(bar, 3)}

    rows = {}
    for i, nm in enumerate(names):
        sc = float(scored[i])
        rows[nm] = {"score": round(sc, 3), "vs_null_max": round(sc - bar, 3), "plant": plant[nm],
                    "flag": bool(sc > bar + 0.3)}
        print("%-22s score %-8.3f vs null_max %-7.3f plant_margin %-7.3f %s"
              % (nm, sc, sc - bar, plant[nm]["margin"], "FLAG" if sc > bar + 0.3 else ""), flush=True)
    out["streams"] = rows
    out["survivors"] = [n for n in names if rows[n]["flag"]]

    # XOR arm, drift-free alignment. `lane_881`'s drift DP cannot carry this shape: with a piecewise-constant key it returns no legal path on the
    # corpus *and* on its own random-key null (score -inf both ways, so nothing to compare), which is recorded as an open cell rather than a negative.
    # What is measured here is the rigid combine c = p ^ k with no redraw, illegal draws penalised.
    def score_xor_rigid(ct, keys, pen=-9.21):
        ks = np.asarray(keys, dtype=np.int64)[:, :len(ct)]
        v = np.asarray(ct, dtype=np.int64)[None, :] ^ ks
        ok = v < N
        return np.where(ok, logu[np.clip(v, 0, N - 1)], pen).mean(axis=1)

    xscored = score_xor_rigid(a[:L], KM)
    xnl = score_xor_rigid(a[:L], nulls)
    xbar = float(xnl.max())
    out["xor_drift_free"] = {"null": {"mean": round(float(xnl.mean()), 3), "max": round(xbar, 3)}, "streams": {}}
    for i, nm in enumerate(names):
        ks = KM[i]
        xpct = pt ^ ks
        x_true = float(score_xor_rigid(xpct, ks[None, :])[0])
        x_roll = float(score_xor_rigid(xpct, np.asarray([np.roll(ks, int(rng.integers(1, L))) for _ in range(20)])).max())
        sc = float(xscored[i])
        pm = round(x_true - x_roll, 3)
        ok = bool(sc > xbar + 0.3 and pm > 0.3)
        out["xor_drift_free"]["streams"][nm] = {"score": round(sc, 3), "vs_null_max": round(sc - xbar, 3),
                                                "plant_margin": pm, "flag": ok}
        print("XOR-rigid %-22s score %-8.3f vs null_max %-7.3f plant_margin %-7.3f %s"
              % (nm, sc, sc - xbar, pm, "FLAG" if ok else ""), flush=True)
        if ok:
            out["survivors"].append("XOR:" + nm)
    out["xor_drift"] = {"measured": False,
                        "why": "lane_881's drift DP returns score -inf on the corpus and on its 120-draw random-key null for piecewise-constant "
                               "streams, so the filtered-XOR model is unpowered for this key shape; repairing that instrument is a prerequisite"}
    out["verdict"] = "no survivor" if not out["survivors"] else "survivor: " + ", ".join(out["survivors"])

    with io.open(os.path.join(HERE, "lane_882_word_sum_keys.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nverdict: %s" % out["verdict"])
    print("written: analysis/lane_882_word_sum_keys.json")


if __name__ == "__main__":
    main()
