"""Lane 592: the sealed C20 tier 1, read with this map's own periodic instrument.

C20 is an external blind benchmark: three LP2-shaped ciphertexts whose plaintexts were committed by hash before
publication.  Tier 1 is the one this map has an instrument for, and the disclosure says so explicitly - a periodic-keyword
Vigenere cipher, run through an LP2 doublet filter, with F interrupters, about 1 900 printed runes.

So this is a calibration with a ground truth we did not build: if the ladder reads it, the instrument is worth what the
map says it is worth on an LP2-shaped target; if it does not, the same number bounds every periodic claim here, because
the construction is handed over.

What runs: the tier's runes parsed from the transcription format, the F interrupters stripped, the core decoded by the
batched climb at lengths 2 to LP_MAXLEN, and every candidate checked against the published commitments - the checker's own
normalisation, rune indices 0-28 as two ASCII decimal digits, sha256 of the whole string and of each 100-rune block.  A
block match is a real hit and does not depend on our bar at all, which is why the checker is run on the best cells rather
than trusted to the score.

Integrity first: the tier file's sha256 is compared with the commitment before anything is read from it.
"""
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N = 29
F = 0
C20 = os.path.join(HERE, "c20")
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_592_c20_tier1.json")
MAXLEN = int(os.environ.get("LP_MAXLEN") or 40)
RESTARTS = int(os.environ.get("LP_RESTARTS") or 128)
TIER = os.environ.get("LP_TIER") or "1"


def parse(path):
    """the tier's rune indices; the word, sentence and page marks are separators, not runes"""
    txt = open(path, encoding="utf-8").read()
    idx = [gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX]
    return np.asarray(idx, dtype=np.int64), txt


def plant(n, L, seed=592, p_f=0.036, p_retry=0.82):
    """an LP2-shaped target of the tier's own kind: periodic key, the retry filter, F interrupters about as frequent"""
    import lane_583_lagscreen as l583
    t = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
    t = t[t != F]
    while len(t) < n:
        t = np.concatenate([t, t])
    pt = np.asarray(t[:n], dtype=np.int64)
    rs = np.random.default_rng(seed)
    key = rs.integers(0, N, size=L)
    ct, prev, j, full, spliced = [], None, 0, [], []
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and rs.random() < p_retry:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        full.append(c)
        if rs.random() < p_f:
            spliced.append(len(full))
            full.append(F)
        j += 1
    return (pt, np.asarray(ct, dtype=np.int64), np.asarray(full, dtype=np.int64),
            np.asarray(spliced, dtype=np.int64), key)


_QLOG = None


def qlog():
    global _QLOG
    if _QLOG is None:
        _QLOG = pscreen.mixture()
    return _QLOG


def sweep(core, n_len_max, tag, t0):
    best = {"per_window": -1e30}
    cells = {}
    for L in range(2, n_len_max + 1):
        val, key = climb_batch(core, L, qlog(), restarts=RESTARTS, seed=5920 + L)
        per = float(val) / max(1, len(core) - 3)
        cells["L%d" % L] = dict(length=L, per_window=round(per, 4), key=[int(v) for v in key])
        if per > best["per_window"]:
            best = dict(per_window=round(per, 4), length=L, key=[int(v) for v in key])
    return cells, best


def commitment_check(plain, tiers):
    """the checker's own test, run locally: whole-string hash and every 100-rune block hash"""
    s = "".join("%02d" % int(v) for v in plain)
    whole = hashlib.sha256(s.encode()).hexdigest()
    blocks = []
    for b in range(0, max(1, len(plain)), 100):
        chunk = "".join("%02d" % int(v) for v in plain[b:b + 100])
        blocks.append(hashlib.sha256(chunk.encode()).hexdigest())
    committed_blocks = set()
    for t in tiers.values():
        committed_blocks.update(t.get("block_hashes_padded") or [])
    hits = [h for h in blocks if h in committed_blocks]
    whole_ok = any(whole == t.get("plaintext_sha256") for t in tiers.values())
    return dict(whole=bool(whole_ok), blocks_matched=len(hits), blocks_total=len(blocks))


