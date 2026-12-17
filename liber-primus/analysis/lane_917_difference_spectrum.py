"""The difference spectrum: the doublet count is a match between two spectra, and circulant algebra turns that into a bound on the key.

`lean/lp2/LP2/Doublet.lean` now proves the bridge: two printed symbols coincide exactly when the plaintext difference equals the negated key
difference. So the doublet count is not a mysterious statistic - it is the number of positions where two difference spectra agree:

    d_c = d_p * d_k        (circular convolution on Z/29),   d_c the empirical distribution of c_i - c_{i-1}

Three consequences follow from linear algebra alone, and this lane measures all three on the corpus.

1. **Flatness is inherited.** Uniform convolved with anything is uniform, so a keystream with uniform differences makes the ciphertext's
   differences uniform *for every plaintext*. This is the doublet floor of `K-INST-335` in its general form: not a fact about doublets but
   about the whole difference spectrum.

2. **The key's spectrum is identifiable.** Convolution by `d_p` is a circulant operator whose eigenvalues are the discrete Fourier transform
   of `d_p`. If none of them vanish, the system inverts and

        d_k = T(d_p)^{-1} d_c

   is *the* key difference distribution implied by the corpus and the candidate plaintext - no search, no key. A candidate plaintext is
   admissible only if the result is a probability vector (no negative entries).

3. **A norm bound replaces a sweep.** Since uniform is an eigenvector of every circulant operator, `T - I` kills it, so

        ||d_k - u||  <=  ||(T)^{-1}|| * ||d_c - u||   with  ||T^{-1}|| = 1 / min_m |lambda_m|

   which bounds how non-uniform any admissible key's difference spectrum can be, from the measured flatness of the corpus alone. Every
   arithmetic stream of `K-EX-13` has a *computed* `||d_k - u||`, so the bound either excludes the whole family in one inequality or is
   honestly reported as too loose to replace the sweep.

    python3 analysis/lane_917_difference_spectrum.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_917_difference_spectrum.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402
from lane_911_register_bigram import transliterate  # noqa: E402

N = 29
U = np.full(N, 1.0 / N)


def diffs(seq):
    a = np.asarray(seq)
    return ((a[1:] - a[:-1]) % N).astype(int)


def distribution(d, n=N):
    return np.bincount(d, minlength=n).astype(float) / len(d)


def circulant_spectrum(dp):
    """Eigenvalues of convolution by dp: the DFT of dp."""
    return np.fft.fft(dp)


def deconvolve(dc, dp):
    lam = circulant_spectrum(dp)
    return np.real(np.fft.ifft(np.fft.fft(dc) / lam))


def main():
    corpus, pages = load()
    dc = distribution(diffs(corpus))
    dp_text = distribution(diffs(transliterate(200000)))
    dp_corpus = dc  # reference: what the corpus's own differences look like, used only for the arithmetic comparison

    lam = circulant_spectrum(dp_text)
    min_lam = float(np.min(np.abs(lam)))
    norm_inv = 1.0 / min_lam
    dev_c = float(np.abs(dc - U).sum())
    dev_c_l2 = float(np.linalg.norm(dc - U))
    bound = norm_inv * dev_c_l2

    dk = deconvolve(dc, dp_text)
    dk_dev = float(np.abs(dk - U).sum())
    dk_min = float(dk.min())

    # the arithmetic family's own difference spectra, for comparison with the bound
    from lane_915_arithmetic_registers import generators
    G = generators(4000)
    fam = {}
    for name, g in G.items():
        d = distribution(diffs(g))
        fam[name] = {"dev_l1": float(np.abs(d - U).sum()), "dev_l2": float(np.linalg.norm(d - U))}
    fam_max = max(fam.items(), key=lambda kv: kv[1]["dev_l2"])
    excluded = sorted(k for k, v in fam.items() if v["dev_l2"] > bound)
    inside = sorted(k for k, v in fam.items() if v["dev_l2"] <= bound)

    n = len(corpus) - 1
    chi2_all = float((((dc - U) ** 2) / U).sum() * n)
    chi2_nz = float(((((dc - U) ** 2) / U)[1:]).sum() * n)

    # the chi-square of a difference histogram is not calibrated on overlapping differences (d_i and d_{i+1} share c_{i+1}), so the null is
    # simulated: corpora of the same length under the fitted law - a uniform stream with the repair filter at s = 0.8129 - and the same
    # statistic computed on each. Without this the observed 344 looks like structure when it may simply be the filter.
    import random as _random
    sims = []
    for k in range(20):
        rng = _random.Random(1000 + k)
        key = [rng.randrange(N) for _ in range(20011)]
        out, j = [], 0
        for _ in range(len(corpus)):
            p = rng.randrange(N)
            c = (p + key[j]) % N
            while out and c == out[-1] and rng.random() < 0.81287:
                j += 1
                c = (p + key[j]) % N
            out.append(c)
            j += 1
        d = distribution(diffs(out))
        sims.append([float((((d - U) ** 2) / U).sum() * n), float(((((d - U) ** 2) / U)[1:]).sum() * n)])
    sims = np.asarray(sims)
    result = {
        "corpus": {"runes": len(corpus), "differences": len(corpus) - 1,
                   "dev_l1": dev_c, "dev_l2": dev_c_l2,
                   "flat_chi2_all_bins": chi2_all, "flat_chi2_without_doublet_bin": chi2_nz,
                   "zero_difference_share": float(dc[0]), "uniform_zero_share": 1.0 / N},
        "simulated_null": {"runs": int(len(sims)), "chi2_all_mean": float(sims[:, 0].mean()),
                           "chi2_all_sd": float(sims[:, 0].std()),
                           "chi2_nz_mean": float(sims[:, 1].mean()), "chi2_nz_sd": float(sims[:, 1].std()),
                           "z_all": float((chi2_all - sims[:, 0].mean()) / sims[:, 0].std()),
                           "z_nz": float((chi2_nz - sims[:, 1].mean()) / sims[:, 1].std())},
        "plaintext_reference": "KJV transliterated through the gematria table, 200 000 runes",
        "circulant": {"min_abs_lambda": min_lam, "norm_inverse": norm_inv},
        "bound": {"l2_bound_on_key_deviation": bound,
                  "interpretation": "any admissible key's difference spectrum is within this L2 distance of uniform"},
        "implied_key": {"dev_l1": dk_dev, "min_entry": dk_min, "admissible": bool(dk_min >= -1e-9)},
        "arithmetic_family": fam,
        "family_worst": {"generator": fam_max[0], "dev_l2": fam_max[1]["dev_l2"]},
        "excluded_by_bound": excluded, "inside_bound": inside,
        "note": ("Convolution by the plaintext's difference distribution is a circulant operator on Z/29, so the key's spectrum is the "
                 "deconvolution of the corpus's spectrum by it. The bound uses the operator norm of the inverse, which is the reciprocal of "
                 "the smallest modulus of the plaintext's DFT; it is a rigorous bound on the key's deviation from uniform, not an estimate."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("corpus differences %d: L1 deviation from uniform %.4f, L2 %.4f, chi2 %.1f (28 df)"
          % (len(corpus) - 1, dev_c, dev_c_l2, chi2_all))
    print("  simulated null (repair at s = 0.813): chi2 all %.1f +- %.1f, without the zero bin %.1f +- %.1f -> z %+.2f / %+.2f"
          % (sims[:, 0].mean(), sims[:, 0].std(), sims[:, 1].mean(), sims[:, 1].std(),
             (chi2_all - sims[:, 0].mean()) / sims[:, 0].std(), (chi2_nz - sims[:, 1].mean()) / sims[:, 1].std()))
    print("  zero difference: %.4f of positions against %.4f uniform; chi2 without that bin %.1f (27 df)"
          % (dc[0], 1.0 / N, chi2_nz))
    print("plaintext DFT minimum |lambda| %.4f -> ||T^{-1}|| %.3f ; bound on the key's L2 deviation %.4f"
          % (min_lam, norm_inv, bound))
    print("implied key: L1 deviation %.4f, minimum entry %+.5f (%s)"
          % (dk_dev, dk_min, "admissible" if dk_min >= -1e-9 else "NOT a distribution"))
    print("arithmetic family: excluded by the bound: %s ; inside: %s" % (excluded, inside))
    print("arithmetic family: worst is %s with L2 deviation %.4f against the bound %.4f -> %s"
          % (fam_max[0], fam_max[1]["dev_l2"], bound,
             "excluded by the bound" if fam_max[1]["dev_l2"] > bound else "inside the bound"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
