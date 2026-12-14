"""Do tiers 2 and 3 share tier 1's key? Cheap to ask, decisive if yes.

Tier 1's key is period eight.  If the benchmark reuses it - or reuses it with a different starting phase - the other two tiers
fall out for free, and their block hashes will say so.  Eight starting phases per tier, every block hashed: 152 hashes.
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

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)

out = {}
for tier in ("2", "3"):
    meta = com["tiers"][tier]
    slots = set(meta["block_hashes_padded"])
    txt = open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read()
    printed = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
    best = None
    for start in range(8):
        ph = (start + np.arange(len(printed))) % 8
        plain = (printed - key[ph]) % 29
        plain = plain % 29
        hits = []
        for b in range(0, (len(plain) + 99) // 100):
            body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
            if hashlib.sha256(body.encode()).hexdigest() in slots:
                hits.append(b)
        print("tier %s start %d: %d printed, %d block hits %s" % (tier, start, len(printed), len(hits), hits), flush=True)
        if hits and (best is None or len(hits) > len(best[1])):
            best = (start, hits)
    out[tier] = {"printed": int(len(printed)), "best": str(best)}
json.dump(out, open(os.path.join(HERE, "lane_681_tiers_share_key.json"), "w"), indent=1)
print("wrote lane_681_tiers_share_key.json")
