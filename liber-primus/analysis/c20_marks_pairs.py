"""Which separator pairs cut short: if tier 2's short words come from punctuation, they will be the ones next to a period.

Tier 2's marks are short-word heavy and it is not a line-break artefact (z +1.0, against LP2's +17.5). The remaining innocent explanation is punctuation: if the
encoder writes a period or a comma *inside* what would otherwise be one word - or if the transcription treats a sentence mark as a word mark - the affected words
shrink. This groups every printed word by the pair of separators that bound it and reports the mean length in each group, for all three tiers, so the groups can be
compared rather than guessed at.

    python3 analysis/c20_marks_pairs.py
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


def show(sep):
    if sep is None:
        return "start"
    if sep == "\n":
        return "newline"
    return sep


def main():
    out = {}
    for tier in ("1", "2", "3"):
        w = words_with_bounds(tier)
        groups = collections.defaultdict(list)
        for word, a, b in w:
            groups[(show(a), show(b))].append(len(word))
        rows = []
        for k, v in groups.items():
            if len(v) < 5:
                continue
            rows.append({"pair": "%s|%s" % k, "n": len(v), "mean": round(float(np.mean(v)), 3),
                         "one_pct": round(100 * float(np.mean(np.asarray(v) == 1)), 1)})
        rows.sort(key=lambda r: -r["n"])
        out[tier] = rows
        print("tier %s: %d words in %d separator pairs (those with 5 or more words)" % (tier, len(w), len(rows)), flush=True)
        for r in rows[:8]:
            print("   %-12s n %4d  mean %.2f  one-rune %.1f per cent" % (r["pair"], r["n"], r["mean"], r["one_pct"]), flush=True)
    with io.open(os.path.join(HERE, "c20_marks_pairs.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_marks_pairs.json")


if __name__ == "__main__":
    main()
