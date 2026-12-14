"""Rank the exact dynamic program's survivors by wordhood, not by quadgrams.

lane_718 found the divergence and priced it: at rune 806 the truth scores +2.589 under the book-trained quadgram model and the
decode's choice +2.435, so the local score prefers the truth and the total prefers the error. That is the signature of a model
whose global ranking is wrong, not of a search that missed the path - and it is exactly what a word-level term fixes, because
wordhood punishes a choice that breaks a word immediately while a quadgram only shades it.

The survivors here are genuinely different paths (the state carries the key index, so distinct states mean distinct phase
histories), unlike the earlier re-ranking attempt where the beam had collapsed to near-identical output. Each survivor is scored
by best segmentation into the 292 514-word lexicon and hashed, and the ranking is compared with the quadgram ranking on the same
paths.
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import wordscorer as ws  # noqa: E402
from lane_713_keyword_gate import keyword_cycle  # noqa: E402
from lane_715_book_model import book_logt  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
SPLICE_COST = -5.6
KEEP = 120
WORD_SPLICE_COST = -8.0   # nats per splice, charged on the total word score: 5 extra splices once bought a fake +34


def paths(C, K, max_splices=12, width=1200, keep=KEEP):
    """the best path to every surviving final state, up to `keep` of them"""
    logt = book_logt()
    p = len(K)
    states = {(0, 3, 3, 3, 0): (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, a, b, cc, used), (sc, nid) in states.items():
            base = a * N ** 3 + b * N ** 2 + cc * N
            opts = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < max_splices:
                opts.append((-1, j, used + 1))
            for x, j2, u2 in opts:
                if x == -1:
                    s2, st, val = sc + SPLICE_COST, (j2, a, b, cc, u2), None
                else:
                    s2 = sc + logt[base + x]
                    st, val = (j2, b, cc, x, u2), x
                if st not in new or new[st][0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return []
    final = sorted(states.items(), key=lambda kv: -kv[1][0])[:keep]
    out = []
    for st, (sc, nid) in final:
        path, node = [], nid
        while node > 0:
            parent, val = back[node]
            if val is not None:
                path.append(val)
            node = parent
        out.append((sc / max(1, len(C)), st[4], path[::-1]))
    return out


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    meta = com["tiers"]["1"]
    C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    slots = set(meta["block_hashes_padded"])
    sur = paths(C, K)
    print("survivors: %d" % len(sur))
    ranked = []
    for quad, used, pl in sur:
        # the segmentation score is per rune, so a path that deletes runes is flattered; charge each splice
        word = ws.score(pl) * len(pl) + WORD_SPLICE_COST * used
        ranked.append({"quad": quad, "word": word, "used": used, "runes": len(pl),
                       "blocks": len(hits(pl, slots)), "plain": pl})
    by_word = sorted(ranked, key=lambda r: -r["word"])
    by_quad = sorted(ranked, key=lambda r: -r["quad"])
    print("\nbest by wordhood:")
    for r in by_word[:6]:
        print("   word %6.3f  quad %6.3f  splices %2d  runes %4d  blocks %2d"
              % (r["word"], r["quad"], r["used"], r["runes"], r["blocks"]))
    print("\nbest by quadgram:")
    for r in by_quad[:4]:
        print("   word %6.3f  quad %6.3f  splices %2d  runes %4d  blocks %2d"
              % (r["word"], r["quad"], r["used"], r["runes"], r["blocks"]))
    top = by_word[0]
    whole = hashlib.sha256("".join("%02d" % int(x) for x in top["plain"]).encode()).hexdigest()
    print("\nwhole-text match for the best by wordhood: %s" % (whole == meta["plaintext_sha256"]))
    print("  head: %s" % gp.indices_to_translit(top["plain"][:80]))
    for r in ranked:
        r.pop("plain")
    json.dump({"survivors": len(ranked), "best_by_word": by_word[0]["word"], "blocks_word": top["blocks"],
               "blocks_quad": by_quad[0]["blocks"]},
              open(os.path.join(HERE, "lane_719_word_rank.json"), "w"), indent=1)
    print("\nwrote lane_719_word_rank.json")


if __name__ == "__main__":
    main()
