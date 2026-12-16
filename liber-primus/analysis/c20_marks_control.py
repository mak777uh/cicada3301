"""Tier 2's marks as evidence: are the printed word marks the plaintext's words?

Tier 1 is the control, because its plaintext is known here: a reading was recovered and committed as `tier1_read_full_latin.txt`. If the printed marks of tier 1
line up with English words, then the same parse can be applied to tier 2 and the mark structure becomes evidence about the construction - deletions would shift
and merge words, insertions would split them. If tier 1's marks do *not* look like English words, the parse is wrong and no conclusion about tier 2 can be drawn
from marks at all, which is itself worth knowing before a search is aimed at them.

    python3 analysis/c20_marks_control.py
"""
import collections
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
SEPS = "-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^"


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


def printed_words(path):
    raw = io.open(path, encoding="utf-8").read()
    words, cur = [], []
    for ch in raw:
        if ch in cc.IDX:
            cur.append(ch)
        elif ch in SEPS:
            if cur:
                words.append("".join(cur))
                cur = []
    if cur:
        words.append("".join(cur))
    return words


def stats(lens, tag):
    lens = np.asarray(lens)
    return {"tag": tag, "words": int(len(lens)), "mean": round(float(lens.mean()), 3),
            "one_pct": round(100.0 * float((lens == 1).mean()), 2),
            "two_pct": round(100.0 * float((lens == 2).mean()), 2),
            "three_pct": round(100.0 * float((lens == 3).mean()), 2),
            "ge8_pct": round(100.0 * float((lens >= 8).mean()), 2)}


def main():
    out = {}
    # control: tier 1, whose English reading we hold
    t1 = printed_words(os.path.join(HERE, "c20", "tier1.txt"))
    latin = io.open(os.path.join(HERE, "c20", "tier1_read_full_latin.txt"), encoding="utf-8").read().split()
    true1 = [len(eng_to_idx(w)) for w in latin if w.isalpha()]
    true1 = [n for n in true1 if n]
    out["tier1_printed"] = stats([len(w) for w in t1], "tier1 printed marks")
    out["tier1_true_read"] = stats(true1, "tier1 recovered plaintext, word by word")
    out["tier1_runes_printed"] = int(sum(len(w) for w in t1))
    out["tier1_runes_true"] = int(sum(true1))
    print("tier 1 printed: %d words, mean %.2f, one-rune %.1f per cent, runes %d"
          % (out["tier1_printed"]["words"], out["tier1_printed"]["mean"], out["tier1_printed"]["one_pct"], out["tier1_runes_printed"]))
    print("tier 1 reading: %d words, mean %.2f, one-rune %.1f per cent, runes %d"
          % (out["tier1_true_read"]["words"], out["tier1_true_read"]["mean"], out["tier1_true_read"]["one_pct"], out["tier1_runes_true"]))

    for tier in ("2", "3"):
        pw = printed_words(os.path.join(HERE, "c20", "tier%s.txt" % tier))
        out["tier%s_printed" % tier] = stats([len(w) for w in pw], "tier%s printed marks" % tier)
        out["tier%s_runes" % tier] = int(sum(len(w) for w in pw))
        print("tier %s printed: %d words, mean %.2f, one-rune %.1f per cent, two %.1f, runes %d"
              % (tier, len(pw), out["tier%s_printed" % tier]["mean"], out["tier%s_printed" % tier]["one_pct"],
                 out["tier%s_printed" % tier]["two_pct"], out["tier%s_runes" % tier]))

    # the control's verdict, in one number: how far the printed marks are from the reading's own words
    d1 = out["tier1_printed"]["words"] - out["tier1_true_read"]["words"]
    out["tier1_word_count_gap"] = int(d1)
    out["tier1_rune_gap"] = int(out["tier1_runes_printed"] - out["tier1_runes_true"])
    print("control: printed marks are %+d words and %+d runes against the recovered reading"
          % (d1, out["tier1_rune_gap"]))
    with io.open(os.path.join(HERE, "c20_marks_control.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_control.json")


if __name__ == "__main__":
    main()
