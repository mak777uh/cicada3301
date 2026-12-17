"""Lane 969 - the pixel channel: is there an LSB payload in the renders?

Section 5b sends the search to the container, and after lanes 967-968 the only
container candidate still untested is the pixel channel itself: the ledger has no
record mentioning a least-significant-bit test. This lane measures it the way the
steganography literature measures it, rather than by eye.

The instrument is the chi-square attack of Westfeld and Pfitzmann: an LSB
*replacement* embedding drives the frequencies of the value pairs (2k, 2k+1) towards
equality, and the attack computes the probability that the observed pair histogram
is the equalised one. A page with no embedding keeps its natural asymmetry; a page
with a replacement payload loses it.

Two things make a naive reading wrong here, and both are measured rather than
assumed:

1. **The material is already re-compressed.** The published files are JPEG renders
   of a digital document (`K-EXT-50`), and JPEG quantisation itself structures the
   low bit planes. So the control cannot be "random pixels"; it has to be the same
   page through the same quantiser again, which is what a re-encode is.
2. **The bit planes are not independent of the image.** Plane 0 of a text page is
   dominated by the antialiasing of glyph edges, so its entropy has to be compared
   with the plane above it rather than with 1.0.

    python analysis/lane_969_pixel_channel.py [--pages N]
"""

import argparse
import json
import math
import os
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_969_pixel_channel.json")


def page_files():
    for sub in ("lp_ext/jpg", "lp_full"):
        d = os.path.join(tempfile.gettempdir(), sub)
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.lower().endswith((".jpg", ".png")):
                    yield "%s/%s" % (sub, name), os.path.join(d, name)


def wf_chisquare(values):
    """Westfeld-Pfitzmann: chi2 and its p-value that (2k, 2k+1) pairs are equalised."""
    from scipy.stats import chi2
    v = np.asarray(values, dtype=np.int64).ravel()
    obs = np.bincount(v, minlength=256).astype(float)
    pairs = obs[:256:2] + obs[1:256:2]            # 128 pairs
    exp = pairs / 2.0
    keep = exp > 4.0
    if keep.sum() < 8:
        return None, None
    stat = float((((obs[:256:2] - exp) ** 2) / np.where(keep, exp, 1.0))[keep].sum())
    df = int(keep.sum()) - 1
    return stat, float(chi2.sf(stat, df))


def plane_entropy(a, bit):
    p = ((a >> bit) & 1).astype(np.float64)
    q = p.mean()
    if q <= 0 or q >= 1:
        return 0.0
    return float(-(q * math.log2(q) + (1 - q) * math.log2(1 - q)))


def analyse(a):
    out = {"entropy": {("%d" % b): round(plane_entropy(a, b), 4) for b in range(4)}}
    stat, p = wf_chisquare(a)
    out["wf_chi2"] = None if stat is None else round(stat, 1)
    out["wf_p"] = None if p is None else round(p, 4)
    # bit 0 of a clean JPEG is not uniform; the ratio to bit 1 says how structured it is
    h0, h1 = plane_entropy(a, 0), plane_entropy(a, 1)
    out["h0_over_h1"] = round(h0 / h1, 3) if h1 else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=10)
    args = ap.parse_args()

    rows = []
    print("page                wf chi2    p      H(bit0) H(bit1) H0/H1   re-encoded p (control)")
    for key, path in list(page_files())[:args.pages]:
        with Image.open(path) as im:
            a = np.asarray(im.convert("L"), dtype=np.uint8)
            im2 = im.convert("L")
            tmp = os.path.join(tempfile.gettempdir(), "lp_reenc.jpg")
            im2.save(tmp, quality=92, subsampling=0)
        with Image.open(tmp) as im3:
            b = np.asarray(im3.convert("L"), dtype=np.uint8)
        r = analyse(a)
        c = analyse(b)
        rows.append({"page": key, "page_stats": r, "reencoded": c})
        print("  %-18s %8s %7s  %6s  %6s  %6s   %s" % (
            key, r["wf_chi2"], r["wf_p"], r["entropy"]["0"], r["entropy"]["1"],
            r["h0_over_h1"], c["wf_p"]), flush=True)

    ps = [r["page_stats"]["wf_p"] for r in rows if r["page_stats"]["wf_p"] is not None]
    cs = [r["reencoded"]["wf_p"] for r in rows if r["reencoded"]["wf_p"] is not None]
    verdict = ("equalised (payload signature)" if ps and min(ps) > 0.5
               else "not equalised (no LSB-replacement signature)")
    print("\npages: %d; WF p-value median %.3f (min %.3f); control median %.3f" % (
        len(rows), float(np.median(ps)) if ps else -1, float(np.min(ps)) if ps else -1,
        float(np.median(cs)) if cs else -1))
    print("reading: %s" % verdict)
    res = {"lane": "969", "rows": rows, "verdict": verdict,
           "wf_p_median": round(float(np.median(ps)), 4) if ps else None,
           "wf_p_min": round(float(np.min(ps)), 4) if ps else None,
           "control_p_median": round(float(np.median(cs)), 4) if cs else None}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
