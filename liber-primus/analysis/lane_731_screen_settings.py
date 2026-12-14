"""How cheap can the keyword screen be before it stops separating? A calibration over the settings, not a guess.

The sweep is 313 000 candidates and the screen costs 0.067 s each at width 10 over 700 runes: six hours a tier. A two-stage sweep
is only sound if the cheap stage keeps the separation, so the true keyword and a real background of impostors are scored at several
(width, prefix length) settings and the gap and the rank reported for each.

The background is the 56 candidates of lane 729 - the themed eight-letter nouns and a random sample of the lexicon - because a rank
against real words is the only rank that means anything.
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_729_keyword_screen import decode_score, keyword, THEMED  # noqa: E402

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
C = gp.runes_to_indices(open(os.path.join(C20, com["tiers"]["1"]["cipher_file"]), encoding="utf-8").read())


def main():
    words = [w.strip().upper() for w in open(os.path.join(ROOT, "data", "words_english.txt"), encoding="utf-8")
             if w.strip().isalpha()]
    rng = random.Random(3301)
    sample = rng.sample([w for w in words if 6 <= len(w) <= 9], 40)
    cands = ["MARIGOLD"] + [w.upper() for w in THEMED if len(w) == 8] + sample
    cands = list(dict.fromkeys(cands))
    table = {}
    for width, limit in ((4, 300), (6, 400), (8, 500), (10, 700)):
        t0 = time.time()
        rows = sorted(((decode_score(C, keyword(w), width=width, limit=limit), w) for w in cands), reverse=True)
        rank = [w for _, w in rows].index("MARIGOLD") + 1
        gap = rows[0][0] - rows[1][0]
        per = (time.time() - t0) / len(cands)
        table["w%d_l%d" % (width, limit)] = {"rank": rank, "top": rows[0][1], "top_score": rows[0][0],
                                             "second": rows[1][1], "second_score": rows[1][0], "gap": gap,
                                             "seconds_per_candidate": per}
        print("width %2d limit %3d: rank %d  top %-10s %+.3f  second %-10s %+.3f  gap %+.3f  %.3fs each"
              % (width, limit, rank, rows[0][1], rows[0][0], rows[1][1], rows[1][0], gap, per), flush=True)
    json.dump(table, open(os.path.join(HERE, "lane_731_screen_settings.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
