"""Does the word model rank a keyword by its score? Calibration before any sweep.

The keyword sweep of tiers 2 and 3 was withheld because its control failed: with a quadgram beam it could not recover tier 1 from
MARIGOLD even though that word is in the list. A screen is only as good as its separation, and the sweep was measuring nothing.

The prefix-count word model of analysis/prefixmodel.py changed what a decoder can see - on the solved tier it reproduces the exact
shape of the reading and its first 156 runes - so the question is now sharper: does the *best-path score* of a candidate keyword
rank the true one first? Tier 1 answers it, because MARIGOLD is known.

Words are drawn from three families: the true keyword, a themed list of eight-letter nouns (the class MARIGOLD belongs to), and a
random sample of the lexicon at the same lengths, so that a rank is read against a real background rather than against noise.
"""
import hashlib
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from prefixmodel import model  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def decode_score(C, K, width=32, max_splices=12, limit=None):
    """best-path mean score per printed rune under the word model: one key symbol or two per rune, an F may be spliced"""
    pm = model()
    p = len(K)
    states = {(0, 0, ()): (0.0, 0)}
    data = C if limit is None else C[:limit]
    for c in data:
        new = {}
        for (j, used, buf), (sc, n) in states.items():
            moves = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < max_splices:
                moves.append((-1, j, used + 1))
            for x, j2, u2 in moves:
                if x == -1:
                    s2, st = sc - 5.6, (j2, u2, buf)
                else:
                    s2 = sc + pm.step(buf, x)
                    buf2 = (buf + (x,))[-14:]
                    st, s2 = (j2, u2, buf2), s2
                    cur = new.get(st)
                    if cur is None or cur[0] < s2:
                        new[st] = (s2, n + 1)
                    st, s2 = (j2, u2, ()), s2 + pm.stop(buf2)
                cur = new.get(st)
                if cur is None or cur[0] < s2:
                    new[st] = (s2, n + 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return -1e9
    return max(v[0] for v in states.values()) / max(1, len(data))


def keyword(word):
    return gp.keyword_to_indices(word)


THEMED = ("marigold foxglove hawthorn lavender rosemary primrose bluebell cowslip "
          "snowdrop aconite wolfsbane belladonna hemlock nightshade mandrake vervain "
          "obsidian cinnabar orpiment stibnite malachite turquoise amethyst chrysolite "
          "peridot chrysoberyl alexandrite sunstone moonstone bloodstone onyx jasper "
          "sardonyx carnelian chalcedony lapis lazuli").split()


def main():
    words = [w.strip().upper() for w in open(os.path.join(ROOT, "data", "words_english.txt"), encoding="utf-8")
             if w.strip().isalpha()]
    rng = random.Random(3301)
    pool = [w for w in words if 6 <= len(w) <= 9]
    sample = rng.sample(pool, 40)
    cands = ["MARIGOLD"] + [w for w in THEMED if len(w) == 8] + sample
    meta = com["tiers"]["1"]
    C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    slots = set(meta["block_hashes_padded"])
    rows = []
    for w in cands:
        sc = decode_score(C, keyword(w))
        rows.append((sc, w))
    rows.sort(reverse=True)
    print("calibration on tier 1, %d candidates, width 32" % len(cands))
    for rank, (sc, w) in enumerate(rows, 1):
        print("  %2d. %-10s %+.3f%s" % (rank, w, sc, "   <- true keyword" if w == "MARIGOLD" else ""))
    rank = [w for _, w in rows].index("MARIGOLD") + 1
    print("\nMARIGOLD rank %d of %d" % (rank, len(rows)))
    json.dump({"rows": [{"word": w, "score": sc, "rank": i + 1} for i, (sc, w) in enumerate(rows)],
               "marigold_rank": rank}, open(os.path.join(HERE, "lane_729_keyword_screen.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
