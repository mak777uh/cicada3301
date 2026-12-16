"""The word-length distribution itself: is LP2 shifted, or does it have a shape prose does not?

`K-INST-411` left one number standing - mean word length 4.42 to 4.69 runes against 3.78 to 4.09 in the three
registers - and `lane_903` showed the digraph table cannot explain it (it costs prose 0.28 to 0.33 runes per word
and costs the book the same). A mean is a weak description, though: it moves down when short words are missing just
as it moves up when long ones are added. This lane compares the whole distribution, which separates those two.

    python3 analysis/lane_904_word_length_histogram.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lane_903_reference_rune_lengths import FILES, transliterate  # noqa: E402
from lane_902_relikd_slots import relikd_text, slots, stats  # noqa: E402

MAXLEN = 12


def hist_of_words(words):
    h = [0] * (MAXLEN + 1)
    for w in words:
        h[min(len(w), MAXLEN)] += 1
    n = sum(h)
    return h, n


def register_hist(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    words = []
    for tok in re.split(r"[^A-Za-z']+", text):
        r = transliterate(tok)
        if r:
            words.append(r)
    return hist_of_words(words)


def main():
    lp2 = [s for s, _f in slots(relikd_text(), True)]
    h_lp2, n_lp2 = hist_of_words(lp2)
    rows = {"LP2 (relikd rule)": (h_lp2, n_lp2)}
    for name, rel in FILES.items():
        path = os.path.join(ROOT, rel)
        if os.path.exists(path):
            rows[name] = register_hist(path)

    print("  share of words at each rune length (per cent), and the mean")
    print("  %-34s %6s %6s %6s %6s %6s %6s %6s %6s %7s" % ("text", "1", "2", "3", "4", "5", "6", "7", "8", "mean"))
    shares = {}
    for name, (h, n) in rows.items():
        sh = [100.0 * h[k] / n for k in range(1, 9)]
        shares[name] = sh
        mean = sum(k * h[k] for k in range(1, MAXLEN + 1)) / n
        print("  %-34s %6.2f %6.2f %6.2f %6.2f %6.2f %6.2f %6.2f %6.2f %7.3f"
              % (name, sh[0], sh[1], sh[2], sh[3], sh[4], sh[5], sh[6], sh[7], mean))

    print()
    print("  mean restricted to words of two runes or more, which removes the short-word effect")
    table = {}
    for name, (h, n) in rows.items():
        n2 = sum(h[2:])
        m2 = sum(k * h[k] for k in range(2, MAXLEN + 1)) / max(1, n2)
        table[name] = m2
        print("  %-34s words %8d   mean(>=2) %.3f" % (name, n2, m2))

    out = {"histograms": {k: v[0] for k, v in rows.items()}, "counts": {k: v[1] for k, v in rows.items()},
           "shares_1_to_8": shares, "mean_ge2": table}
    json.dump(out, open(os.path.join(HERE, "lane_904_word_length_histogram.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_904_word_length_histogram.json")


if __name__ == "__main__":
    main()
