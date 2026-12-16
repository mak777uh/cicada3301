"""A second transcription settles the word-break rule, which the fit could not.

`lane_901` showed the slot residual's sign depends on how a bare line break is read, and that the rule the ledger
used was chosen by fit to prose - which cannot decide it. There is an independent source for the rule: relikd's
transcription (`data/sources/relikd_p*.txt`) writes word boundaries as an explicit `•` and sentence ends as `⁜` or
`⁘`, and it breaks lines inside words with no mark at all. So its own counts are a second opinion on the same book,
produced by a different transcriber with an explicit alphabet of separators.

If relikd's slot statistics match the continuation rule on krisyotam's text, the rule is settled by agreement
rather than by preference, and the +101 residual is a splitting artefact. If they match the any-separator rule,
then the ledger's reading was right and my correction of it was wrong.

    python3 analysis/lane_902_relikd_slots.py
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from corpus_canonical import IDX, load  # noqa: E402

REFS = {"Wells": (4.03, 0.0651), "KJV": (3.73, 0.0251), "Emerson Essays I": (4.06, 0.0307)}
WORD_MARK = "\u2022"          # relikd's word separator
SENTENCE_MARKS = "\u205c\u2048"   # relikd's sentence marks


def relikd_text():
    parts = []
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "sources", "relikd_p*.txt"))):
        parts.append(open(path, encoding="utf-8").read())
    return "\n".join(parts)


def slots(txt, merge_soft_breaks):
    out, cur, pending = [], [], ""

    def flush(ends_page=False):
        nonlocal cur
        if cur:
            out.append((cur, ends_page))
            cur = []

    for c in txt:
        if c in IDX:
            hard = pending and (WORD_MARK in pending or SENTENCE_MARKS and any(s in pending for s in SENTENCE_MARKS))
            if pending and cur and hard:
                flush()
            if pending and cur and not hard and not merge_soft_breaks:
                flush()
            pending = ""
            cur.append(IDX[c])
        else:
            pending += c
    flush()
    return out


def stats(pairs):
    n = len(pairs)
    one = sum(1 for s, _f in pairs if len(s) == 1)
    runes = sum(len(s) for s, _f in pairs)
    return {"slots": n, "one_rune": one, "runes": runes,
            "mean_len": runes / max(1, n), "one_rune_share": one / max(1, n)}


def main():
    txt = relikd_text()
    runes = [c for c in txt if c in IDX]
    print("  relikd transcription: %d runes, %d word marks, %d sentence marks"
          % (len(runes), txt.count(WORD_MARK), sum(txt.count(s) for s in SENTENCE_MARKS)))
    keep = slots(txt, True)
    split = slots(txt, False)
    ks_keep = stats(keep)
    ks_split = stats(split)

    kris = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    sys.path.insert(0, HERE)
    from lane_901_slot_conventions import slots_of, stats as k_stats  # noqa: E402
    kA = k_stats(slots_of(kris, False))
    kB = k_stats(slots_of(kris, True))

    print()
    print("  %-34s %7s %9s %9s %8s %7s" % ("source / rule", "slots", "one-rune", "share", "mean", "runes"))
    for name, st in (("relikd, its own marks (line break continues)", ks_keep),
                     ("relikd, treating a bare line break as a split", ks_split),
                     ("krisyotam, any separator splits (A)", kA),
                     ("krisyotam, bare line break continues (B)", kB)):
        print("  %-34s %7d %9d %8.2f%% %8.3f %7d"
              % (name, st["slots"], st["one_rune"], 100 * st["one_rune_share"], st["mean_len"], st["runes"]))

    print()
    print("  agreement: relikd's own rule against krisyotam's two readings")
    print("    mean word length   relikd %.3f   A %.3f (diff %+.3f)   B %.3f (diff %+.3f)"
          % (ks_keep["mean_len"], kA["mean_len"], ks_keep["mean_len"] - kA["mean_len"],
             kB["mean_len"], ks_keep["mean_len"] - kB["mean_len"]))
    print("    one-rune share     relikd %.2f%%  A %.2f%% (diff %+.2f)  B %.2f%% (diff %+.2f)"
          % (100 * ks_keep["one_rune_share"], 100 * kA["one_rune_share"],
             100 * (ks_keep["one_rune_share"] - kA["one_rune_share"]),
             100 * kB["one_rune_share"], 100 * (ks_keep["one_rune_share"] - kB["one_rune_share"])))
    print("    per 12 956 runes, slots: relikd %.0f, A %d, B %d"
          % (ks_keep["mean_len"] and 12956 / ks_keep["mean_len"], kA["slots"], kB["slots"]))

    out = {"relikd": {"rule_continues": ks_keep, "bare_break_splits": ks_split,
                      "runes": len(runes), "word_marks": txt.count(WORD_MARK)},
           "krisyotam": {"A_any_separator": kA, "B_continuation": kB},
           "agreement": {"mean_len_diff_A": ks_keep["mean_len"] - kA["mean_len"],
                         "mean_len_diff_B": ks_keep["mean_len"] - kB["mean_len"],
                         "one_rune_diff_A": ks_keep["one_rune_share"] - kA["one_rune_share"],
                         "one_rune_diff_B": ks_keep["one_rune_share"] - kB["one_rune_share"]}}
    json.dump(out, open(os.path.join(HERE, "lane_902_relikd_slots.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_902_relikd_slots.json")


if __name__ == "__main__":
    main()
