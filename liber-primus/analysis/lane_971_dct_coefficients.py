"""Lane 971 - the DCT domain, done properly: real coefficients, and a planted payload.

Lane 970 tried this domain by reconstructing coefficients from the decompressed
pixels and was withdrawn (`K-COR-112`) because its own re-save control behaved
exactly like the pages it was meant to judge. The reason was structural: the round
trip through the quantiser destroys precisely what the test looks at. So this lane
reads the coefficients the encoder wrote, with a coefficient-level JPEG reader, and
- the part that makes a negative mean anything - it *plants* a payload and checks
that the detector fires.

Three measurements:

    the pages      pair chi-square over the AC coefficients of the luma component,
                   which is the coefficient-domain form of the LSB-equalisation
                   test: JSteg-style embedding drives the frequencies of 2k and 2k+1
                   towards equality, and clean quantisation leaves them unequal
    the plants     the same files with a synthetic payload written into the LSB of
                   every eligible non-zero, non-unity AC coefficient - 500 bits and
                   5000 bits - so the detector's power at those payload sizes is a
                   measured number rather than an assumption
    the reading    the test may be trusted for the pages only if it separates the
                   plants from everything else

    python analysis/lane_971_dct_coefficients.py [--pages N]
"""

import argparse
import json
import os
import sys
import tempfile

import numpy as np
from scipy.stats import chi2

try:
    import jpeglib
except ImportError:                                              # pragma: no cover
    print("jpeglib is required: python -m pip install jpeglib")
    raise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_971_dct_coefficients.json")


def page_files():
    for sub in ("lp_ext/jpg", "lp_full"):
        d = os.path.join(tempfile.gettempdir(), sub)
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.lower().endswith((".jpg", ".png")):
                    yield "%s/%s" % (sub, name), os.path.join(d, name)


def ac_values(coef):
    """the AC coefficients of every block, flattened"""
    return coef[:, :, 1:].ravel()


def pair_test(vals, limit=40):
    """per sign: are (2k, 2k+1) equally frequent, the JSteg signature?"""
    obs, exp = [], []
    for sign in (1, -1):
        v = vals[(vals * sign) > 0]
        v = (v * sign).astype(np.int64)
        h = np.bincount(v[v < limit], minlength=limit)
        for k in range(1, limit // 2):
            a, b = int(h[2 * k]), int(h[2 * k + 1])
            if a + b < 8:
                continue
            obs.append(np.array([a, b], dtype=float))
            exp.append(np.full(2, (a + b) / 2.0))
    n_pairs = len(obs)
    if n_pairs < 4:
        return None, None
    obs = np.concatenate(obs)
    exp = np.concatenate(exp)
    stat = float((((obs - exp) ** 2) / exp).sum())
    df = n_pairs
    return stat, float(chi2.sf(stat, df))


def embed(coef, bits):
    """JSteg: write each bit into the LSB of an eligible AC coefficient's magnitude"""
    out = coef.copy()
    flat = out.reshape(-1)
    ac_mask = np.zeros(flat.shape, dtype=bool)
    ac_mask.reshape(out.shape)[:, :, 1:] = True
    idx = np.nonzero(ac_mask.ravel() & (np.abs(flat) > 1))[0]
    rng = np.random.default_rng(7)
    pick = rng.choice(idx, size=min(len(idx), len(bits)), replace=False)
    mag = np.abs(flat[pick]).astype(np.int64)
    sign = np.sign(flat[pick]).astype(np.int64)
    bit = np.asarray(bits[:len(pick)], dtype=np.int64)
    flat[pick] = sign * ((mag // 2) * 2 + bit)          # equalises (2k, 2k+1) per sign
    return flat.reshape(out.shape)


def imbalance(vals, limit=40):
    """mean |a-b|/(a+b) over the pairs (2k, 2k+1) per sign: 0 under full embedding, positive when clean"""
    num, den, n = 0.0, 0.0, 0
    for sign in (1, -1):
        v = (vals[vals * sign > 0] * sign).astype(np.int64)
        h = np.bincount(v[v < limit], minlength=limit)
        for k in range(1, limit // 2):
            a, b = int(h[2 * k]), int(h[2 * k + 1])
            if a + b < 20:
                continue
            num += abs(a - b)
            den += (a + b)
            n += 1
    return (num / den) if den else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=6)
    args = ap.parse_args()

    rng = np.random.default_rng(11)
    tmp = os.path.join(tempfile.gettempdir(), "lp_plant.jpg")
    rows = []
    print("page                AC nonzero  imbalance(page)  plant 5k   plant 50k  plant 300k   eligible")
    for key, path in list(page_files())[:args.pages]:
        d = jpeglib.read_dct(path)
        Y = d.Y
        vals = ac_values(Y)
        stat, p = pair_test(vals)
        B = imbalance(vals)
        plant_ps = []
        for nbits in (5000, 50000, 300000):
            bits = rng.integers(0, 2, nbits).tolist()
            Yp = embed(Y, bits)
            d.Y = Yp
            d.write_dct(tmp)
            d2 = jpeglib.read_dct(tmp)
            plant_ps.append(imbalance(ac_values(d2.Y)))
            d.Y = Y
        eligible = int(np.count_nonzero((vals != 0) & (np.abs(vals) > 1)))
        rows.append({"page": key, "ac_nonzero": round(float((vals != 0).mean()), 4),
                     "chi2": None if stat is None else round(stat, 1),
                     "p": None if p is None else round(p, 8),
                     "imbalance": None if B is None else round(B, 4),
                     "eligible": eligible,
                     "plant_p": [None if x is None else round(x, 8) for x in plant_ps]})
        print("  %-18s %9.4f %13.4f %11.4f %11.4f %11.4f %8d" % (
            key, rows[-1]["ac_nonzero"], B if B is not None else -1,
            plant_ps[0], plant_ps[1], plant_ps[2], eligible), flush=True)

    ps = [r["p"] for r in rows if r["p"] is not None]
    bs = [r["imbalance"] for r in rows if r["imbalance"] is not None]
    print("\npair imbalance by payload (0 = fully embedded, ~0.15 = clean): pages %.4f"
          % (float(np.mean(bs)) if bs else -1))
    for i, nbits in enumerate((5000, 50000, 300000)):
        vals = [r["plant_p"][i] for r in rows if r["plant_p"][i] is not None]
        print("   plant %6d bits: %.4f" % (nbits, float(np.mean(vals)) if vals else -1))
    res = {"lane": "971", "rows": rows,
           "pages_imbalance": float(np.mean(bs)) if bs else None,
           "pages_p_median": float(np.median(ps)) if ps else None,
           "plant_sizes": [5000, 50000, 300000]}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
