"""The maker uses keyword keys: MARIGOLD for tier 1. Sweep keywords over tiers 2 and 3.

lane_708 spelled the tier-1 key stream out and it reads MARIGOLD, repeated, with 51 duplicated symbols where the phase advances
twice. That is the maker's style in one line: a single memorable English word, runes as values, repeated as the key. If tiers 2
and 3 were made the same way - and the challenge says only the construction differs, not the maker's habits - then the key is
one word out of a dictionary, and the whole search is a dictionary sweep whose answer is a hash, not a score.

Every candidate is a word from the three corpora already in the tree (the book, the KJV, the ranked and frequency lists),
transliterated with the same greedy rule and repeated to the length of the tier. Each reading is hashed block by block against
the tier's thirty committed slots, in both cipher directions.
"""
import hashlib
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def words_from(path, limit=None, ascii_only=True):
    try:
        txt = open(os.path.join(ROOT, "data", path), encoding="utf-8", errors="ignore").read()
    except FileNotFoundError:
        return []
    out = []
    for line in txt.split("\n"):
        line = line.strip()
        if not line:
            continue
        if ascii_only:
            line = line.split()[0] if " " in line else line
        for w in re.findall(r"[A-Za-z]{3,14}", line):
            out.append(w.upper())
        if limit and len(out) > limit:
            break
    return out


def key_of(word, length):
    r = gp.keyword_to_indices(word)
    if not r:
        return None
    return [r[i % len(r)] for i in range(length)]


def hits(plain, slots):
    out = []
    for b in range(0, (len(plain) + 99) // 100):
        body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
        if hashlib.sha256(body.encode()).hexdigest() in slots:
            out.append(b)
    return out


def sweep(tier, candidates):
    C = np.array(gp.runes_to_indices(open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read()),
                 dtype=np.int16)
    slots = set(com["tiers"][tier]["block_hashes_padded"])
    whole = com["tiers"][tier]["plaintext_sha256"]
    n = C.size
    found = []
    tried = 0
    for w in candidates:
        K = key_of(w, 12)
        if K is None:
            continue
        base = np.array(K[:min(12, n)], dtype=np.int16)
        for sign in (1, -1):
            idx = np.arange(n) % base.size
            plain = (C - sign * base[idx]) % N
            tried += 1
            body = "".join("%02d" % int(x) for x in plain)
            if hashlib.sha256(body.encode()).hexdigest() == whole:
                print("  WHOLE-TEXT HIT tier %s word %s sign %+d" % (tier, w, sign), flush=True)
                found.append({"tier": tier, "word": w, "sign": sign, "whole": True})
                continue
            h = hits(plain.tolist(), slots)
            if h:
                print("  BLOCK HIT tier %s word %s sign %+d blocks %s" % (tier, w, sign, h), flush=True)
                found.append({"tier": tier, "word": w, "sign": sign, "blocks": h})
    return found, tried


def main():
    cands = []
    cands += words_from("wells_time_machine.txt")
    cands += words_from("words_freq50k.txt")
    cands += words_from("words_top10k.txt")
    cands += ["MARIGOLD", "CICADA", "LIBERPRIMUS", "FOURTHDIMENSION", "TIMEMACHINE", "ELOI", "MORLOCK",
              "MORLOCKS", "TRAVELLER", "WEENA", "SELENITES", "CONSOLIDATION", "CIRCUMFERENCES"]
    seen, uniq = set(), []
    for w in cands:
        if w not in seen:
            seen.add(w)
            uniq.append(w)
    print("candidates: %d distinct words" % len(uniq))

    # control first: the same sweep must find tier 1 from MARIGOLD, or the sweep means nothing
    ctrl, tried = sweep("1", ["MARIGOLD"])
    print("control on tier 1 with MARIGOLD: %d hits (plain subtraction, so only the unfiltered part can match)" % len(ctrl),
          flush=True)

    out = {"candidates": len(uniq), "control": ctrl}
    for tier in ("2", "3"):
        f, tried = sweep(tier, uniq)
        print("tier %s: %d readings hashed, %d hits" % (tier, tried, len(f)), flush=True)
        out["tier%s" % tier] = {"tried": tried, "hits": f}
    json.dump(out, open(os.path.join(HERE, "lane_709_keyword_sweep.json"), "w"), indent=1)
    print("\nwrote lane_709_keyword_sweep.json")


if __name__ == "__main__":
    main()
