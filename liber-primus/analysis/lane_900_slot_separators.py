"""Where the extra one-rune slots come from: the transcription's own separator alphabet.

`K-INST-409` measured the residual - LP2 has 101 slots and 102 one-rune words more than Wells' prose predicts at
the same word count - and named the shape of the explanation: a mechanism that adds a one-rune piece per event.
This lane looks for that mechanism in the one place it has to be visible if it is a transcription convention: the
characters that separate slots.

The canonical text separates runes with `-` (word), `&` (paragraph), `$` (segment), `%` (page) and also with the
sentence and line marks `.` `/` and `?`. A slot in `corpus_canonical` is a maximal run of runes between ANY
non-rune character, so a sentence mark written inside a word splits that word into two slots - and if the piece on
one side is a single rune, that split adds exactly one slot and exactly one one-rune word, which is the residual's
signature.

    python3 analysis/lane_900_slot_separators.py
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from corpus_canonical import IDX, RUNES, load  # noqa: E402


def main():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    chars = collections.Counter(c for c in txt if c not in IDX)
    print("  non-rune characters in the transcription:")
    for c, n in chars.most_common():
        print("    %-8r %6d" % (c, n))

    # walk the file: slots and the separator chain that closed each one
    slots, chains, cur, chain = [], [], [], []
    for c in txt:
        if c in IDX:
            if chain:
                chains.append("".join(chain))
                chain = []
            cur.append(IDX[c])
        else:
            if cur:
                slots.append(cur)
                cur = []
            chain.append(c)
    if cur:
        slots.append(cur)
        chains.append("")

    # slot lengths by the chain that *preceded* each slot (the first slot has none)
    prev = [""] + chains[:-1] if len(chains) >= len(slots) else chains
    by_chain = collections.defaultdict(lambda: {"slots": 0, "one_rune": 0, "runes": 0})
    for slot, ch in zip(slots, prev):
        d = by_chain[ch]
        d["slots"] += 1
        d["runes"] += len(slot)
        if len(slot) == 1:
            d["one_rune"] += 1
    print()
    print("  slot boundaries by the separator chain that ended the previous slot:")
    print("    %-10s %7s %9s %9s %8s" % ("chain", "slots", "one-rune", "runes", "mean len"))
    for ch, d in sorted(by_chain.items(), key=lambda kv: -kv[1]["slots"])[:16]:
        print("    %-10s %7d %9d %9d %8.2f"
              % (repr(ch), d["slots"], d["one_rune"], d["runes"], d["runes"] / max(1, d["slots"])))

    total_slots = len(slots)
    one_rune = sum(1 for s in slots if len(s) == 1)
    print()
    print("  %d slots, %d of them one rune (%.2f %%)" % (total_slots, one_rune, 100 * one_rune / total_slots))

    # the split hypothesis: slots that open right after a sentence, line or question mark
    split_marks = {".": "period", "/": "slash", "?": "question"}
    split_slots = [s for s, ch in zip(slots, prev) if ch and ch[-1] in split_marks]
    split_one = [s for s in split_slots if len(s) == 1]
    only_mark = [s for s, ch in zip(slots, prev) if ch and set(ch) <= set(" ./?")]
    print("  slots opening right after a sentence/line/question mark: %d, of them one rune: %d"
          % (len(split_slots), len(split_one)))
    print("  slots whose whole preceding chain is only those marks: %d" % len(only_mark))

    # what a period inside a word looks like: chain is exactly '.' (no '-' in it)
    inner = [s for s, ch in zip(slots, prev) if ch == "."]
    inner_one = [s for s in inner if len(s) == 1]
    print("  slots opening after a bare period (no word mark in the chain): %d, one rune: %d"
          % (len(inner), len(inner_one)))
    slash = [s for s, ch in zip(slots, prev) if ch and "/" in ch and "-" not in ch]
    print("  slots opening after a line mark with no word mark: %d, one rune: %d"
          % (len(slash), sum(1 for s in slash if len(s) == 1)))

    runes, pg = load()
    print("  cross-check: loader gives %d runes (%d slots here), %d pages" % (len(runes), total_slots, len(pg)))

    out = {"separators": {repr(k): v for k, v in chars.items()},
           "slots": total_slots, "one_rune": one_rune,
           "by_chain": {k: v for k, v in by_chain.items()},
           "after_split_mark": len(split_slots), "after_split_mark_one_rune": len(split_one),
           "only_marks_chain": len(only_mark),
           "after_bare_period": len(inner), "after_bare_period_one_rune": len(inner_one),
           "after_line_no_word_mark": len(slash),
           "after_line_no_word_mark_one_rune": sum(1 for s in slash if len(s) == 1)}
    json.dump(out, open(os.path.join(HERE, "lane_900_slot_separators.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_900_slot_separators.json")


if __name__ == "__main__":
    main()
