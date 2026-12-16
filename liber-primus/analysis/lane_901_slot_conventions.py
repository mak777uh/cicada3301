"""The slot residual under every reasonable convention, because the effect is the same size as the choice.

`K-INST-409` says LP2 carries 101 slots and 102 one-rune words more than prose predicts, one extra one-rune piece
per event, and reads that as a mechanism. That is a 3 per cent effect, and the corpus's slot count depends on a
convention nobody has written down: `corpus_canonical` splits on ANY non-rune character, so a line break written
without a word mark - the wiki's own rule for "the word continues on the next line" - becomes a boundary, and the
piece it leaves behind is often a single rune. If that rule is the right one, the residual is not a mechanism at
all but a bookkeeping choice of the same size as the effect.

    A  any non-rune character splits                        (what corpus_canonical does today)
    B  a line break with no word or sentence mark does NOT split (the wiki's stated rule)
    C  B, with each page's final slot dropped               (it is a fragment of the next page's first word)
    D  A, with each page's final slot dropped

    python3 analysis/lane_901_slot_conventions.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from corpus_canonical import IDX, load  # noqa: E402

REFS = {"Wells (best reference)": (4.03, 0.0651), "KJV": (3.73, 0.0251), "Emerson Essays I": (4.06, 0.0307)}
WORD_MARKS = set("-.?&$%")                 # a separator chain containing any of these ends a word


def slots_of(txt, merge_soft_breaks):
    """[(slot, ends_page)] where a bare line break may or may not continue the word."""
    out, cur, pending = [], [], ""

    def flush(ends_page=False):
        nonlocal cur
        if cur:
            out.append((cur, ends_page))
            cur = []

    for c in txt:
        if c in IDX:
            if pending and cur and not (merge_soft_breaks and not (set(pending) & WORD_MARKS)):
                flush()
            pending = ""
            cur.append(IDX[c])
        else:
            pending += c
            if c == "%":
                flush(ends_page=True)
    flush()
    return out


def stats(pairs):
    n = len(pairs)
    one = sum(1 for s, _f in pairs if len(s) == 1)
    runes = sum(len(s) for s, _f in pairs)
    return {"slots": n, "one_rune": one, "runes": runes,
            "mean_len": runes / max(1, n), "one_rune_share": one / max(1, n)}


def main():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    runes, pg = load()
    total_runes = len(runes)
    a, b = slots_of(txt, False), slots_of(txt, True)
    conv = {"A any mark splits": stats(a),
            "B bare line break continues": stats(b),
            "C B without page-final slot": stats([s for s in b if not s[1]]),
            "D A without page-final slot": stats([s for s in a if not s[1]])}

    print("  canonical loader: %d runes in %d pages" % (total_runes, len(pg)))
    print()
    print("  %-32s %7s %9s %9s %8s %7s" % ("convention", "slots", "one-rune", "share", "mean", "runes"))
    for name, st in conv.items():
        print("  %-32s %7d %9d %8.2f%% %8.3f %7d"
              % (name, st["slots"], st["one_rune"], 100 * st["one_rune_share"], st["mean_len"], st["runes"]))
    print()
    print("  residual against the three prose registers (predicted slots = %d runes / register mean)" % total_runes)
    print("  %-32s %-20s %13s %15s" % ("convention", "register", "slots - pred", "one-rune - pred"))
    res = {}
    for name, st in conv.items():
        for ref, (mean_len, share) in REFS.items():
            pred_slots = total_runes / mean_len
            d_slots = st["slots"] - pred_slots
            d_one = st["one_rune"] - share * st["slots"]
            print("  %-32s %-20s %+13.0f %+15.0f" % (name, ref, d_slots, d_one))
            res.setdefault(name, {})[ref] = {"slots_minus_pred": d_slots, "one_rune_minus_pred": d_one,
                                             "pred_slots": pred_slots}
    sa, sb = conv["A any mark splits"], conv["B bare line break continues"]
    print()
    print("  the convention alone moves the slot count by %+d, the one-rune count by %+d, mean word length by %+.3f"
          % (sb["slots"] - sa["slots"], sb["one_rune"] - sa["one_rune"], sb["mean_len"] - sa["mean_len"]))
    w = "Wells (best reference)"
    print("  against Wells the residual goes from %+.0f slots to %+.0f, and from %+.0f one-rune to %+.0f"
          % (res["A any mark splits"][w]["slots_minus_pred"], res["B bare line break continues"][w]["slots_minus_pred"],
             res["A any mark splits"][w]["one_rune_minus_pred"], res["B bare line break continues"][w]["one_rune_minus_pred"]))

    json.dump({"conventions": conv, "residuals": res, "runes": total_runes,
               "references": {k: {"mean_len": v[0], "one_rune_share": v[1]} for k, v in REFS.items()}},
              open(os.path.join(HERE, "lane_901_slot_conventions.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_901_slot_conventions.json")


if __name__ == "__main__":
    main()
