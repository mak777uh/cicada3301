"""The register test with the book's own author: does Emerson's prose match LP2's slots where the KJV did not?

K-INST-408 corrected the reference from the KJV (3.73 runes a word, 2.51 per cent one-rune) to prose like Wells' (4.03, 6.51) and left one anomaly standing: LP2's
slots are 3.91 and **9.6 per cent** one-rune. The ledger's own record says this book is written in the register of Emerson - the solved pages read like *Self-Reliance*
- so the right reference has been missing from this tree all along, and it is now here: Project Gutenberg's *Essays, First Series*, fetched today into
`data/sources/emerson-essays-first-series.txt`.

So this compares LP2's 3 316 slots against four references transliterated through the same alphabet: the KJV, Wells, Emerson's whole volume, and the Self-Reliance
essay alone. The question is narrow and it is the one K-INST-408 left open: does the one-rune share that no ordinary prose explains turn out to be exactly what this
author's first-person prose gives?

    python3 analysis/lane_892_register.py
"""
import io
import json
import os
import re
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
WORD = re.compile(r"[A-Za-z]+")
HI = 12


def eng_len(word):
    t, i, n = word.upper(), 0, 0
    while i < len(t):
        if t[i:i + 2] in DIG:
            n += 1
            i += 2
        elif t[i] in LET:
            n += 1
            i += 1
        else:
            i += 1
    return n


def lengths_of(text):
    lens = np.asarray([eng_len(w) for w in WORD.findall(text)])
    return lens[(lens >= 1) & (lens <= HI)]


def lp2_slots():
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    out, cur, used = [], [], 0
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        else:
            if cur:
                if used + len(cur) > cc.CANON_RUNES:
                    break
                out.append(len(cur))
                used += len(cur)
                cur = []
    if cur and used + len(cur) <= cc.CANON_RUNES:
        out.append(len(cur))
    return np.asarray(out, dtype=np.int64)


def chi2(obs_lens, ref):
    obs = np.bincount(np.minimum(obs_lens, HI), minlength=HI + 1)[1:HI + 1].astype(float)
    p = np.bincount(np.minimum(ref, HI), minlength=HI + 1)[1:HI + 1].astype(float)
    exp = p / p.sum() * obs.sum()
    keep = exp > 5
    o, e = obs[keep], exp[keep]
    df = int(keep.sum()) - 1
    c = float(((o - e) ** 2 / e).sum())
    return round(c, 1), df, round(float((c - df) / np.sqrt(2 * max(df, 1))), 1)


def main():
    slots = lp2_slots()
    em_path = os.path.join(ROOT, "data", "sources", "emerson-essays-first-series.txt")
    em = io.open(em_path, encoding="utf-8", errors="ignore").read()
    # Self-Reliance alone: from its heading to the next all-caps essay heading
    i = em.upper().find("SELF-RELIANCE")
    j = em.upper().find("COMPENSATION", i + 20) if i >= 0 else -1
    sr = em[i:j] if (i >= 0 and j > i) else em

    def splits(text):
        """the same text when an apostrophe separates words, which is what a rune transcription that marks apostrophes would give"""
        out = []
        for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)*", text):
            w = m.group(0)
            for part in w.split("'"):
                if part:
                    L = eng_len(part)
                    if 1 <= L <= HI:
                        out.append(L)
        return np.asarray(out, dtype=np.int64)

    wells_txt = io.open(os.path.join(HERE, "c20", "wells.txt"), encoding="utf-8", errors="ignore").read()
    refs = {
        "kjv": lengths_of(io.open(os.path.join(ROOT, "data", "kjv.txt"), encoding="utf-8", errors="ignore").read()),
        "wells": lengths_of(io.open(os.path.join(HERE, "c20", "wells.txt"), encoding="utf-8", errors="ignore").read()),
        "emerson_essays": lengths_of(em),
        "wells_split_at_apostrophe": splits(wells_txt),
        "emerson_split_at_apostrophe": splits(em),
        "self_reliance": lengths_of(sr),
    }
    out = {"slots": int(len(slots)), "slot_mean": round(float(slots.mean()), 3),
           "slot_one_pct": round(100 * float((slots == 1).mean()), 2), "references": {}}
    print("LP2: %d slots, mean %.2f, one-rune %.2f per cent" % (len(slots), slots.mean(), 100 * (slots == 1).mean()), flush=True)
    for name, r in refs.items():
        c, df, z = chi2(slots, r)
        out["references"][name] = {"words": int(len(r)), "mean": round(float(r.mean()), 3),
                                   "one_pct": round(100 * float((r == 1).mean()), 2), "chi2": c, "df": df, "z": z}
        print("  %-15s %7d words, mean %.2f, one-rune %.2f per cent -> chi2 %.1f on %d df (z %+.1f)"
              % (name, len(r), r.mean(), 100 * (r == 1).mean(), c, df, z), flush=True)

    best = min(out["references"], key=lambda k: out["references"][k]["z"])
    out["best_reference"] = best
    out["verdict"] = ("the register is the author's: against %s the slots give chi-square %.1f on %d df (z %+.1f), with %.2f per cent one-rune slots against %.2f - so "
                      "K-INST-408's residual anomaly is explained by the reference this tree was missing, not by the plaintext"
                      % (best, out["references"][best]["chi2"], out["references"][best]["df"], out["references"][best]["z"],
                         out["slot_one_pct"], out["references"][best]["one_pct"])
                      if out["references"][best]["z"] < abs(out["references"]["wells"]["z"]) and abs(out["references"][best]["z"]) < 5 else
                      "even %s does not explain the slots (z %+.1f against Wells' %+.1f), so the one-rune excess is a property of the plaintext rather than of the register"
                      % (best, out["references"][best]["z"], out["references"]["wells"]["z"]))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_892_register.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_892_register.json")


if __name__ == "__main__":
    main()
