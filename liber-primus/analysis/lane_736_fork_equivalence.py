"""The forked screen must be the serial screen: same candidates, same numbers, bit for bit.

PROTOCOL.md 1a tells every future run to fork across cores, and a fork that quietly changes the statistic would be a worse defect
than a slow run. So the two are compared on real candidates: tier 2's ciphertext scored at width 32 over the whole text, serial in
this process and forked through analysis/parallel.py, with the six best and six arbitrary words.

The helper needs a module-level function to pickle, which is what a lane has anyway; a lambda is refused, and that refusal is
correct.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import prefixmodel  # noqa: E402
from parallel import parallel_map, throughput  # noqa: E402
from lane_729_keyword_screen import decode_score, keyword  # noqa: E402
from lane_735_pipeline import cipher  # noqa: E402
import time  # noqa: E402

WORDS = ["MARIGOLD", "DESMOSITE", "BEDQUILTS", "STUPEFY", "UNINTERESTED", "OVERSTATES"]
WIDTH = 32


def score(word):
    return (word, decode_score(cipher("2"), keyword(word), width=WIDTH))


def main():
    prefixmodel.model()
    t0 = time.time()
    serial = {w: round(decode_score(cipher("2"), keyword(w), width=WIDTH), 6) for w in WORDS}
    t_serial = time.time() - t0
    t0 = time.time()
    forked = {w: round(s, 6) for w, s in parallel_map(score, WORDS, procs=6, chunksize=1)}
    t_forked = time.time() - t0
    print("serial : %s" % serial)
    print("forked : %s" % forked)
    same = serial == forked
    print("identical: %s" % same)
    throughput("serial", len(WORDS), t_serial)
    throughput("forked", len(WORDS), t_forked)
    import json
    json.dump({"serial": serial, "forked": forked, "identical": same, "width": WIDTH,
               "seconds_serial": round(t_serial, 3), "seconds_forked": round(t_forked, 3)},
              open(os.path.join(HERE, "lane_736_fork_equivalence.json"), "w"), indent=1)
    if not same:
        for w in WORDS:
            if serial[w] != forked[w]:
                print("  %s: serial %.6f forked %.6f" % (w, serial[w], forked[w]))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
