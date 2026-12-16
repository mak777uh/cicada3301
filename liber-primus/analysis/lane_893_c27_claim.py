"""The 27x27 claim, audited on its own arithmetic: an exact worked example, and a search space that makes it unsurprising.

A repository pushed to GitHub on 2026-12-16 claims a first plaintext for LP2 pages 0-2 by laying the runes in a 27-wide grid and reading five-rune blocks with three-rune
keys (outer runes kept, centre replaced by its totient, key rotated by a Mobius signature). Its opening reads "AS I GO, THE WEATHER TURNS COLD ... DIE". This file tests
the claim the only way a claim of this shape can be tested without trusting or dismissing its author.

**The example is real.** Their worked block is "row 14, columns 14-18" with key X-I-X. In this repository's canonical stream, offset (14-1)*27 + (14-1) = **364** holds
exactly **NG P EO O E** (21, 13, 12, 3, 18), and 21-14 = W, 13-14 = EA, 12-10 = TH, 3-14 = E, 18-14 = R: **WEATHER**, rune for rune, on the real ciphertext. So the
arithmetic in the claim is correct and the grid is this corpus, not a private transcription.

**But the choice is free, and here is its size.** Each block is found by choosing a five-rune window (any start cell, either direction), a three-rune key, whether to
apply the totient to its centre, and one of three rotations. This file counts those choices exactly, counts how many five-rune English words exist in the rune alphabet,
and therefore how many (window, key, rotation) triples spell a dictionary word - then verifies the count by sampling. If the expected number of dictionary-word hits per
block is far above one, then finding English words in this grid is a property of the search, not evidence of a reading, and the claim has to be judged by whether its
*choices* are forced by a rule - which is a different question from whether its arithmetic works.

    python3 analysis/lane_893_c27_claim.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

N = 29
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}


def eng_to_idx(word):
    t, i, out = word.upper(), 0, []
    while i < len(t):
        if t[i:i + 2] in DIG:
            out.append(DIG[t[i:i + 2]])
            i += 2
        elif t[i] in LET:
            out.append(LET[t[i]])
            i += 1
        else:
            i += 1
    return out


def five_rune_words():
    """every English word of exactly five runes, as tuples, from the project's lists"""
    out = set()
    for name in ("words_top10k.txt", "words_english.txt"):
        p = os.path.join(ROOT, "data", name)
        if not os.path.exists(p):
            continue
        for line in io.open(p, encoding="utf-8", errors="ignore"):
            w = line.strip()
            if not w.isalpha():
                continue
            r = tuple(eng_to_idx(w))
            if len(r) == 5:
                out.add(r)
    return out


def main():
    runes, pg = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    out = {"canonical_runes": int(len(a))}

    # the claim's own worked example, checked on this corpus
    off = (14 - 1) * 27 + (14 - 1)
    example = a[off:off + 5].tolist()
    key = [14, 14, 10]      # X-I-X rotated left by p = 2, exactly as the claim specifies
    plain = [(c - key[i % 3]) % N for i, c in enumerate(example)]
    out["example"] = {"offset": int(off), "ciphertext": example, "key": key, "plaintext": plain,
                      "plaintext_runes": "".join(cc.RUNES[i] for i in plain),
                      "letters": "".join(
                          {2: "TH", 12: "EO", 21: "NG", 22: "OE", 25: "AE", 27: "IA", 28: "EA"}.get(i, "ABCDEFGHIJKLMNOPQRSTUVWXY"[0] if False else
                                                                                                    ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P",
                                                                                                     "X", "S", "T", "B", "E", "M", "L", "NG", "OE", "D", "A", "AE",
                                                                                                     "Y", "IA", "EA"][i]) for i in plain)}
    print("their example: offset %d holds %s; with key %s it decodes to %s = %s"
          % (off, example, key, plain, out["example"]["letters"]), flush=True)

    # how many five-rune English words exist, and how big the choice space is
    words5 = five_rune_words()
    out["five_rune_words"] = len(words5)
    grid = 27 * 27
    windows = 0
    for width in (27,):
        windows += 2 * 27 * (width - 4)          # rows, both directions
        windows += 2 * 27 * (width - 4)          # columns, both directions
    keys = N ** 3
    rotations = 3
    space = windows * keys * rotations
    p_word = len(words5) / (N ** 5)
    expected = space * p_word
    out["space"] = {"windows": windows, "keys": keys, "rotations": rotations, "triples": space,
                    "p_a_random_triple_spells_a_word": p_word, "expected_word_hits_per_block": expected}
    print("five-rune English words: %d of %d possible strings (p = %.2e)" % (len(words5), N ** 5, p_word), flush=True)
    print("choice space per block: %d windows x %d keys x %d rotations = %.3e triples" % (windows, keys, rotations, space), flush=True)
    print("expected doublet-free... expected dictionary-word hits per block: %.3e" % expected, flush=True)

    # verify the estimate by sampling from the real corpus: how often does a random (window, key) spell a word?
    rng = np.random.default_rng(277)
    trials = 200000
    hit = 0
    starts = rng.integers(0, len(a) - 5, trials)
    ks = rng.integers(0, N, (trials, 3))
    for t in range(trials):
        w = tuple((a[starts[t] + i] - ks[t][i % 3]) % N for i in range(5))
        if w in words5:
            hit += 1
    rate = hit / trials
    out["sampled"] = {"trials": trials, "hits": hit, "rate": rate, "predicted_rate": p_word,
                      "expected_hits_over_space": rate * space}
    print("sampled: %d of %d random (window, key, rotation-free) triples spell a five-rune word = %.3e (predicted %.3e)"
          % (hit, trials, rate, p_word), flush=True)
    print("so across the whole choice space, the expected number of dictionary-word fits per block is %.3e" % (rate * space), flush=True)

    out["verdict"] = ("the claim's arithmetic is exact on this corpus, but its *choice* is free: %.3e (window, key, rotation) triples per block against a "
                      "%.3e rate of spelling a five-rune word gives about %.0f dictionary-word fits per block, so a block that reads as an English word is not evidence "
                      "of a reading. What would be evidence is a rule that fixes the window and the key *before* the word is looked at - that is the only thing to audit, "
                      "and it is a different document from this one" % (space, rate, rate * space))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_893_c27_claim.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_893_c27_claim.json")


if __name__ == "__main__":
    main()
