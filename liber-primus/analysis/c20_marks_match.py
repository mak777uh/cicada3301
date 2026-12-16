"""Find the source text by its word-length fingerprint, key-free.

The mock book's rune stream looks like a pad, so nothing in it can be read directly. Its *marks* are a different channel: word marks are printed, so the number of
runes between two marks is the length of a plaintext word in runes, plus whatever the construction did to it. That sequence of 600 numbers is a fingerprint of the
source passage, and it does not depend on the key at all - which is why it is worth trying before any cryptanalysis.

Tier 1 is the control, because its plaintext is known here (a Wells passage, recovered and committed as `tier1_read_full_latin.txt`). If the fingerprint method
finds tier 1's passage in the candidate shelf with a decisive longest common substring, the same method applied to tier 2 says something real either way: a hit is
the source, and a flat result across the whole shelf is a measurement that the marks do not carry the plaintext's words.

Method: word lengths as characters (length 1..25 -> 'a'..'y'), the tier's printed lengths as a pattern, the candidate shelf as a string; report the longest
substring of the pattern that occurs in the shelf, and calibrate it against random windows of the same length taken from the same pattern. Lengths are exact
integers, so a match of 20 consecutive words is not a coincidence.

    python3 analysis/c20_marks_match.py
"""
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
SEPS = set("-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^")
WORD = re.compile(r"[A-Za-z]+")
ALPHA = "abcdefghijklmnopqrstuvwxy"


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


def printed_lengths(tier):
    raw = io.open(os.path.join(HERE, "c20", "tier%s.txt" % tier), encoding="utf-8").read()
    words, cur = [], []
    for ch in raw:
        if ch in cc.IDX:
            cur.append(ch)
        elif ch in SEPS:
            if cur:
                words.append(len(cur))
                cur = []
    if cur:
        words.append(len(cur))
    return np.asarray(words, dtype=np.int64)


def text_lengths(path):
    txt = io.open(path, encoding="utf-8", errors="ignore").read()
    lens = [len(eng_to_idx(w)) for w in WORD.findall(txt)]
    lens = [n for n in lens if 1 <= n <= len(ALPHA)]
    return "".join(ALPHA[n - 1] for n in lens)


def longest_common(pattern, shelf, floor=8):
    """Longest substring of `pattern` found verbatim in `shelf`, by descending window length."""
    for k in range(len(pattern), floor - 1, -1):
        for i in range(0, len(pattern) - k + 1):
            if shelf.find(pattern[i:i + k]) >= 0:
                return k, i
    return 0, -1


def main():
    rng = np.random.default_rng(20)
    shelf_paths = {
        "wells.txt": os.path.join(HERE, "c20", "wells.txt"),
        "kjv": os.path.join(os.path.dirname(HERE), "data", "kjv.txt"),
        "wells_time_machine": os.path.join(os.path.dirname(HERE), "data", "wells_time_machine.txt"),
        "words_english": os.path.join(os.path.dirname(HERE), "data", "words_english.txt"),
    }
    shelves = {}
    for name, path in shelf_paths.items():
        if os.path.exists(path):
            shelves[name] = text_lengths(path)
            print("shelf %-20s %d words" % (name, len(shelves[name])), flush=True)

    out = {}
    for tier in ("1", "2", "3"):
        lens = printed_lengths(tier)
        pattern = "".join(ALPHA[min(n, len(ALPHA)) - 1] for n in lens)
        out["tier%s" % tier] = {"words": int(len(lens)), "mean": round(float(lens.mean()), 3), "shelves": {}}
        print("tier %s: %d printed words, mean %.2f" % (tier, len(lens), lens.mean()), flush=True)
        for name, shelf in shelves.items():
            k, at = longest_common(pattern, shelf)
            # null: the same search on random windows of the same length
            null = []
            for _ in range(30):
                w = int(rng.integers(0, max(1, len(pattern) - 20)))
                kk, _ = longest_common(pattern[w:w + 20], shelf, floor=4)
                null.append(kk)
            nm = float(np.mean(null)) if null else 0.0
            out["tier%s" % tier]["shelves"][name] = {"longest_match": int(k), "at": int(at),
                                                     "null_window20_mean": round(nm, 2)}
            print("   %-20s longest common run %d words at %d (20-word windows average %.2f)"
                  % (name, k, at, nm), flush=True)
    with io.open(os.path.join(HERE, "c20_marks_match.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_match.json")


if __name__ == "__main__":
    main()
