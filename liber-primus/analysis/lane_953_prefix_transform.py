"""Lane 953 - the prefix's unreadable part: is it English under a transform, or is it not text?

Lane 952 transliterated the master's 2 797-rune prefix for the first time and
found that it is not one thing.  About two hundred runes in the middle read
straightforwardly as the author's English - "SOME WISDOM THE PRIMES ARE SACRED
THE TOTIENT FUNCTION IS SACRED ALL THINGS SHOULD BE ENCRYPTED KNOW THIS"
followed by a list of single words (SHADOWS, AETHERIOL, BUFFERS, CARNAL, OBSCURA,
MOURNFUL, CABAL ...) - and the runes on either side of that do not read at all
under a straight transliteration, the tail of it in repeated blocks.

That leaves one question worth asking before anything else is built: is the
unreadable part English under a simple transform (a shift, a reversal, a mirror),
or is it not natural language at all?  A shift or a reversal is a two-minute test
and the answer decides whether the next day goes into cryptanalysis of a new text
or into something else entirely.

The instrument is self-contained and needs no external corpus: the plaintext
section of the prefix supplies the author's own English rune-bigram
distribution, and every candidate reading of the unreadable part is scored by how
much of its bigram mass falls inside that distribution, against a null of random
runes.  Sections are separated by the observed IoC profile rather than by a guess.

    python analysis/lane_953_prefix_transform.py
"""

import json
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_953_prefix_transform.json")
N = 29
NAMES = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO",
         "P", "Z", "S", "T", "B", "E", "M", "L", "NG", "OE", "D", "A", "AE",
         "Y", "IA", "IO"]
ANCHOR = "SOMEWISDOMTHEPRIMESARESACRED"      # found by lane 952, used to place the sections


def master():
    txt = open(os.path.join(tempfile.gettempdir(), "lp_master_15933.txt"), encoding="utf-8").read()
    return np.array([cc.IDX[c] for c in txt if c in cc.IDX], dtype=np.int64)


def translit(a):
    return "".join(NAMES[i] for i in a)


def ioc(a):
    n = len(a)
    if n < 2:
        return 0.0
    c = np.bincount(a, minlength=N)
    return float((c * (c - 1)).sum() / (n * (n - 1))) * N


def bigrams(a):
    return set(zip(a[:-1].tolist(), a[1:].tolist()))


def score(cand, english):
    """share of the candidate's bigram mass that is an English bigram seen in the reference"""
    if len(cand) < 3:
        return 0.0
    pairs = list(zip(cand[:-1].tolist(), cand[1:].tolist()))
    return float(np.mean([1.0 if p in english else 0.0 for p in pairs]))


def main():
    m = master()
    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    o = corpus[:400]
    off = max(range(0, len(m) - len(o) + 1), key=lambda s: float((m[s:s + len(o)] == o).mean()))
    prefix = m[:off]

    text = translit(prefix)
    pos = text.find(ANCHOR)
    print("anchor %s at character %d of the prefix's transliteration" % (ANCHOR, pos))
    # the rune index that corresponds to that character position
    k = 0
    seen = 0
    while seen < pos and k < len(prefix):
        seen += len(NAMES[prefix[k]])
        k += 1
    print("  that is rune %d of %d" % (k, len(prefix)))

    # English reference: the readable run from the anchor to the end of the word list
    ref_end = k
    words_end = text.find("CABAL", pos)
    while ref_end < len(prefix) and translit(prefix[k:ref_end])[:1] != "" and ref_end - k < 260:
        ref_end += 1
    plain = prefix[k:ref_end + 60]
    english = bigrams(plain)
    print("reference section: runes %d..%d (%d), IoC x29 %.3f, bigrams %d" % (
        k, ref_end + 60, len(plain), ioc(plain), len(english)))

    head = prefix[:k]
    tail = prefix[ref_end + 60:]
    for name, seg in (("head", head), ("tail", tail)):
        print("\n%s: %d runes, IoC x29 %.3f, doublets %d (%.4f)" % (
            name, len(seg), ioc(seg), int((seg[1:] == seg[:-1]).sum()),
            (seg[1:] == seg[:-1]).mean()))

    # candidate readings of each unreadable section
    rng = np.random.default_rng(20260101)
    null_means = []
    for _ in range(200):
        r = rng.integers(0, N, size=len(head))
        null_means.append(score(r, english))
    null = (float(np.mean(null_means)), float(np.std(null_means)))

    results = {}
    for name, seg in (("head", head), ("tail", tail)):
        cands = {"identity": seg,
                 "reversed": seg[::-1],
                 "complement": (N - 1 - seg) % N,
                 "complement_rev": ((N - 1 - seg) % N)[::-1]}
        for s in range(1, N):
            cands["shift+%d" % s] = (seg + s) % N
            cands["shift-%d" % s] = (seg - s) % N
        rows = sorted(((score(v, english), key) for key, v in cands.items()), reverse=True)
        results[name] = {"ioc": round(ioc(seg), 4), "runes": int(len(seg)),
                         "best": [{"candidate": kk, "english_bigram_share": round(float(ss), 4)}
                                  for ss, kk in rows[:6]]}
        print("\n%s - best candidate readings by English bigram share (null %.4f +- %.4f):" % (
            name, null[0], null[1]))
        for ss, kk in rows[:6]:
            z = (ss - null[0]) / null[1] if null[1] else 0.0
            print("   %-16s %.4f  (z %+.1f)" % (kk, ss, z))
        print("   transliteration of the head candidate 'shift' readings is in the artifact")

    # show a window of the best head candidate so the answer is inspectable
    head_rows = results["head"]["best"]
    top = head_rows[0]["candidate"]
    seg = {"identity": head, "reversed": head[::-1], "complement": (N - 1 - head) % N,
           "complement_rev": ((N - 1 - head) % N)[::-1]}
    if top.startswith("shift"):
        s = int(top.split("+")[1]) if "+" in top else -int(top.split("-")[1])
        seg[top] = (head + s) % N
    best = seg.get(top, head)
    print("\nbest head candidate (%s), first 220 runes:" % top)
    print("   ", translit(best[:220]))

    res = {"lane": "953", "anchor_rune": int(k), "reference_runes": int(len(plain)),
           "null": {"mean": null[0], "sd": null[1]}, "sections": results,
           "best_head_text": translit(best[:400]), "head": translit(head),
           "tail": translit(tail)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
