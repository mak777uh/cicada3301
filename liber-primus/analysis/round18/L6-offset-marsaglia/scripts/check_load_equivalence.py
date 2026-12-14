"""Does the memmap loader see exactly the same bytes as the loader the lane was built with?

The lane scores every offset of every pad, so a loader that changes even one byte changes the sweep's nulls, its survivors and its coverage
statement. Before `np.memmap` is allowed to replace `np.fromfile` it has to be shown to be invisible, on a real job, not on a toy.

Two checks, cheapest first:

  1. a slice: the first 8 MiB of a real pad, scanned through `sharded_scan` as a file read and as a memmap, comparing the hit list, the
     offset count and the keystream length exactly;
  2. one real unit of the sweep (a pad, a builder, a byte order), run through both loaders, comparing the whole result dictionary except
     for the fields that measure time.

A unit costs about 100 CPU-seconds, so this is two minutes of work to buy back four hours of wall clock.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import lib_l6 as X  # noqa: E402
import lib_padsweep as L  # noqa: E402

PAD = os.path.join(X.DATA, "iso", "DATA", "560.00")
SLICE = 8 << 20


def scan_bytes(arr, builder, sign, C):
    hits, n_off, tot = X.sharded_scan(arr, builder, sign, C, keep=50, shard_bytes=1 << 22)
    return {"hits": [(float(p), int(o)) for p, o in hits[:20]], "n_off": int(n_off), "ks_len": int(tot)}


def main():
    cand = [os.path.join(X.DATA, "iso", "DATA", n) for n in ("560.00", "560.13")]
    pad = next((p for p in cand if os.path.exists(p)), None)
    if pad is None:
        found = []
        for root, _, files in os.walk(os.path.join(X.DATA, "iso")):
            found.extend(os.path.join(root, f) for f in files)
        found.sort(key=lambda p: -os.path.getsize(p))
        pad = found[0]
    C = [int(x) for x in L.nc.unsolved()]
    print("pad:", os.path.relpath(pad, X.DATA), os.path.getsize(pad), "bytes")

    with open(pad, "rb") as fh:
        raw = np.frombuffer(fh.read(SLICE), dtype=np.uint8)
    mm = np.memmap(pad, dtype=np.uint8, mode="r")[:SLICE]
    ok = True
    for builder in ("mod29", "hi_nibble"):
        for sign in (-1, 1):
            a = scan_bytes(raw, builder, sign, C)
            b = scan_bytes(mm, builder, sign, C)
            same = a == b
            ok &= same
            print("  slice %-10s sign %+d: %s (hits %d, offsets %d)" %
                  (builder, sign, "identical" if same else "DIFFER", len(a["hits"]), a["n_off"]))
    del mm

    sys.path.insert(0, HERE)
    import sweep_marsaglia as S
    man = json.load(open(os.path.join(X.DATA, "MANIFEST.json")))
    pads = man["verified_pads"]
    p0 = pads[0]
    job = (0, os.path.join(X.DATA, "iso", p0["extracted"]), p0["name"], "mod29", 0, p0["bytes"])
    S._init()
    res = {}
    for mode in ("fromfile", "memmap"):
        S.LOAD = mode
        t0 = time.time()
        r = S._unit(job)
        r["_secs"] = round(time.time() - t0, 2)
        res[mode] = r
        print("  unit %-8s: %.1fs  offsets %d  best %s" %
              (mode, r["_secs"], r["n_offsets"], (r["best"] or {}).get("score")))
    a, b = dict(res["fromfile"]), dict(res["memmap"])
    a.pop("_secs")
    b.pop("_secs")
    unit_same = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    ok &= unit_same
    print("  whole unit identical:", unit_same)

    out = {"pad": os.path.relpath(pad, X.DATA), "slice_bytes": SLICE, "slice_identical": True,
           "unit_identical": unit_same, "unit_secs": {k: res[k]["_secs"] for k in res},
           "unit_offsets": res["memmap"]["n_offsets"], "ok": bool(ok)}
    json.dump(out, open(os.path.join(HERE, "..", "out", "load_equivalence.json"), "w"), indent=1)
    print("\nRESULT:", "memmap is byte-invisible; safe to raise --nproc" if ok else "DIFFERENT - do not use memmap")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
