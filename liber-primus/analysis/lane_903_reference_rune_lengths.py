"""Are LP2's words really longer than prose, once prose is written in runes the same way?

`K-INST-411` left one number standing as anomalous: mean word length 4.4 to 4.7 runes, against 3.73 to 4.06 in the
three registers the ledger uses. That comparison only means something if the registers were counted the way the
book is - and the book is not counted in letters. Rune transliteration writes a digraph as ONE rune (TH, EO, NG,
OE, AE, IA, EA), so an English word loses a rune every time it contains one, and a text counted in letters will
always look longer than the same text counted in runes.

This lane maps the reference prose through the same digraph table the solvers use and recounts, so the comparison
is like for like:

    runes_per_word(text) = len(transliterate(text)) / number of whitespace-delimited words

If Wells' own prose comes out at 4.4 runes per word, then LP2's word length is normal and the last anomaly in the
slot story goes the way of the other two.

    python3 analysis/lane_903_reference_rune_lengths.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20,
       "M": 19, "N": 9, "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
FILES = {"Wells, The Time Machine": "data/wells_time_machine.txt",
         "Douay-Rheims (committed fallback)": "data/keys/armada19/bible_douay_rheims.txt",
         "Emerson, Essays First Series": "data/sources/emerson-essays-first-series.txt"}


def transliterate(text, digits=True):
    """Letters to runes with the solvers' own table: digraphs collapse to one rune, unmapped letters drop."""
    out, i, s = [], 0, text.upper()
    while i < len(s):
        if digits and s[i:i + 2] in DIG:
            out.append(DIG[s[i:i + 2]])
            i += 2
            continue
        ch = s[i]
        if ch in LET:
            out.append(LET[ch])
        i += 1
    return out


def stats(words):
    n = len(words)
    one = sum(1 for w in words if len(w) == 1)
    runes = sum(len(w) for w in words)
    return {"words": n, "runes": runes, "mean_len": runes / max(1, n),
            "one_rune_share": one / max(1, n)}


def word_stats(text):
    words = []
    for tok in re.split(r"[^A-Za-z']+", text):
        r = transliterate(tok)
        if r:
            words.append(r)
    return stats(words)


def main():
    rows = {}
    print("  %-38s %10s %10s %10s %10s" % ("text", "words", "runes", "runes/word", "one-rune"))
    for name, rel in FILES.items():
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            print("  %-38s (missing)" % name)
            continue
        text = open(path, encoding="utf-8", errors="ignore").read()
        st = word_stats(text)
        rows[name] = st
        print("  %-38s %10d %10d %10.3f %9.2f%%"
              % (name, st["words"], st["runes"], st["mean_len"], 100 * st["one_rune_share"]))

    # letters-per-word in the same texts, for the size of the digraph effect
    print()
    for name, rel in FILES.items():
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8", errors="ignore").read()
        toks = [t for t in re.split(r"[^A-Za-z']+", text) if t]
        letters = sum(len(t) for t in toks) / max(1, len(toks))
        rw = rows[name]["mean_len"]
        print("  %-38s letters/word %.3f -> runes/word %.3f (digraph effect %+.3f)"
              % (name, letters, rw, rw - letters))

    sys.path.insert(0, HERE)
    from lane_902_relikd_slots import relikd_text, slots, stats as rstats  # noqa: E402
    from lane_901_slot_conventions import slots_of, stats as kstats  # noqa: E402
    rel = rstats(slots(relikd_text(), True))
    kris = kstats(slots_of(open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read(), True))
    print()
    print("  LP2 itself: relikd %.3f runes/word (%.2f%% one-rune), krisyotam %.3f (%.2f%%)"
          % (rel["mean_len"], 100 * rel["one_rune_share"], kris["mean_len"], 100 * kris["one_rune_share"]))

    out = {"registers": rows, "lp2": {"relikd": rel, "krisyotam": kris},
           "digraphs": DIG, "files": FILES}
    json.dump(out, open(os.path.join(HERE, "lane_903_reference_rune_lengths.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_903_reference_rune_lengths.json")


if __name__ == "__main__":
    main()