def main():
    t0 = time.time()
    tiers = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]
    path = os.path.join(C20, "tier%s.txt" % TIER)
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    committed = tiers[TIER]["cipher_file_sha256"]
    out = {"tier": TIER, "file_sha256": sha, "committed_sha256": committed, "integrity": bool(sha == committed),
           "printed_runes": int(tiers[TIER]["printed_runes"]), "cells": {}}
    print("tier %s: sha %s committed %s -> %s" % (TIER, sha[:16], committed[:16],
                                                  "match" if sha == committed else "MISMATCH"), flush=True)
    if sha != committed:
        out["verdict"] = "the tier file does not match its commitment, so nothing in it can be read"
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        print(out["verdict"])
        return 1

    if os.path.exists(OUT):
        prev = json.load(open(OUT))
        if prev.get("tier") == TIER and prev.get("integrity"):
            out["cells"] = prev.get("cells", {})
            print("resuming with %d cells already measured" % len(out["cells"]), flush=True)
    idx, _txt = parse(path)
    core = idx[idx != F]
    out["parsed_runes"] = int(len(idx))
    out["f_interrupters"] = int((idx == F).sum())
    out["core_runes"] = int(len(core))
    doubles = int(np.sum(core[1:] == core[:-1]))
    out["core_doubles"] = doubles
    out["core_doublet_rate"] = round(doubles / max(1, len(core) - 1), 5)
    print("parsed %d runes, %d F interrupters, core %d, doublets %d (%.4f %%)"
          % (len(idx), out["f_interrupters"], len(core), doubles, 100 * out["core_doublet_rate"]), flush=True)

    best = {"per_window": -1e30}
    for L in range(2, MAXLEN + 1):
        if "L%d" % L in out["cells"]:
            continue
        val, key = climb_batch(core, L, qlog(), restarts=RESTARTS, seed=5920 + L)
        per = float(val) / max(1, len(core) - 3)
        kb = np.asarray(key, dtype=np.int64)
        _v, phi, _k = decode_align(core, kb, qlog())
        plain = np.asarray([(int(c) - int(kb[int(p) % L])) % N for c, p in zip(core, phi)], dtype=np.int64)
        chk = commitment_check(plain, tiers)
        out["cells"]["L%d" % L] = dict(length=L, per_window=round(per, 4), key=[int(v) for v in kb],
                                       committed_whole=chk["whole"], blocks_matched=chk["blocks_matched"])
        if per > best["per_window"] or chk["blocks_matched"] > best.get("blocks_matched", 0):
            best = dict(per_window=round(per, 4), length=L, key=[int(v) for v in kb],
                        blocks_matched=chk["blocks_matched"], whole=chk["whole"])
        print("L=%-2d per window %8.4f  blocks matched %d/%d%s (%.0fs)"
              % (L, per, chk["blocks_matched"], chk["blocks_total"], "  WHOLE MATCH" if chk["whole"] else "",
                 time.time() - t0), flush=True)
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    if best.get("length") is None and out["cells"]:
        k = max(out["cells"], key=lambda t: out["cells"][t]["per_window"])
        best = dict(per_window=out["cells"][k]["per_window"], length=out["cells"][k]["length"],
                    key=out["cells"][k].get("key"), blocks_matched=out["cells"][k].get("blocks_matched", 0),
                    whole=out["cells"][k].get("committed_whole", False))
    out["best"] = best
    out["verdict"] = ("tier %s read at lengths 2-%d: best per window %.4f at length %d, committed blocks matched %d, "
                      "whole plaintext %s" % (TIER, MAXLEN, best["per_window"], best.get("length"),
                                              best.get("blocks_matched", 0),
                                              "MATCHED" if best.get("whole") else "not matched"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])

    if os.environ.get("LP_NO_POWER"):
        print("power arm skipped")
        return

    # the power arm: the same instrument on a target of the tier's own shape, so a null above has a number beside it
    n_plant = len(core)
    arms = {}
    for L_true in (6, 10, 18):
        pt, ct, full, spliced, key = plant(n_plant, L_true)
        core_p = np.delete(full, spliced) if len(spliced) else full
        t1 = time.time()
        cells_p, best_p = sweep(core_p, MAXLEN, "plant%d" % L_true, t1)
        kb = np.asarray(cells_p["L%d" % L_true]["key"], dtype=np.int64)
        _v, phi, _k = decode_align(core_p, kb, qlog())
        phi = np.asarray(phi, dtype=np.int64)
        m = min(len(core_p), len(pt))
        rec_best = 0.0
        for r in range(L_true):
            rec = (core_p[:m] - kb[(phi[:m] + r) % L_true]) % N
            rec_best = max(rec_best, float(np.mean(rec == pt[:m])))
        arms["L%d" % L_true] = dict(true_length=L_true, runes=int(len(core_p)),
                                    found_length=best_p["length"], found_per_window=best_p["per_window"],
                                    true_length_per_window=cells_p["L%d" % L_true]["per_window"],
                                    recovery_at_true_length=round(rec_best, 4),
                                    rank_of_true=1 + sum(1 for c in cells_p.values()
                                                         if c["per_window"] > cells_p["L%d" % L_true]["per_window"] +
                                                         1e-12),
                                    seconds=round(time.time() - t1, 1))
        print("power: plant at length %d -> found length %d (true length per window %.4f, recovery %.4f, rank %d)"
              % (L_true, best_p["length"], cells_p["L%d" % L_true]["per_window"],
                 arms["L%d" % L_true]["recovery_at_true_length"], arms["L%d" % L_true]["rank_of_true"]), flush=True)
        out["power"] = arms
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    recs = [a["recovery_at_true_length"] for a in arms.values()]
    out["verdict"] = (out["verdict"] + ". Power on plants of the same shape: recovery at the true length %s, rank %s, "
                      "so the instrument %s this class of target" %
                      (["%.4f" % r for r in recs], [a["rank_of_true"] for a in arms.values()],
                       "reads" if min(recs) >= 0.9 else "does not read"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
