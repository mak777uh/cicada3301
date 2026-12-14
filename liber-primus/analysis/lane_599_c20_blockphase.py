"""Lane 599: per-block phase offsets on the tier-1 read, because one wrong repair shifts every later block.

The read is English at -11.58 nats and no 100-rune block matches.  A block matches only if all hundred runes are right, and
the phase path is what carries a repair: a single wrong decision there displaces every position after it.  A global rotation
was already swept; what was not is a *per-block* offset, which is the shape of that error.

So each block is hashed under every offset in 0..L-1, and independently under "no repair at this position" variants, against
the published 30-slot block set.  If the text is right and the phase drifts, the offsets will match block by block and the
sequence of offsets will say where the drift starts; if the offsets do not recover a single block, the text itself is wrong
and the reading was a near-miss.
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
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
OUT = os.path.join(HERE, "lane_599_c20_blockphase.json")

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
tc = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(tc["block_hashes_padded"])
whole_target = tc["plaintext_sha256"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]


def ser(a):
    return "".join("%02d" % int(v) for v in a)


def h100(a):
    return hashlib.sha256(ser(a).encode()).hexdigest()


best = {"blocks": -1}
report = []
for name in sorted(d["cells"], key=lambda k: -d["cells"][k]["per_window"])[:2]:
    L = d["cells"][name]["length"]
    kb = np.asarray(d["cells"][name]["key"], dtype=np.int64)
    _v, phi, kinds = decode_align(core, kb, QLOG)
    phi = np.asarray(phi, dtype=np.int64)
    rec = (core - kb[phi % L]) % N
    hits, offsets = 0, []
    for b in range(0, len(core), 100):
        seg_c, seg_phi = core[b:b + 100], phi[b:b + 100]
        found = None
        for delta in range(L):
            cand = (seg_c - kb[(seg_phi + delta) % L]) % N
            if h100(cand) in slots:
                found = delta
                break
        if found is not None:
            hits += 1
            offsets.append((b // 100, found))
    report.append(dict(cell=name, L=L, blocks=int(hits), of=int((len(core) + 99) // 100), offsets=offsets))
    print("%s (L=%d): %d blocks matched, offsets %s" % (name, L, hits, offsets), flush=True)

    # the repaired path: rebuild with one repair dropped at a time inside each block, then hash
    if hits == 0:
        repair_positions = [i for i, k in enumerate(kinds) if k]
        print("  %d repair decisions to test; dropping one at a time" % len(repair_positions), flush=True)
        for drop in repair_positions[:40]:
            ph = phi.copy()
            ph[drop:] = ph[drop:] - int(kinds[drop])
            cand = (core - kb[ph % L]) % N
            blocks_hit = sum(1 for b in range(0, len(cand), 100) if h100(cand[b:b + 100]) in slots)
            if blocks_hit:
                print("  dropping the repair at %d gives %d blocks" % (drop, blocks_hit), flush=True)
                report[-1]["drop"] = dict(position=int(drop), blocks=int(blocks_hit))
                report[-1]["blocks"] = int(blocks_hit)
                if blocks_hit > best["blocks"]:
                    best = dict(cell=name, L=L, blocks=int(blocks_hit), drop=int(drop))
best = max(report, key=lambda r: r["blocks"]) if report else best
json.dump({"report": report, "best": best}, open(OUT, "w"), indent=2, sort_keys=True)
print("best:", best)
