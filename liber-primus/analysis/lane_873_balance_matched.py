"""Lane 873 - local evenness, with the marginal fitted the same way on every sample, and two keystream models.

Lane 872 reported that the book is flatter than chance at every scale. Most of that was two artefacts stacked: the reference marginal was fitted on
the same runes being tested (which deflates the statistic by about 1 - L/n), and the plants were scored against the *corpus* marginal while carrying
their own. This lane removes both by fitting the marginal on each sample separately and comparing like with like, then puts the corpus between two
concrete models of the keystream:

  * **OTP-class**: English plaintext (the solved pages, tiled) plus an independent uniform key plus the anti-doublet filter.
  * **deck**: the same plaintext plus a keystream that is a random permutation of all 29 runes repeated - a shuffled deck, the natural "balanced" key,
    and the one mechanism that would make the ciphertext more even than chance.

Statistic: the mean over non-overlapping windows of length L of the monogram chi-square against the *sample's own* marginal, for L = 250 ... 3000.
Both plants and the corpus are computed identically, so any difference between the models is real and any agreement is meaningful.

    python3 analysis/lane_873_balance_matched.py          (~3 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_859_repaired_read as m859  # noqa: E402

N = 29
SCALES = (250, 500, 1000, 2000, 3000)
REPS = 12


def spectrum(a, scales=SCALES):
    a = np.asarray(a, dtype=np.int64)
    ref = np.bincount(a, minlength=N).astype(float)
    ref /= ref.sum()
    out = {}
    for L in scales:
        vals = []
        for s in range(0, len(a) - L + 1, L):
            c = np.bincount(a[s:s + L], minlength=N).astype(float)
            vals.append(float((((c - L * ref) ** 2) / (L * ref)).sum()))
        out[L] = round(float(np.mean(vals)), 2)
    return out


def filtered(p, key, rng, supp=0.8075):
    """c_i = p_i + k_i mod 29, with the repair: if the result repeats the previous rune, redraw the key and advance it."""
    p = np.asarray(p, dtype=np.int64)
    k = np.asarray(key, dtype=np.int64)
    n = len(p)
    out = np.empty(n, dtype=np.int64)
    prev = -1
    j = 0
    for i in range(n):
        tries = 0
        while True:
            c = int((p[i] + k[j % len(k)]) % N)
            if c != prev or rng.random() >= supp or tries > 40:
                break
            j += 1
            tries += 1
        out[i] = c
        prev = c
        j += 1
    return out


def deck(n, rng):
    k = np.empty(n + N, dtype=np.int64)
    for s in range(0, n + N, N):
        k[s:s + N] = rng.permutation(N)[:min(N, n + N - s)]
    return k


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    p_src = np.asarray(m859.solved_runes(), dtype=np.int64)
    p = np.resize(p_src, n)
    obs = spectrum(a)
    print("corpus:", json.dumps({str(k): v for k, v in obs.items()}), flush=True)

    rng = np.random.default_rng(873)
    models = {"otp": [], "deck": []}
    for _ in range(REPS):
        models["otp"].append(spectrum(filtered(p, rng.integers(N, size=n * 3), rng)))
        models["deck"].append(spectrum(filtered(p, deck(n, rng), rng)))
    out = {"n": n, "reps": REPS, "observed": {str(k): v for k, v in obs.items()}, "models": {}}
    for name, draws in models.items():
        rows = {}
        for L in SCALES:
            v = np.asarray([d[L] for d in draws])
            rows[str(L)] = {"mean": round(float(v.mean()), 2), "sd": round(float(v.std(ddof=1)), 2),
                            "min": round(float(v.min()), 2), "max": round(float(v.max()), 2),
                            "z_of_corpus": round(float((obs[L] - v.mean()) / (v.std(ddof=1) + 1e-9)), 2)}
        out["models"][name] = rows
        print(name, json.dumps(rows), flush=True)

    # permutation null: same runes, random order - keeps the multiset exactly, so it isolates arrangement
    perm = []
    for _ in range(REPS):
        perm.append(spectrum(rng.permutation(a)))
    rows = {}
    for L in SCALES:
        v = np.asarray([d[L] for d in perm])
        rows[str(L)] = {"mean": round(float(v.mean()), 2), "sd": round(float(v.std(ddof=1)), 2),
                        "z_of_corpus": round(float((obs[L] - v.mean()) / (v.std(ddof=1) + 1e-9)), 2)}
    out["models"]["permutation_same_multiset"] = rows
    print("permutation:", json.dumps(rows), flush=True)

    with io.open(os.path.join(HERE, "lane_873_balance_matched.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_873_balance_matched.json")


if __name__ == "__main__":
    main()
