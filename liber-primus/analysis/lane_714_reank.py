"""Re-rank the beam's survivors by wordhood: quadgrams choose the paths, words pick the winner.

lane_713 recovered tier 1's first two hundred runes exactly from MARIGOLD alone but matched only 4 of 19 blocks, so the beam is
finding the right neighbourhood and the wrong path - which means the ranking, not the search, is the weak part. Rune quadgrams
score a path symbol by symbol and forgive a path that is locally smooth and globally wrong; wordhood does not, and K-INST-276
measured it separating English from noise by five nats per rune.

So the beam keeps its top surviving states, every survivor's whole plaintext is scored under both models, and the block hashes
decide which ranking was right. If the word-ranked path reaches 19 of 19, tier 1 is reproduced from the keyword alone and the
keyword sweep of tiers 2 and 3 can be run as evidence rather than as fishing.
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
from lane_713_keyword_gate import keyword_cycle, hits, SPLICE_COST, QUAD_MEAN, logt, N  # noqa: E402

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
KEEP = 60          # survivors carried to the re-ranking


def beam_paths(C, K, width=800, keep=KEEP, allow_splice=True):
    """top surviving paths, as (quad score, plaintext) pairs"""
    p = len(K)
    states = {(0, 3, 3, 3): (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, a, b, cc), (sc, nid) in states.items():
            base = a * N ** 3 + b * N ** 2 + cc * N
            x1 = (c - K[j]) % N
            x2 = (c - K[(j + 1) % p]) % N
            opts = [(x1, (j + 1) % p), (x2, (j + 2) % p)]
            if allow_splice and c == 0:
                opts.append((-1, j))
            for x, j2 in opts:
                if x == -1:
                    s2, st, val = sc + SPLICE_COST, (j2, a, b, cc), None
                else:
                    s2 = sc + (logt[base + x] - QUAD_MEAN)
                    st, val = (j2, b, cc, x), x
                if st not in new or new[st][0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return []
    final = sorted(states.values(), key=lambda t: -t[0])[:keep]
    out = []
    for sc, nid in final:
        path, node = [], nid
        while node > 0:
            parent, val = back[node]
            if val is not None:
                path.append(val)
            node = parent
        out.append((sc / max(1, len(C)), path[::-1]))
    return out


def main():
    K = keyword_cycle("MARIGOLD")
    for tier in ("1", "2", "3"):
        meta = com["tiers"][tier]
        C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
        slots = set(meta["block_hashes_padded"])
        paths = beam_paths(C, K)
        if not paths:
            print("tier %s: beam died" % tier)
            continue
        ranked = sorted(((ws.score(pl), quad, pl) for quad, pl in paths), key=lambda t: -t[0])
        rows = []
        for wsc, quad, pl in ranked[:5]:
            rows.append({"word": wsc, "quad": quad, "runes": len(pl), "blocks": len(hits(pl, slots)),
                         "head": gp.indices_to_translit(pl[:80])})
        best_quad = max(paths, key=lambda t: t[0])
        rows.append({"word": ws.score(best_quad[1]), "quad": best_quad[0], "runes": len(best_quad[1]),
                     "blocks": len(hits(best_quad[1], slots)), "head": gp.indices_to_translit(best_quad[1][:80]),
                     "note": "best by quadgram"})
        print("\ntier %s: %d printed runes, %d survivors, %d blocks in the best by word score"
              % (tier, len(C), len(paths), rows[0]["blocks"]))
        for r in rows:
            print("   word %6.3f  quad %6.3f  runes %4d  blocks %2d  %s"
                  % (r["word"], r["quad"], r["runes"], r["blocks"], r["head"][:54]))
        json.dump({"tier": tier, "rows": rows},
                  open(os.path.join(HERE, "lane_714_reank_tier%s.json" % tier), "w"), indent=1)


if __name__ == "__main__":
    main()
