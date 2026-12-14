"""Push the block count from 11 towards 19: polish the key between decodes, and shrink the interrupter rate.

Eleven of nineteen committed blocks already follow from decoding the printed runes with the model free to decide which F
runes are interrupters.  The key cannot be far wrong when eleven 100-rune blocks hash exactly, so what remains is local: the
positions where the phase path takes a wrong branch and drags the rest of its block with it.

Two levers, applied together.  First, the interrupter rate: eleven blocks came at p_f = 0.005, so the tier has almost no
interrupters - the standing convention of treating all 79 printed F runes as nulls was deleting real plaintext.  Second, the
key: with the alignment fixed, each key rune has a single best value over the alphabet, so polish-then-redecode should ratchet
the reading towards the generator.  Reported after every round: blocks matched, quadgram score, and which blocks are still
missing.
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
from lp import score as _score  # noqa: E402
from lane_503_em_climb import decode_align, polish  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
Q = _score.default()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
d = json.load(open(os.path.join(HERE, "lane_618_tier1_r1024.json")))
cells = d["cells"]
name = max(cells, key=lambda k: cells[k]["per_window"])
key0 = np.asarray(cells[name]["key"], dtype=np.int64)


def blocks_of(seq):
    hits = []
    for b in range(0, len(seq), 100):
        h = hashlib.sha256("".join("%02d" % int(v) for v in seq[b:b + 100]).encode()).hexdigest()
        if h in slots:
            hits.append(b // 100)
    return hits


def evaluate(cipher, key, p_f, p_drop):
    _s, phi, kind = decode_align(cipher, key, QLOG, p_f=p_f, p_drop=p_drop)
    plain = (cipher - key[phi]) % N
    keep = np.asarray([k != "F" for k in kind])
    seq = plain[keep]
    hits = blocks_of(seq)
    whole = hashlib.sha256("".join("%02d" % int(v) for v in seq).encode()).hexdigest() == com["plaintext_sha256"]
    text = "".join(gp.IDX_TO_TRANS[int(v)] for v in seq)
    return dict(seq=seq, text=text, kind=kind, phi=phi, hits=hits, whole=bool(whole),
                score=float(Q.score_norm(text)), interrupters=int((~keep).sum()),
                skips=int(sum(1 for k in kind if k == "double")))


best = None
for p_f in (0.001, 0.002, 0.005, 0.008):
    for p_drop in (0.005, 0.01, 0.02, 0.03):
        key = key0.copy()
        for rnd in range(4):
            r = evaluate(full, key, p_f, p_drop)
            print("p_f %.3f p_drop %.3f round %d: blocks %2d %s whole %-5s score %.3f int %d skips %d"
                  % (p_f, p_drop, rnd, len(r["hits"]), r["hits"], r["whole"], r["score"], r["interrupters"],
                     r["skips"]))
            if best is None or (len(r["hits"]), r["score"]) > (len(best["hits"]), best["score"]):
                best = dict(r, p_f=p_f, p_drop=p_drop, key=key.copy(), round=rnd)
            key = polish(full, key, QLOG, r["phi"], r["kind"])
            if r["whole"]:
                break

print("\nbest: blocks %d %s of %d, whole %s, score %.3f at p_f %.3f p_drop %.3f round %d, key %s"
      % (len(best["hits"]), best["hits"], (len(best["seq"]) + 99) // 100, best["whole"], best["score"],
         best["p_f"], best["p_drop"], best["round"], best["key"].tolist()))
missing = [b for b in range((len(best["seq"]) + 99) // 100) if b not in best["hits"]]
print("missing blocks:", missing)
out = os.path.join(C20, "tier1_read_lane626.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in best["seq"]))
open(os.path.join(C20, "tier1_read_lane626_latin.txt"), "w", encoding="utf-8").write(best["text"])
print("wrote %s (%d runes)" % (out, len(best["seq"])))
json.dump({"blocks": len(best["hits"]), "hits": best["hits"], "missing": missing, "whole": best["whole"],
           "score": best["score"], "p_f": best["p_f"], "p_drop": best["p_drop"], "round": best["round"],
           "key": best["key"].tolist(), "artifact": out},
          open(os.path.join(HERE, "lane_626_polish_blocks.json"), "w"), indent=1)
print("wrote lane_626_polish_blocks.json")
