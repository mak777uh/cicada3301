"""Lane 972 - the chroma components: the place a payload would actually go.

Lane 971 closed the coefficient domain for LSB-replacement payloads above about
6 kB, on the luma component, and named three residuals: payloads below that size,
matrix-encoded and spread-spectrum schemes, and **the chroma components, which it
did not read at all**. The last one is the cheapest and the most obvious place to
hide something, because the eye is least sensitive to colour detail: a payload in
Cb or Cr survives exactly what a payload in Y would, and would be invisible to the
luma test by construction.

Same instrument, calibrated the same way: the mean pair imbalance over (2k, 2k+1),
per sign, with synthetic payloads planted into each component to show where the
detector fires, then the pages themselves.

    python analysis/lane_972_chroma.py [--pages N]
"""

import argparse
import json
import os
import sys
import tempfile

import numpy as np
import jpeglib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_972_chroma.json")
sys.path.insert(0, HERE)
import lane_971_dct_coefficients as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=10)
    args = ap.parse_args()

    rng = np.random.default_rng(23)
    tmp = os.path.join(tempfile.gettempdir(), "lp_chroma_plant.jpg")
    rows = []
    print("page                Cb: page / plant20k / plant80k   Cr: page / plant20k / plant80k   Cb size")
    for key, path in list(L.page_files())[:args.pages]:
        d = jpeglib.read_dct(path)
        out = {}
        for name in ("Cb", "Cr"):
            comp = getattr(d, name)
            if comp is None:
                continue
            page_b = L.imbalance(L.ac_values(comp))
            plants = []
            for nbits in (20000, 80000):
                bits = rng.integers(0, 2, nbits).tolist()
                planted = L.embed(comp, bits)
                setattr(d, name, planted)
                d.write_dct(tmp)
                d2 = jpeglib.read_dct(tmp)
                plants.append(L.imbalance(L.ac_values(getattr(d2, name))))
                setattr(d, name, comp)
            out[name] = {"page": None if page_b is None else round(page_b, 4),
                         "plant20k": None if plants[0] is None else round(plants[0], 4),
                         "plant80k": None if plants[1] is None else round(plants[1], 4)}
        if "Cb" not in out:
            continue
        rows.append({"page": key, **out})
        print("  %-18s %8.4f %8.4f %8.4f   %8.4f %8.4f %8.4f" % (
            key, out["Cb"]["page"] or -1, out["Cb"]["plant20k"] or -1, out["Cb"]["plant80k"] or -1,
            out["Cr"]["page"] or -1, out["Cr"]["plant20k"] or -1, out["Cr"]["plant80k"] or -1),
            flush=True)

    for name in ("Cb", "Cr"):
        vals = [r[name]["page"] for r in rows if r[name]["page"] is not None]
        p20 = [r[name]["plant20k"] for r in rows if r[name]["plant20k"] is not None]
        p80 = [r[name]["plant80k"] for r in rows if r[name]["plant80k"] is not None]
        print("%s: pages mean %.4f (min %.4f, max %.4f); plant 20k %.4f; plant 80k %.4f" % (
            name, float(np.mean(vals)), float(np.min(vals)), float(np.max(vals)),
            float(np.mean(p20)) if p20 else -1, float(np.mean(p80)) if p80 else -1))
    res = {"lane": "972", "rows": rows,
           "summary": {name: {
               "pages_mean": float(np.mean([r[name]["page"] for r in rows if r[name]["page"] is not None])),
               "plant20k_mean": float(np.mean([r[name]["plant20k"] for r in rows if r[name]["plant20k"] is not None])),
               "plant80k_mean": float(np.mean([r[name]["plant80k"] for r in rows if r[name]["plant80k"] is not None])),
           } for name in ("Cb", "Cr")}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
