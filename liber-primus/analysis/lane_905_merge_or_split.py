"""Can merging or splitting produce LP2's word-length profile? Two parameters against one shape.

`lane_904` found that LP2's word lengths are not a shift of prose: it has a deficit exactly at two runes (14.7 per
cent against 23 to 27 in every register) and an excess at every length of five or more, growing with length (8-rune
words 5.79 per cent against 2.9 to 3.8). A shift of a mean can be produced by merging adjacent words; a change of
shape cannot. So this lane asks the discriminating question: is there a merging rate, or a splitting rate, at which
any register reproduces LP2's profile?

    merge   with probability p, join each word to the next
    split   with probability q, cut a word into a one-rune piece and the rest

Each family is fitted by the single parameter that minimises the chi-square distance to LP2's share vector over
lengths 1..12, and the best distance is reported beside the distance between the registers themselves - which is
the noise floor of "different text, same language".

    python3 analysis/lane_905_merge_or_split.py
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lane_903_reference_rune_lengths import FILES, transliterate  # noqa: E402
from lane_902_relikd_slots import relikd_text, slots  # noqa: E402

MAXLEN = 12
LENGTHS = list(range(1, MAXLEN + 1))


def shares(lengths):
    h = [0] * (MAXLEN + 2)
    for n in lengths:
        h[min(n, MAXLEN)] += 1
    total = sum(h[1:])
    return [h[k] / total for k in LENGTHS], total


def chi2(p, q):
    """Distance between two probability vectors, with the small cells pooled by using the raw shares."""
    return sum((a - b) ** 2 / max(b, 1e-9) for a, b in zip(p, q))


def words_of(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    out = []
    for tok in re.split(r"[^A-Za-z']+", text):
        r = transliterate(tok)
        if r:
            out.append(len(r))
    return out


def merges(lengths, p, rng):
    out, i = [], 0
    while i < len(lengths):
        if i + 1 < len(lengths) and rng.random() < p:
            out.append(lengths[i] + lengths[i + 1])
            i += 2
        else:
            out.append(lengths[i])
            i += 1
    return out


def splits(lengths, q, rng):
    out = []
    for n in lengths:
        if n >= 2 and rng.random() < q:
            out.append(1)
            out.append(n - 1)
        else:
            out.append(n)
    return out


def main():
    lp2_len = [len(s) for s, _f in slots(relikd_text(), True)]
    lp2, n_lp2 = shares(lp2_len)
    print("  LP2: %d words, share at 1 to 8: %s" % (n_lp2, " ".join("%.2f" % (100 * x) for x in lp2[:8])))

    regs = {}
    for name, rel in FILES.items():
        path = os.path.join(ROOT, rel)
        if os.path.exists(path):
            regs[name] = words_of(path)
    base = {k: shares(v)[0] for k, v in regs.items()}

    print()
    print("  distance between registers (the same-language floor)")
    names = list(regs)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            print("    %-24s vs %-24s %.4f" % (names[i][:24], names[j][:24], chi2(base[names[i]], base[names[j]])))
    for k in names:
        print("    %-24s vs LP2 %s %.4f" % (k[:24], " " * 24, chi2(base[k], lp2)))

    print()
    print("  best single-parameter fit to LP2 per register")
    out = {"lp2_shares": lp2, "registers": base, "fits": {}}
    rng = random.Random(905)
    for k, lengths in regs.items():
        best = None
        for p in [i / 100 for i in range(0, 41)]:
            sub = merges(lengths, p, rng) if p else lengths
            d = chi2(shares(sub)[0], lp2)
            if best is None or d < best[1]:
                best = (("merge", p), d)
        for q in [i / 100 for i in range(0, 41)]:
            sub = splits(lengths, q, rng) if q else lengths
            d = chi2(shares(sub)[0], lp2)
            if d < best[1]:
                best = (("split", q), d)
        out["fits"][k] = {"best": best[0], "distance": best[1], "unmodified": chi2(base[k], lp2)}
        print("    %-24s best %-14s distance %.4f   (unmodified %.4f)"
              % (k[:24], "%s %.2f" % best[0], best[1], chi2(base[k], lp2)))

    json.dump(out, open(os.path.join(HERE, "lane_905_merge_or_split.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_905_merge_or_split.json")


if __name__ == "__main__":
    main()
