"""Where the short words sit: mark structure of the three sealed tiers, side by side.

Tier 2's marks are short-word heavy (mean 3.15 runes, 12.1 per cent one-rune) where tiers 1 and 3 match English prose. This asks the LP2 question of them: is the
excess of short words a property of the plaintext, or an artefact of where the transcriber puts line breaks? On LP2 the answer was the second - 75 per cent of its
one-rune slots sit at a line break against 30 per cent of slots overall (K-INST-407) - so the same measurement is run on the sealed tiers, where a plaintext's word
structure is otherwise unknown.

Also measured: how many marks sit next to a sentence mark rather than a word mark, and the rune identity of the one-rune words, which under a uniform keystream should
be uniform even when the plaintext's are not.

    python3 analysis/c20_marks_layout.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

SEPS = set("-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^")


def words_with_bounds(tier):
    raw = io.open(os.path.join(HERE, "c20", "tier%s.txt" % tier), encoding="utf-8").read()
    out, cur, left = [], [], None
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        else:
            if cur:
                out.append((cur, left, ch))
                cur = []
            left = ch
    if cur:
        out.append((cur, left, "END"))
    return out


def at_break(a, b):
    return a in ("\n", "/") or b in ("/", "\n")


def main():
    out = {}
    for tier in ("1", "2", "3"):
        w = words_with_bounds(tier)
        n = len(w)
        lens = np.asarray([len(x[0]) for x in w])
        one = [x for x in w if len(x[0]) == 1]
        brk = [x for x in w if at_break(x[1], x[2])]
        one_brk = [x for x in one if at_break(x[1], x[2])]
        share_brk = len(brk) / n
        share_one_brk = len(one_brk) / max(len(one), 1)
        se = np.sqrt(share_brk * (1 - share_brk) / max(len(one), 1))
        z = (share_one_brk - share_brk) / se if se > 0 else 0.0
        ids = [x[0][0] for x in one]
        out[tier] = {"words": n, "runes": int(lens.sum()), "mean": round(float(lens.mean()), 3),
                     "one_rune": len(one), "one_pct": round(100 * len(one) / n, 2),
                     "at_break_pct": round(100 * share_brk, 1),
                     "one_rune_at_break_pct": round(100 * share_one_brk, 1), "z": round(float(z), 1),
                     "one_rune_identities": {int(k): int(v) for k, v in zip(*np.unique(ids, return_counts=True))}}
        print("tier %s: %d words, mean %.2f, one-rune %.1f per cent (%d); %.0f per cent of words sit at a line break, %.0f per cent of the one-rune ones do (z %+.1f)"
              % (tier, n, lens.mean(), 100 * len(one) / n, len(one), 100 * share_brk, 100 * share_one_brk, z), flush=True)
        print("   distinct runes used as one-rune words: %s" % out[tier]["one_rune_identities"], flush=True)
    with io.open(os.path.join(HERE, "c20_marks_layout.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_layout.json")


if __name__ == "__main__":
    main()
