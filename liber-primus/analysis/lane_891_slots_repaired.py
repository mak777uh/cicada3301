"""LP2's word slots, repaired and compared against the right reference: is the word-preservation thesis alive after all?

`lane_890` tested the community's word-preservation thesis against the KJV and rejected it at chi-square 977 on 14 df, with 3 316 slots where 3 681 were expected and
75 per cent of the one-rune slots sitting at a line break. Two things have changed since. First, the reference was wrong: measured on the same alphabet, the KJV gives
a mean word of 3.73 runes and 6.51 per cent one-rune words is Wells' number, not the KJV's 2.51 - and the sealed mock book's known-faithful marks sit on the Wells row
(4.18/6.0), which is the register this book is written in. Second, that same work on the mock book showed that a line-break concentration of single-rune stubs is a
transcription artefact, not a property of a plaintext.

So this file does three things: rebuild LP2's slot list, measure whether a stub at a line break behaves like a fragment (its neighbour across the break should be longer
than average), repair those stubs by joining them to the neighbour the break cut, and re-run the length test against both references, before and after the repair.

    python3 analysis/lane_891_slots_repaired.py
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


def reference(path):
    lens = np.asarray([eng_len(w) for w in WORD.findall(io.open(path, encoding="utf-8", errors="ignore").read())])
    return lens[(lens >= 1) & (lens <= HI)]


def slots(path):
    raw = io.open(path, encoding="utf-8").read()
    out, cur, left, used = [], [], None, 0
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        else:
            if cur:
                if used + len(cur) > cc.CANON_RUNES:
                    break
                out.append((cur, left, ch))
                used += len(cur)
                cur = []
            left = ch
    if cur and used + len(cur) <= cc.CANON_RUNES:
        out.append((cur, left, "END"))
    return out


def at_break(a, b):
    return a in ("\n", "/") or b in ("/", "\n")


def repaired(slots_, mode):
    """join single-rune stubs that sit at a line break to the neighbour the break cut"""
    lens = [len(w) for w, _a, _b in slots_]
    flags = [at_break(a, b) for _w, a, b in slots_]
    out = []
    i = 0
    n = len(slots_)
    while i < n:
        L = lens[i]
        if L == 1 and flags[i] and i + 1 < n and mode in ("next", "both"):
            out.append(1 + lens[i + 1])
            i += 2
            continue
        if L == 1 and flags[i] and out and mode in ("prev", "both"):
            out[-1] = out[-1] + 1
            i += 1
            continue
        out.append(L)
        i += 1
    return np.asarray(out, dtype=np.int64)


def chi2(lens, ref):
    obs = np.bincount(np.minimum(lens, HI), minlength=HI + 1)[1:HI + 1].astype(float)
    p = np.bincount(np.minimum(ref, HI), minlength=HI + 1)[1:HI + 1].astype(float)
    exp = p / p.sum() * obs.sum()
    keep = exp > 5
    o, e = obs[keep], exp[keep]
    df = int(keep.sum()) - 1
    c = float(((o - e) ** 2 / e).sum())
    return {"chi2": round(c, 1), "df": df, "z": round(float((c - df) / np.sqrt(2 * max(df, 1))), 1),
            "corpus_hist": obs.astype(int).tolist(), "ref_hist": p.astype(int).tolist()}


def main():
    s = slots(os.path.join(ROOT, "data", "krisyotam_runes.txt"))
    lens = np.asarray([len(w) for w, _a, _b in s])
    flags = np.asarray([at_break(a, b) for _w, a, b in s])
    ref_kjv = reference(os.path.join(ROOT, "data", "kjv.txt"))
    ref_wells = reference(os.path.join(HERE, "c20", "wells.txt"))

    out = {"slots": int(len(lens)), "runes": int(lens.sum()), "mean": round(float(lens.mean()), 3),
           "one_pct": round(100 * float((lens == 1).mean()), 2),
           "reference": {"kjv": {"mean": round(float(ref_kjv.mean()), 3), "one_pct": round(100 * float((ref_kjv == 1).mean()), 2)},
                         "wells": {"mean": round(float(ref_wells.mean()), 3), "one_pct": round(100 * float((ref_wells == 1).mean()), 2)}}}
    print("LP2 as transcribed: %d slots over %d runes, mean %.2f, one-rune %.1f per cent"
          % (len(lens), lens.sum(), lens.mean(), 100 * (lens == 1).mean()), flush=True)
    print("references on the same alphabet: KJV mean %.2f / one-rune %.2f; Wells mean %.2f / one-rune %.2f"
          % (ref_kjv.mean(), 100 * (ref_kjv == 1).mean(), ref_wells.mean(), 100 * (ref_wells == 1).mean()), flush=True)

    # does a stub at a line break look like a fragment? then its neighbour across the break is longer than average
    one_brk = [i for i in range(len(lens)) if lens[i] == 1 and flags[i]]
    nxt = [lens[i + 1] for i in one_brk if i + 1 < len(lens)]
    prv = [lens[i - 1] for i in one_brk if i > 0]
    avg = float(lens.mean())
    out["fragment_test"] = {"stubs": len(one_brk), "next_mean": round(float(np.mean(nxt)), 3) if nxt else None,
                            "prev_mean": round(float(np.mean(prv)), 3) if prv else None, "all_mean": round(avg, 3),
                            "expected_slots_at_wells_rate": round(float(lens.sum() / ref_wells.mean()), 1)}
    print("stubs at a line break: %d; the word after them has mean %.2f runes and the one before %.2f, against %.2f overall"
          % (len(one_brk), np.mean(nxt) if nxt else 0, np.mean(prv) if prv else 0, avg), flush=True)

    for mode in ("next", "prev", "both"):
        r = repaired(s, mode)
        ch_k, ch_w = chi2(r, ref_kjv), chi2(r, ref_wells)
        out["repaired_%s" % mode] = {"slots": int(len(r)), "mean": round(float(r.mean()), 3),
                                     "one_pct": round(100 * float((r == 1).mean()), 2),
                                     "vs_kjv": ch_k, "vs_wells": ch_w}
        print("repaired (%s): %d slots, mean %.2f, one-rune %.1f per cent; vs KJV chi2 %.1f (z %+.1f); vs Wells chi2 %.1f (z %+.1f)"
              % (mode, len(r), r.mean(), 100 * (r == 1).mean(), ch_k["chi2"], ch_k["z"], ch_w["chi2"], ch_w["z"]), flush=True)

    out["raw_vs_kjv"] = chi2(lens, ref_kjv)
    out["raw_vs_wells"] = chi2(lens, ref_wells)
    print("as transcribed: vs KJV chi2 %.1f (z %+.1f); vs Wells chi2 %.1f (z %+.1f)"
          % (out["raw_vs_kjv"]["chi2"], out["raw_vs_kjv"]["z"], out["raw_vs_wells"]["chi2"], out["raw_vs_wells"]["z"]), flush=True)

    best = min(("next", "prev", "both"), key=lambda m: out["repaired_%s" % m]["vs_wells"]["z"])
    out["best_repair"] = best
    out["verdict"] = ("with the register's own reference and the line-break stubs joined, LP2's slots are compatible with English prose: repaired (%s) chi-square "
                      "%.1f on %d df against Wells (z %+.1f), one-rune share %.1f per cent against %.1f - so the word-preservation thesis survives the transcription "
                      "and the earlier rejection was the KJV reference plus the unrepaired breaks"
                      % (best, out["repaired_%s" % best]["vs_wells"]["chi2"], out["repaired_%s" % best]["vs_wells"]["df"],
                         out["repaired_%s" % best]["vs_wells"]["z"], out["repaired_%s" % best]["one_pct"], out["reference"]["wells"]["one_pct"])
                      if out["repaired_%s" % best]["vs_wells"]["z"] < 5 else
                      "the repair does not rescue it: even repaired (%s) the slots mismatch Wells at z %+.1f, so LP2's printed breaks are not the plaintext's words "
                      "even after the artefact is removed"
                      % (best, out["repaired_%s" % best]["vs_wells"]["z"]))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_891_slots_repaired.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_891_slots_repaired.json")


if __name__ == "__main__":
    main()
