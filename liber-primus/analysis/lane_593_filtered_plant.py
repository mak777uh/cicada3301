"""Lane 593: can the ladder's climb read a plant of the tier's size, with and without the retry filter?

Lane 592 built a plant of the sealed tier's shape - periodic key, retry filter at 0.82, F interrupters, 1 810 runes - and
the climb recovered 0.0444 of it at its true length, ranking 38th of 39.  The ladder's own arms certify plants at 0.99, so
either the filter or the size is doing it, and the two have to be separated before any sealed-tier number means anything.

This lane crosses the two terms at the tier's own size: cores of 240 and 1 800 runes, lengths 6 and 12, with and without
the filter, at 128 and 1 024 restarts, three seeds each.  Certification is positional recovery of the plaintext through the
decoder's own phase path, and the answer it is after is not "does the ladder work" in general but "what does it recover
from a target shaped like the thing we are actually attacking".
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import pscreen  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_593_filtered_plant.json")
QLOG = pscreen.mixture()
SIZES = tuple(int(x) for x in (os.environ.get("LP_SIZES") or "240,1800").split(","))
LENGTHS = tuple(int(x) for x in (os.environ.get("LP_LENGTHS") or "6,12").split(","))
RESTARTS = tuple(int(x) for x in (os.environ.get("LP_RESTARTS") or "128,1024").split(","))
SEEDS = int(os.environ.get("LP_SEEDS") or 3)


def cleartext(n):
    t = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
    t = t[t != F]
    while len(t) < n:
        t = np.concatenate([t, t])
    return np.asarray(t[:n], dtype=np.int64)


def encipher(pt, L, seed, p_retry, p_f=0.0):
    """the book's mechanism, with the spliced interrupters tracked by position rather than by value

    A ciphertext rune can itself be index 0 - (p + k) reach it whenever p + k does - so stripping every zero from the
    printed stream deletes real ciphertext and desynchronises the plant by one rune per deletion.  The first version of
    this lane did exactly that and reported 0.15 recovery on plants that decode.
    """
    rs = np.random.default_rng(seed)
    key = rs.integers(0, N, size=L)
    ct, prev, j, full, spliced = [], None, 0, [], []
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and p_retry > 0 and rs.random() < p_retry:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        full.append(c)
        if p_f and rs.random() < p_f:
            spliced.append(len(full))
            full.append(F)
        j += 1
    return (np.asarray(ct, dtype=np.int64), np.asarray(full, dtype=np.int64),
            np.asarray(spliced, dtype=np.int64), key)


def recovery(ct, L, pt, restarts, seed):
    """recovery over every rotation of the climbed key: a periodic key is defined up to rotation, so comparing the
    key array itself - or decrypting with one fixed rotation - reports a correct recovery as a failure (K-INST-233)"""
    val, key = climb_batch(ct, L, QLOG, restarts=restarts, seed=seed)
    kb = np.asarray(key, dtype=np.int64)
    _v, phi, _k = decode_align(ct, kb, QLOG)
    phi = np.asarray(phi, dtype=np.int64)
    m = min(len(ct), len(pt))
    best = 0.0
    for r in range(L):
        rec = (ct[:m] - kb[(phi[:m] + r) % L]) % N
        best = max(best, float(np.mean(rec == pt[:m])))
    return best, float(val) / max(1, len(ct) - 3)


def main():
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"cells": {}}
    for n in SIZES:
        pt = cleartext(n)
        for L in LENGTHS:
            for tag, p_retry, p_f in (("no_filter", 0.0, 0.0), ("filtered_082", 0.82, 0.0),
                                      ("filtered_082_with_F", 0.82, 0.036)):
                for restarts in RESTARTS:
                    key = "n%d/L%d/%s/r%d" % (n, L, tag, restarts)
                    if key in out["cells"]:
                        continue
                    recs, pers = [], []
                    for s in range(SEEDS):
                        core, full, spliced, k = encipher(pt, L, seed=5930 + n + L + s, p_retry=p_retry, p_f=p_f)
                        ct = np.delete(full, spliced) if len(spliced) else full
                        r, per = recovery(ct, L, pt, restarts, seed=593 + L + s)
                        recs.append(r)
                        pers.append(per)
                    out["cells"][key] = dict(n=n, L=L, tag=tag, restarts=restarts, runes=int(len(ct)),
                                             doublets=int(np.sum(ct[1:] == ct[:-1])),
                                             recovery_min=round(min(recs), 4), recovery_max=round(max(recs), 4),
                                             recovery_mean=round(float(np.mean(recs)), 4),
                                             per_window=round(float(np.mean(pers)), 4), seeds=SEEDS)
                    c = out["cells"][key]
                    print("%-22s r%-5d recovery %.4f (%.4f-%.4f) per window %.4f doublets %d"
                          % ("n%d/L%d/%s" % (n, L, tag), restarts, c["recovery_mean"], c["recovery_min"],
                             c["recovery_max"], c["per_window"], c["doublets"]), flush=True)
                    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    best = {}
    for k, c in out["cells"].items():
        tag = (c["n"], c["L"], c["tag"], c["restarts"])
        best[tag] = c["recovery_mean"]
    out["verdict"] = ("at the tier's size the climb reads a filtered plant at %s and an unfiltered one at %s"
                      % ([k for k, v in best.items() if "filtered" in k[2] and v > 0.9][:3],
                         [k for k, v in best.items() if "no_filter" in k[2] and v > 0.9][:3]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
