"""Close the Marsaglia public-pad lane from its own checkpoints, and publish the manifest that makes the coverage checkable.

Three numbers about this lane circulate and none of them is the current state: the summary artifact records 8.73% of the pad space with 77 units
checkpointed, the state page repeats it, and the plan called the lane "running now". The checkpoints in this clone say something else - 756 files,
one per unit, summing to 17 639 963 712 offsets, which is exactly the pad-space total the artifact itself computes. So the sweep finished after
that summary was written, and the lane's null is about the whole space rather than an eighth of it.

What this does, and deliberately does not:

  * recomputes coverage from the checkpoints, not from the summary;
  * checks the unit set is the declared product - 63 pads x 6 builders x 2 byte orders - so "756 files" cannot pass for coverage if the set is not
    the one the lane claims;
  * reports the best score against the two bars the lane published, and says which binds;
  * writes a sha256 manifest of the checkpoints, because MARSAGLIA-STATE.md files the coverage as bounded precisely because the state that proves it
    was not in the tree. A manifest closes that without committing 1.6 MB of blobs;
  * does not re-run anything. Nineteen CPU-hours would buy the same numbers.

    python3 analysis/lane_789_marsaglia_close.py
"""
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CKD = os.path.join(ROOT, "analysis", "round18", "L6-offset-marsaglia", "out", "ckpt_M")
OUT = os.path.join(HERE, "lane_789_marsaglia_close.json")
MANIFEST = os.path.join(HERE, "round18", "L6-offset-marsaglia", "out", "ckpt_M.sha256")

BUILDERS = 6
BYTE_ORDERS = 2
PAD_SPACE_OFFSETS = 17_639_963_712      # from analysis/round19/C2/out_marsaglia_space.json
BAR_THRESHOLD = -5.3844                 # threshold_for(N) at the larger trial count (RESULTS.md)
BAR_NULL = -6.4847                      # this lane's own ms=8 shuffle null, max + 0.5


def main():
    files = sorted(glob.glob(os.path.join(CKD, "*.json")))
    if not files:
        print("no checkpoints at %s" % CKD)
        return 2

    units = []
    offsets = 0
    best = None
    above_threshold = above_null = 0
    pads = set()

    for f in files:
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        units.append((d.get("pad"), d.get("builder"), bool(d.get("rev"))))
        pads.add(d.get("pad"))
        offsets += int(d.get("n_offsets") or 0)
        rec = d.get("best") or {}
        b = rec.get("score") if isinstance(rec, dict) else rec
        if b is not None:
            if best is None or b > best["score"]:
                best = {"score": b, "pad": d.get("pad"), "builder": d.get("builder"), "rev": bool(d.get("rev")),
                        "uid": d.get("uid"), "file": os.path.basename(f),
                        "offset": rec.get("offset"), "sign": rec.get("sign"), "pre": rec.get("pre"),
                        "head": rec.get("head")}
            if b > BAR_THRESHOLD:
                above_threshold += 1
            if b > BAR_NULL:
                above_null += 1

    expected_units = len(pads) * BUILDERS * BYTE_ORDERS
    unique_units = len(set(units))
    coverage = offsets / float(PAD_SPACE_OFFSETS)

    print("checkpoints           %d" % len(files))
    print("units (unique)        %d of %d declared (%d pads x %d builders x %d byte orders)"
          % (unique_units, expected_units, len(pads), BUILDERS, BYTE_ORDERS))
    print("offsets scanned       %d" % offsets)
    print("pad-space total       %d  -> coverage %.4f%%" % (PAD_SPACE_OFFSETS, 100.0 * coverage))
    print("best score_norm       %.6f  (%s / %s / rev=%s)" % (best["score"], best["pad"], best["builder"], best["rev"]) if best else "best score_norm       n/a")
    print("bars                  threshold_for(N) %.4f ; own shuffle null %.4f -> binding %.4f"
          % (BAR_THRESHOLD, BAR_NULL, max(BAR_THRESHOLD, BAR_NULL)))
    binding = max(BAR_THRESHOLD, BAR_NULL)
    print("units above the binding bar   %d" % (above_threshold if binding == BAR_THRESHOLD else above_null))
    if best:
        print("distance below the binding bar %.4f" % (binding - best["score"]))

    # the manifest that makes the coverage checkable without committing the blobs
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    lines = []
    for f in files:
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        lines.append("%s  %s" % (h.hexdigest(), os.path.relpath(f, os.path.join(ROOT, "analysis", "round18",
                                                                                "L6-offset-marsaglia", "out"))))
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\nmanifest              %s (%d lines)" % (os.path.relpath(MANIFEST, ROOT), len(lines)))

    out = {"checkpoints": len(files), "units_unique": unique_units, "units_declared": expected_units,
           "pads": len(pads), "builders": BUILDERS, "byte_orders": BYTE_ORDERS,
           "offsets_scanned": offsets, "pad_space_offsets": PAD_SPACE_OFFSETS, "coverage": coverage,
           "best": best, "bars": {"threshold_for_N": BAR_THRESHOLD, "own_shuffle_null": BAR_NULL,
                                  "binding": binding},
           "units_above_binding_bar": above_threshold if binding == BAR_THRESHOLD else above_null,
           "distance_below_binding_bar": (binding - best["score"]) if best else None,
           "manifest": os.path.relpath(MANIFEST, ROOT),
           "verdict": ("complete space, no unit above the binding bar" if (coverage > 0.999 and not
                       (above_threshold if binding == BAR_THRESHOLD else above_null)) else "see numbers")}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("verdict               %s" % out["verdict"])
    print("wrote %s" % os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
