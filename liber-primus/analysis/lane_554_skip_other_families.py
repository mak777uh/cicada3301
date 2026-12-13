"""Lane 554: the convention-robustness sweep for the cheap families.

K-INST-215 measured that the interrupter convention decides the object - a body built the way the book's solved pages say
is read at 0.178 by the instrument every lane uses, and at 1.0000 when F is skipped - and the six generator families were
then re-read with F excluded and stayed null.  The same question is open for every other family, and three of them are
cheap enough to answer now with machinery that already exists:

  prose pool     the book's own five known plaintexts as a running key, every offset, both signs (lane 548c)
  self key       every block as a key for every other block, every offset, both signs (lane 548)
  deck           Solitaire/Pontifex, 21 passphrases, two conversions, both signs, 29 offsets (lane 550)

Each keeps its own gate, rebuilt under the skip convention: F stripped from the ciphertext, and from the key text as well,
because a separator that consumes no keystream is not a symbol of the keystream either.

Pre-registered: a family is reported as surviving the convention only if its plant recovers under the stripped
construction *and* the corpus stays clear of the bar by the same margin as before.  A family whose gate fails is recorded
as convention-unreadable rather than as null.
"""
import json
import os
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402
from lane_548_selfkey import best_over_key  # noqa: E402
from lane_548c_prose_pool import main as _unused  # noqa: E402,F401  (kept so the module import path is the same)
from lane_548b_prose_keys import key_library  # noqa: E402
from lane_550_solitaire import PASSPHRASES, keystream, score_stream  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_554_skip_other_families.json")


def strip(x):
    return np.asarray([v for v in np.asarray(x) if v != F], dtype=np.int64)


