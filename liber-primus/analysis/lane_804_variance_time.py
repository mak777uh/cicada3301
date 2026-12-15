"""At what scale does the clustering live? A variance-time decomposition of the doublet count.

E22 measured the clustering: gaps autocorrelated at lag 1 (+0.380, z +3.76), nothing beyond. E23 planted the two obvious causes - a strength
driven by the plaintext at word scale, and one driven by the key - and both came out at zero, because a modulation that changes within a word
averages out over the ~150 sites between two doublets. So the clustering needs variation at the scale of the *events*, and that is a
measurable claim rather than a remark.

The tool is a variance-time plot: count doublets in windows of size w, for w from 50 to 1600 sites, and compare the variance of those counts
with the variance a memory-one stream would give at the same length. Under a constant rate the counts are Poisson and the variance equals the
mean at every scale; a clustered process has variance above the mean, and *where* the excess appears says at what scale the rate moves.

  * excess at small w only: the variation is local, at the event scale - consistent with the autocorrelation and with the plants that failed;
  * excess growing with w: the variation is a slow drift, which E20 and E21 could not see because it is neither a step nor a sinusoid;
  * no excess at any w: the clustering is not in the rate at all, and the mixture has to be in the gap distribution instead.

    python3 analysis/lane_804_variance_time.py
"""
import json
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WIDTHS = (50, 100, 200, 400, 800, 1600)


def load_pages():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        L = sum(len(w) for w in words)
        if tot + L > UNSOLVED_RUNES:
            break
        pages.append(np.asarray([RUNES.index(c) for w in words for c in w], dtype=np.int64))
        tot += L
    return pages, tot


def site_vector(pages):
    out = []
    for x in pages:
        out.extend((x[1:] == x[:-1]).tolist())
    return np.asarray(out, dtype=np.int8)


def dispersion(v, w):
    """Counts of doublets in consecutive windows of w sites, and the index of dispersion (variance over mean)."""
    n = len(v) // w
    if n < 4:
        return None
    counts = v[: n * w].reshape(n, w).sum(axis=1).astype(np.float64)
    m = float(counts.mean())
    if m <= 0:
        return None
    return {"windows": int(n), "mean": round(m, 3), "var": round(float(counts.var(ddof=1)), 3),
            "index_of_dispersion": round(float(counts.var(ddof=1) / m), 3)}


def chain_sites(lens, q, rng):
    ev, off = [], 0
    for L in lens:
        x = np.empty(L + 1, dtype=np.int64)
        x[0] = rng.integers(0, N)
        for i in range(1, L + 1):
            if rng.random() < q:
                x[i] = x[i - 1]
            else:
                v = int(rng.integers(0, N - 1))
                x[i] = v if v < x[i - 1] else v + 1
        vec = np.zeros(L, dtype=np.int8)
        vec[np.flatnonzero(x[1:] == x[:-1])] = 1
        ev.append(vec)
        off += L + 1
    return np.concatenate(ev)


def main():
    pages, tot = load_pages()
    v = site_vector(pages)
    obs = {}
    for w in WIDTHS:
        d = dispersion(v, w)
        if d:
            obs[w] = d
    rng = np.random.default_rng(17)
    lens = [len(x) - 1 for x in pages]
    sims = {w: [] for w in WIDTHS}
    for _ in range(200):
        sv = chain_sites(lens, 86 / 12901.0, rng)
        for w in WIDTHS:
            d = dispersion(sv, w)
            if d:
                sims[w].append(d["index_of_dispersion"])
    out = {"corpus": {"pages": len(pages), "runes": tot, "sites": int(len(v)), "doublets": int(v.sum())},
           "widths": list(WIDTHS), "observed": {str(w): obs.get(w) for w in WIDTHS}, "null": {}, "z": {}}
    for w in WIDTHS:
        arr = np.asarray(sims[w])
        if arr.size and str(w) in out["observed"] and out["observed"][str(w)]:
            mu, sd = float(arr.mean()), float(arr.std())
            out["null"][str(w)] = {"mean": round(mu, 3), "sd": round(sd, 3),
                                   "p95": round(float(np.percentile(arr, 95)), 3)}
            z = (out["observed"][str(w)]["index_of_dispersion"] - mu) / sd if sd else 0.0
            out["z"][str(w)] = round(z, 2)
    zs = out["z"]
    scale = [int(w) for w in WIDTHS if str(w) in zs and zs[str(w)] > 3.0]
    out["verdict"] = {
        "scales_beyond_3sigma": scale,
        "statement": (
            ("The excess is at the small scales only (%s sites): the rate varies locally, at the spacing between doublets, and not as a drift. "
             "That is consistent with E22's lag-1-only autocorrelation and it explains why E23's word-scale and key-scale plants came out at "
             "zero - a modulation that changes within a word averages out between events. It also rules out a slow drift, which would put the "
             "excess at the widest windows instead." % ", ".join(str(s) for s in scale))
            if (scale and max(scale) <= 400) else
            ("The excess grows with the window (%s sites): the rate drifts slowly, which is neither a step (E20) nor a sinusoid (E21) and is "
             "therefore exactly the shape those two could not see. That reopens the change-point question at a different resolution."
             % ", ".join(str(s) for s in scale))
            if (scale and max(scale) >= 800) else
            ("No window shows an excess beyond three sigma (z values %s), so the clustering is not in the rate at any scale measured. The "
             "mixture has to be in the gap distribution itself - a renewal process with a heavier tail than geometric - and that is a different "
             "object from a varying strength." % ", ".join("%s:%+.1f" % (k, val) for k, val in zs.items()))
            if not scale else
            "Mixed: excess at %s, which is worth reading one window at a time rather than summarising." % ", ".join(str(s) for s in scale)),
    }
    open(os.path.join(HERE, "lane_804_variance_time.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
