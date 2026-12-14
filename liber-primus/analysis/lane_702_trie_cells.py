"""Cell driver for the trie decoder: one plant or one tier cell per process, results appended as they land.

The trie decode is heavy enough that a full sweep does not fit a command timeout, so each cell is its own invocation and each
writes its line into analysis/lane_702_trie.jsonl.  A tier cell is only read against its own variant's plant, so a cell whose
plant did not solve says nothing and is reported as such.
"""
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_701_trie_words as L  # noqa: E402

N, M = 29, 36


def cell(kind, name, tier=None, period=8, restarts=1, passes=1, width=30):
    t0 = time.time()
    C, truth, K, mod = L.plants(period)[name]
    if kind == "plant":
        sc_true = L.decode(C, K, mod, width=width)[0]
        sc, Kf = L.climb(C, period, mod, restarts=restarts, passes=passes, width=width)
        s, path = L.decode(C, Kf, mod, width=width, want_path=True)
        agree = sum(1 for a, b in zip(path or [], truth) if a == b) / max(1, min(len(path or [1]), len(truth)))
        rec = {"cell": "plant", "variant": name, "period": period, "true_key_score": sc_true, "climb": sc,
               "agreement": agree, "seconds": round(time.time() - t0, 1)}
    else:
        C = L.read("tier%s.txt" % tier)
        slots = set(L.com["tiers"][tier]["block_hashes_padded"])
        zero = L.decode(C, [0] * period, mod, width=width)[0]
        sc, Kf = L.climb(C, period, mod, restarts=restarts, passes=passes, width=width)
        s, path = L.decode(C, Kf, mod, width=width, want_path=True)
        rec = {"cell": "tier", "tier": tier, "variant": name, "period": period, "zero_key": zero, "climb": sc,
               "hits": L.hits(path or [], slots), "key": Kf, "seconds": round(time.time() - t0, 1)}
    with open(os.path.join(HERE, "lane_702_trie.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    cell(a[0], a[1], a[2] if len(a) > 2 and a[2] != "-" else None, int(a[3]) if len(a) > 3 else 8)
