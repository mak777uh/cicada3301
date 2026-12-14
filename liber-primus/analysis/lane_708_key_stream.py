"""Where tier 1's 51 extra key advances come from: gaps, word boundaries, and what the key stream spells.

K-INST-280 left one thing unexplained - the extra key symbols are free of any ciphertext condition, so they belong to the maker's
key stream.  Three cheap questions separate the candidate mechanisms.  If the advances are regular, their gaps will be near
constant and the mechanism is a second period.  If they follow the text's structure, they will fall on word or sentence
boundaries, which the transliterated reading gives us rune by rune.  If they follow nothing, the key stream itself has to be
looked at, and with the phase path pinned the key values are known for every position, so they can simply be spelled out.
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")


def walk():
    """the phase walk of K-INST-280, returning (plaintext index of every extra advance, key values in order)"""
    spec = json.load(open(os.path.join(C20, "tier1_spec.json")))
    K = spec["key"]
    decoys = set(spec["decoys"])
    P = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    C = gp.runes_to_indices(open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read())
    t, j, prev = 0, None, None
    extra, keystream = [], []
    for i, c in enumerate(C):
        if i in decoys:
            continue
        x = (c - P[t]) % N
        r = K.index(x) if x in K else None
        if r is None:
            return None
        if j is None:
            j = r
        else:
            step = (r - j) % len(K) or len(K)
            if step > 1:
                for s in range(step):
                    keystream.append(K[(j + s) % len(K)])
                extra.append(t)
            j += step
        keystream.append(x)
        prev = c
        t += 1
    return extra, keystream, P


def word_bounds():
    """rune index of the first rune of every word, from the transliterated reading"""
    words = open(os.path.join(C20, "tier1_read_full_latin.txt"), encoding="utf-8").read().split()
    starts, t = [], 0
    for w in words:
        starts.append(t)
        t += len(gp.keyword_to_indices(w))
    return starts, t


def main():
    extra, keystream, P = walk()
    print("extra advances: %d, plaintext runes: %d, key symbols: %d" % (len(extra), len(P), len(keystream)))
    gaps = [b - a for a, b in zip(extra, extra[1:])]
    print("gaps between extra advances: min %d, max %d, mean %.1f, median %d"
          % (min(gaps), max(gaps), sum(gaps) / len(gaps), sorted(gaps)[len(gaps) // 2]))
    print("gap histogram (top): %s" % Counter(gaps).most_common(8))

    starts, total = word_bounds()
    sset = set(starts)
    on_start = sum(1 for t in extra if t in sset)
    print("extra advances on a word's first rune: %d of %d (chance would be %d of %d)"
          % (on_start, len(extra), len(sset), total))

    print("\nkey stream, first 240 symbols as runes:")
    print(gp.indices_to_translit(keystream[:240]))
    print("\nkey stream as transliteration of the whole thing, in 8-symbol rows (period-8 view):")
    for r in range(0, 96, 8):
        print("  " + " ".join("%2d" % x for x in keystream[r:r + 8]) + "   " + gp.indices_to_translit(keystream[r:r + 8]))

    ct = Counter(keystream)
    print("\nkey symbol frequencies: %s" % ct.most_common(6))
    json.dump({"extra": extra, "gaps": gaps, "keystream": keystream[:2000], "on_word_start": on_start,
               "word_count": len(sset)},
              open(os.path.join(HERE, "lane_708_key_stream.json"), "w"), indent=1)
    print("\nwrote lane_708_key_stream.json")


if __name__ == "__main__":
    main()