def main():
    QLOG = pscreen.mixture()
    pages = l520.pages_ct()
    cores = {p: strip(v) for p, v in pages.items()}
    out = {"convention": "F consumes no keystream; stripped from ciphertext and from every key",
           "families": {}}

    # ---------------------------------------------------------------- prose pool
    lib = key_library()
    pool = strip(np.concatenate([lib[k] for k in sorted(lib)]))
    from lane_545_doublet_fingerprint import english_key
    ext = strip(english_key(1500))[1000:1200]
    idx = ext[:-3] * N ** 3 + ext[1:-2] * N ** 2 + ext[2:-1] * N + ext[3:]
    g = {}
    for key_off, sign in ((600, +1), (900, +1)):
        if key_off + len(ext) > len(pool):
            continue
        k = pool[key_off:key_off + len(ext)]
        ct = (ext + k) % N if sign == +1 else (k - ext) % N
        r = best_over_key(ct, pool, QLOG)
        g["key%d/sign%+d" % (key_off, sign)] = dict(offset=r[1], true=key_off, sign=r[2], score=round(r[0], 4),
                                                    recovered=bool(r[1] == key_off and r[2] == sign))
    ok_gate = all(v["recovered"] for v in g.values())
    ceiling = float(np.median([v["score"] for v in g.values()])) if g else -1e30
    cells = {}
    if ok_gate:
        for p, core in sorted(cores.items()):
            if len(core) < 60:
                continue
            r = best_over_key(core, pool, QLOG)
            if r[0] > -1e29:
                cells[str(p)] = dict(n=int(len(core)), score=round(r[0], 4), gap=round(ceiling - r[0], 4),
                                     offset=r[1], sign=r[2], hit=bool(r[0] >= ceiling - 0.05))
    out["families"]["prose_pool"] = dict(gate=g, gate_passed=bool(ok_gate), ceiling=round(ceiling, 4),
                                         blocks=len(cells), hits=sum(1 for v in cells.values() if v["hit"]),
                                         closest_gap=round(min([v["gap"] for v in cells.values()] or [None]), 4)
                                         if cells else None, cells=cells)
    print("prose pool : gate %s, %d blocks, %d hits, closest gap %s"
          % ("passed" if ok_gate else "FAILED", len(cells), out["families"]["prose_pool"]["hits"],
             out["families"]["prose_pool"]["closest_gap"]), flush=True)

    # ---------------------------------------------------------------- self key
    g2, ok2 = {}, True
    base = strip(l477.cleartext(2400))
    per = len(base) // 9
    slices = [base[i * per:(i + 1) * per] for i in range(9)]
    for i in range(6):
        key_i = (i + 3) % 8
        ct = (slices[i] + slices[key_i][:len(slices[i])]) % N
        best = (-1e30, None)
        for j in range(9):
            if j == i or len(slices[j]) < len(ct):
                continue
            r = best_over_key(ct, slices[j], QLOG)
            if r and r[0] > best[0]:
                best = (r[0], j)
        g2[str(i)] = dict(best_key=best[1], true_key=key_i, recovered=bool(best[1] == key_i),
                          score=round(best[0], 4))
        ok2 &= bool(best[1] == key_i)
    ceiling2 = float(np.median([v["score"] for v in g2.values()])) if g2 else -1e30
    cells2 = {}
    if ok2:
        order = sorted(cores)
        for x in order:
            ct = cores[x]
            best = (-1e30, None)
            for y in order:
                if y == x or len(cores[y]) < len(ct):
                    continue
                r = best_over_key(ct, cores[y], QLOG)
                if r and r[0] > best[0]:
                    best = (r[0], dict(key_page=y, offset=r[1], sign=r[2]))
            if best[1] is not None:
                cells2[str(x)] = dict(n=int(len(ct)), score=round(best[0], 4), gap=round(ceiling2 - best[0], 4),
                                      hit=bool(best[0] >= ceiling2 - 0.05), **best[1])
    out["families"]["self_key"] = dict(gate=g2, gate_passed=bool(ok2), ceiling=round(ceiling2, 4),
                                       blocks=len(cells2), hits=sum(1 for v in cells2.values() if v["hit"]),
                                       closest_gap=round(min([v["gap"] for v in cells2.values()] or [None]), 4)
                                       if cells2 else None, cells=cells2)
    print("self key   : gate %s, %d blocks, %d hits, closest gap %s"
          % ("passed" if ok2 else "FAILED", len(cells2), out["families"]["self_key"]["hits"],
             out["families"]["self_key"]["closest_gap"]), flush=True)

    # ---------------------------------------------------------------- deck
    pt_all = strip(l477.cleartext(2400))[:240]
    maxn = max(len(v) for v in cores.values())
    need = maxn + 40
    streams = {(c, p): keystream(p, need, c) for c in ("mod", "reject") for p in PASSPHRASES}
    g3, ok3 = {}, True
    ceil3 = -1e30
    for conv in ("mod", "reject"):
        ks = streams[(conv, "DIVINITY")]
        ct = (pt_all + ks[:len(pt_all)]) % N
        ranked = sorted(((score_stream(ct, ks2, offsets=4)[0], p) for (c2, p), ks2 in streams.items() if c2 == conv),
                        reverse=True)
        g3[conv] = dict(rank=[p for _, p in ranked].index("DIVINITY") + 1, top=round(ranked[0][0], 4))
        ok3 &= bool(g3[conv]["rank"] == 1)
        ceil3 = max(ceil3, ranked[0][0])
    cells3 = {}
    if ok3:
        for p, core in sorted(cores.items()):
            best = (-1e30, None)
            for (c2, ph), ks in streams.items():
                s = score_stream(core, ks)
                if s[1] is not None and s[0] > best[0]:
                    best = (s[0], dict(passphrase=ph, conversion=c2, offset=s[1], sign=s[2]))
            if best[1] is not None:
                cells3[str(p)] = dict(n=int(len(core)), score=round(best[0], 4), gap=round(ceil3 - best[0], 4),
                                      hit=bool(best[0] >= ceil3 - 0.05), **best[1])
    out["families"]["deck"] = dict(gate=g3, gate_passed=bool(ok3), ceiling=round(ceil3, 4), blocks=len(cells3),
                                   hits=sum(1 for v in cells3.values() if v["hit"]),
                                   closest_gap=round(min([v["gap"] for v in cells3.values()] or [None]), 4)
                                   if cells3 else None, cells=cells3)
    print("deck       : gate %s, %d blocks, %d hits, closest gap %s"
          % ("passed" if ok3 else "FAILED", len(cells3), out["families"]["deck"]["hits"],
             out["families"]["deck"]["closest_gap"]), flush=True)

    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
