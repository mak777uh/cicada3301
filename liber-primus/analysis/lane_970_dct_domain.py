"""Lane 970 - the DCT domain: the one carrier a first-generation render can still hold.

Lane 969 closed the spatial channel and named the residual in its own record: the
published pages are first-generation Ghostscript renders with a custom quantiser
(`K-EXT-50`), not re-saves, so a payload written into the JPEG's *coefficients* would
survive intact and would be invisible to any pixel-domain test. This lane measures
that domain with the two instruments it deserves:

    first generation   a file that came straight out of the encoder has block
                       coefficients that sit on the quantiser's grid to within
                       rounding; a re-save drifts off it. The mean distance of the
                       normalised coefficient from its nearest integer is therefore a
                       direct test of the provenance claim, measured on the file
                       rather than inferred from its markers.

    pair equalisation   LSB-style embedding in coefficients (JSteg and its relatives)
                       drives the histogram of AC values towards equal frequencies
                       inside the pairs (2k, 2k+1), exactly as it does in the spatial
                       domain, so the same chi-square attack applies - one domain down.

The control is a re-save of the same page at quality 92, where the grid test must
fail and the pair test must not improve: a detector that cannot tell a first
generation from a re-save is not measuring the domain at all.

    python analysis/lane_970_dct_domain.py [--pages N]
"""

import argparse
import json
import math
import os
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy.fft import dctn
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_970_dct_domain.json")

# JPEG zigzag position -> natural (row-major) index, Annex K of the standard
ZIGZAG = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48,
          41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15,
          23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]


def page_files():
    for sub in ("lp_ext/jpg", "lp_full"):
        d = os.path.join(tempfile.gettempdir(), sub)
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.lower().endswith((".jpg", ".png")):
                    yield "%s/%s" % (sub, name), os.path.join(d, name)


def quant_natural(im):
    q = im.quantization
    table = q.get(0) or list(q.values())[0]
    out = np.zeros(64, dtype=np.float64)
    for k, v in enumerate(table[:64]):
        out[ZIGZAG[k]] = float(v)
    return out.reshape(8, 8)


def coefficients(a, Q):
    h, w = (a.shape[0] // 8) * 8, (a.shape[1] // 8) * 8
    patch = a[:h, :w].astype(np.float64) - 128.0
    blocks = patch.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)
    coef = dctn(blocks, type=2, norm="ortho", axes=(1, 2)) / Q   # scipy's ortho DC equals the JPEG DC
    return coef


def grid_distance(coef):
    flat = coef.reshape(-1)
    return float(np.mean(np.abs(flat - np.round(flat))))


def pair_test(coef):
    """chi-square on AC pairs (2k, 2k+1), the coefficient-domain form of the LSB attack"""
    c = np.round(coef).astype(np.int64).reshape(-1, 64)[:, 1:].ravel()
    c = c[(c > -34) & (c < 34)]
    vals, counts = np.unique(c, return_counts=True)
    d = dict(zip(vals.tolist(), counts.tolist()))
    keys = [k for k in range(1, 34) if k in d or -k in d]
    obs, exp = [], []
    for k in keys:
        o = np.array([d.get(k, 0), d.get(k + 1, 0)], dtype=float)
        obs.append(o)
        exp.append(np.full(2, o.mean()))
    if len(obs) < 4:
        return None, None
    obs = np.concatenate(obs)
    exp = np.concatenate(exp)
    m = exp > 4
    if m.sum() < 8:
        return None, None
    stat = float((((obs - exp) ** 2) / np.where(m, exp, 1.0))[m].sum())
    return stat, float(chi2.sf(stat, int(m.sum()) - len(obs) // 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=6)
    args = ap.parse_args()

    rows = []
    print("page                mean|D-near|  pair chi2   p     same page re-saved: mean|D-near|  p")
    for key, path in list(page_files())[:args.pages]:
        with Image.open(path) as im:
            a = np.asarray(im.convert("L"), dtype=np.uint8)
            Q = quant_natural(im)
            im.convert("L").save(os.path.join(tempfile.gettempdir(), "lp_rs.jpg"),
                                 quality=92, subsampling=0)
        with Image.open(os.path.join(tempfile.gettempdir(), "lp_rs.jpg")) as im2:
            b = np.asarray(im2.convert("L"), dtype=np.uint8)
            Q2 = quant_natural(im2)
        c1, c2 = coefficients(a, Q), coefficients(b, Q2)
        g1, g2 = grid_distance(c1), grid_distance(c2)
        s1, p1 = pair_test(c1)
        s2, p2 = pair_test(c2)
        rows.append({"page": key, "grid_distance": round(g1, 4), "wf_chi2": None if s1 is None else round(s1, 1),
                     "wf_p": None if p1 is None else round(p1, 4),
                     "control_grid_distance": round(g2, 4),
                     "control_p": None if p2 is None else round(p2, 4),
                     "quant_min": float(Q.min()), "quant_max": float(Q.max())})
        print("  %-18s %10.4f %10s %6s   %16.4f %6s" % (
            key, g1, rows[-1]["wf_chi2"], p1, g2, p2), flush=True)

    gs = [r["grid_distance"] for r in rows]
    cg = [r["control_grid_distance"] for r in rows]
    ps = [r["wf_p"] for r in rows if r["wf_p"] is not None]
    print("\nmean grid distance: files %.4f, re-saves %.4f (a first generation sits near 0.25, "
          "a re-save climbs off the grid)" % (float(np.mean(gs)), float(np.mean(cg))))
    if ps:
        print("pair test p: median %.4f, min %.4f, max %.4f" % (
            float(np.median(ps)), float(np.min(ps)), float(np.max(ps))))
    res = {"lane": "970", "rows": rows,
           "mean_grid_distance": round(float(np.mean(gs)), 4),
           "mean_control_grid_distance": round(float(np.mean(cg)), 4),
           "pair_p_median": round(float(np.median(ps)), 4) if ps else None,
           "pair_p_min": round(float(np.min(ps)), 4) if ps else None,
           "pair_p_max": round(float(np.max(ps)), 4) if ps else None}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
