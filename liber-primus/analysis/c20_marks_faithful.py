"""Are tier 1's printed marks the plaintext's words? Direct test, with the offset searched.

A16-02 concluded that the mock book's word marks are not a reliable channel, on the evidence that word-length fingerprints find tier 1's passage in the Wells shelf
only at a 16-word run against a null of 8.2. That has an innocent alternative - the shelf may not contain the passage - and tier 1 is the one tier whose plaintext is
in this tree, so the question can be settled by computation instead of argument.

The direct test needs no key: cut the recovered reading at the printed word lengths (F runes subtracted, since interrupters are not plaintext) and ask what fraction of
the pieces are dictionary words. The first version of this file did exactly that and came out flat, but its arithmetic showed why: the corrected lengths sum to 1 810
runes and the reading is 1 859, a 49-rune mismatch that scrambles every cut after the first drift. So the offset is searched here - for every shift from -80 to 80,
cut the reading at the marks' lengths and score it - and the null is the same search with the same lengths shuffled, at the same shift, so the comparison is fair.

Decision rule, stated before the numbers: faithful means a shift where the dictionary fraction is far above the shuffled null at that shift (z > 5). Flat means the
marks carry something other than the plaintext's words.

    python3 analysis/c20_marks_faithful.py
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

DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
SEPS = set("-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^")


def eng_to_idx(word):
    t, i, out = word.upper(), 0, []
    while i < len(t):
        if t[i:i + 2] in DIG:
            out.append(DIG[t[i:i + 2]])
            i += 2
        elif t[i] in LET:
            out.append(LET[t[i]])
            i += 1
        else:
            i += 1
    return out


def dictionary():
    by_len = {}
    for name in ("words_top10k.txt", "words_english.txt"):
        p = os.path.join(ROOT, "data", name)
        if not os.path.exists(p):
            continue
        for line in io.open(p, encoding="utf-8", errors="ignore"):
            w = line.strip()
            if not w.isalpha() or len(w) > 18:
                continue
            r = tuple(eng_to_idx(w))
            if r:
                by_len.setdefault(len(r), set()).add(r)
    return by_len


def printed_words(path):
    raw = io.open(path, encoding="utf-8").read()
    words, cur = [], []
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        elif ch in SEPS:
            if cur:
                words.append(cur)
                cur = []
    if cur:
        words.append(cur)
    return words


def cut_fraction(reading, cuts, by_len, off=0):
    i, hit, total = off, 0, 0
    for L in cuts:
        if i + L > len(reading):
            break
        piece = tuple(reading[i:i + L])
        total += 1
        s = by_len.get(L)
        if s and piece in s:
            hit += 1
        i += L
    return (hit / total if total else 0.0), total


def main():
    words = printed_words(os.path.join(HERE, "c20", "tier1.txt"))
    f_count = int(sum(1 for w in words for r in w if r == 0))
    lengths = [len(w) - sum(1 for r in w if r == 0) for w in words]
    lengths = [n for n in lengths if n > 0]

    latin = io.open(os.path.join(HERE, "c20", "tier1_read_full_latin.txt"), encoding="utf-8").read()
    toks = latin.split()
    reading = []
    if len(toks) > 5:
        for w in toks:
            reading += eng_to_idx(w)
    else:
        reading = eng_to_idx(latin)

    by_len = dictionary()
    out = {"printed_words": len(words), "f_runes": f_count, "corrected_words": len(lengths),
           "reading_runes": len(reading), "sum_corrected": int(sum(lengths)), "offsets": {}}
    print("printed %d words, %d F runes inside; corrected lengths sum to %d; reading %d runes (mismatch %+d)"
          % (len(words), f_count, sum(lengths), len(reading), len(reading) - sum(lengths)), flush=True)

    rng = np.random.default_rng(90)
    best = {"frac": -1.0}
    for off in range(-80, 81):
        frac, total = cut_fraction(reading, lengths, by_len, off)
        if total >= 200 and frac > best["frac"]:
            best = {"frac": round(float(frac), 3), "offset": off, "pieces": total}
    # null at the winning offset: the same lengths shuffled, 200 draws
    null = []
    for _ in range(200):
        cuts = list(rng.permutation(lengths))
        f, t = cut_fraction(reading, cuts, by_len, best.get("offset", 0))
        null.append(f)
    null = np.asarray(null)
    z = (best["frac"] - null.mean()) / max(null.std(), 1e-9)
    out["best"] = best
    out["null_at_offset"] = {"mean": round(float(null.mean()), 3), "max": round(float(null.max()), 3),
                             "sd": round(float(null.std()), 3)}
    out["z"] = round(float(z), 2)
    print("best offset %+d: %.1f per cent of %d pieces are dictionary words; shuffled null at that offset %.1f per cent (max %.1f, sd %.3f) -> z %+.1f"
          % (best.get("offset", 0), 100 * best["frac"], best.get("pieces", 0), 100 * null.mean(), 100 * null.max(), null.std(), z), flush=True)

    if z > 5:
        verdict = ("the marks ARE the plaintext's words, at an offset of %+d: %.1f per cent dictionary pieces against %.1f per cent for the same lengths shuffled, "
                   "so A16-02's negative is about the shelf and not about the marks - the passage is simply not in the three texts this tree holds"
                   % (best["offset"], 100 * best["frac"], 100 * null.mean()))
    else:
        verdict = ("the marks are NOT the plaintext's words: the best of 161 offsets reaches %.1f per cent dictionary pieces against %.1f per cent for the same "
                   "lengths shuffled at that offset (z %+.1f), so A16-02 stands on its own evidence and the offset mismatch is not the explanation"
                   % (100 * best["frac"], 100 * null.mean(), z))
    out["verdict"] = verdict
    print("\nverdict: %s" % verdict)
    with io.open(os.path.join(HERE, "c20_marks_faithful.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_faithful.json")


if __name__ == "__main__":
    main()
