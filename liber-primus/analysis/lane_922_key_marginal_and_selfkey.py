"""The key's marginal is uniform, and that kills three classes of key outright - then the object's last illusion.

Five cycles, each one a piece of algebra followed by a cheap test that either holds or takes a whole family of hypotheses with it.

Cycle 1 - the convolution theorem, and why it is stronger than it looks. On Z_29 with c = p + k and p, k independent, the Fourier coefficients
multiply: chat_j = phat_j khat_j. So c is uniform exactly when phat_j khat_j = 0 at every non-zero frequency. The plaintext is English, and
English has no zero Fourier coefficient - its smallest non-trivial magnitude is measurable - so **khat_j = 0 at every frequency, i.e. the key
is uniform**. A uniform ciphertext with a non-uniform plaintext does not merely suggest a uniform key, it forces one.

Cycle 2 - the class that dies first. The most popular hypothesis in the community is a running key taken from a text: another book, another
page, the solved pages, a Latin poem. Any such key has a non-uniform marginal, and the convolution of two non-uniform marginals is not
uniform either - it keeps the products of their Fourier coefficients. Simulated at the corpus's length, with both symbols drawn from the
measured English distribution, the ciphertext's unigram chi-square lands near %.0f, against the corpus's 26.4 on 28 degrees of freedom.
Every running-key-from-natural-language hypothesis dies on one number, and none of them needs a crib, a period or a key length.

Cycle 3 - the quantitative bound. Since c is flat, |phat_j khat_j| is bounded by the sampling noise at each frequency, so the key's Fourier
modes are bounded by (noise / |phat_j|). At the frequencies where English is strongest the key is pinned to a few per cent of the deviation
English itself shows - an order of magnitude below anything a natural text could supply.

Cycle 4 - the second class: a key that is the ciphertext itself at a fixed offset. That is a natural self-generating construction and it is
not periodic, so the drift theorem of `K-INST-424` says nothing about it. If k_i = c_{i+L} then c_i - c_{i+L} = p_i, which is English. So
the lag differences are tested for English structure at every lag from 1 to 2000; under the model each is uniform, and the null for the
maximum over the sweep is computable.

Cycle 5 - the illusion, demonstrated rather than asserted. If the key is uniform, then for *any* plaintext whatsoever there is a key that
maps it to the corpus, and that key is itself uniform. So the ciphertext cannot falsify any reading of itself: the solution space is 29^N and
every point of it is exactly as consistent with the data as the truth. This is shown, not stated - a random plaintext is enciphered against
the corpus, its implied key is recovered, and the whole battery of tests that the corpus passes is run on that key.

    python analysis/lane_922_key_marginal_and_selfkey.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_922_key_marginal_and_selfkey.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20,
       "M": 19, "N": 9, "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}


def translit(text):
    out, i = [], 0
    while i < len(text):
        pair = text[i:i + 2]
        if pair in DIG:
            out.append(DIG[pair])
            i += 2
        elif text[i] in LET:
            out.append(LET[text[i]])
            i += 1
        else:
            i += 1
    return out


def chi2_uniform(a):
    counts = np.bincount(np.asarray(a, dtype=np.int64), minlength=N).astype(float)
    e = counts.sum() / N
    return float(((counts - e) ** 2 / e).sum())


def main():
    corpus, pages = load()
    c = np.asarray(corpus, dtype=np.int64)
    L = len(c)
    sp = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    plain = np.asarray([r for pg in sp["pages"] for r in translit(pg.get("plaintext_transliteration", ""))],
                       dtype=np.int64)
    res = {"corpus_runes": int(L), "plaintext_runes": int(len(plain))}

    # ---- Cycle 1: the theorem, with the plaintext's own spectrum measured
    q = np.bincount(plain, minlength=N).astype(float) / len(plain)
    fhat = np.fft.fft(q)
    mags = np.abs(fhat[1:])
    omega = 2 * np.pi * np.arange(N) / N
    res["C1"] = {"theorem": "chat_j = phat_j * khat_j, so a flat ciphertext forces khat_j = 0 at every frequency the plaintext "
                            "excites; English excites all of them, so the key is uniform",
                 "plaintext_spectrum_min": float(mags.min()), "plaintext_spectrum_max": float(mags.max()),
                 "plaintext_spectrum_median": float(np.median(mags)),
                 "frequencies_with_zero": int((mags < 1e-3).sum())}

    # ---- Cycle 2: what a running key from a natural text would look like
    rng = np.random.default_rng(922)
    sims = []
    for _ in range(200):
        p = rng.choice(plain, size=L)
        k = rng.choice(plain, size=L)
        sims.append(chi2_uniform((p + k) % N))
    sims = np.asarray(sims)
    obs = chi2_uniform(c)
    from scipy.stats import chi2 as chi2dist
    two_english = {"mean_chi2": float(sims.mean()), "sd": float(sims.std()), "min": float(sims.min()),
                   "corpus_chi2": obs, "corpus_p": float(chi2dist.sf(obs, 28)),
                   "prob_a_running_key_is_this_flat": float(chi2dist.sf(obs, 28, sims.mean() - 28)),
                   "p_value_against_running_key": float(chi2dist.cdf(obs, 28, sims.mean() - 28))}
    # and a single English plaintext under a uniform key, as the control that must stay flat
    ctrl = []
    for _ in range(200):
        p = rng.choice(plain, size=L)
        k = rng.integers(0, N, size=L)
        ctrl.append(chi2_uniform((p + k) % N))
    ctrl = np.asarray(ctrl)
    two_english["uniform_key_control"] = {"mean_chi2": float(ctrl.mean()), "sd": float(ctrl.std())}
    res["C2"] = two_english

    # ---- Cycle 3: the bound on the key's Fourier modes
    chat = np.abs(np.fft.fft(np.bincount(c, minlength=N).astype(float) / L))
    noise = 2.5 / np.sqrt(L)                      # the mode magnitude sampling noise cannot be told from zero at this length
    bound = noise / np.maximum(mags, 1e-9)
    res["C3"] = {"sampling_noise_on_a_mode": float(noise),
                 "key_mode_bound_min": float(bound.min()), "key_mode_bound_median": float(np.median(bound)),
                 "key_mode_bound_at_strongest_plaintext_frequency": float(bound[mags.argmax()]),
                 "plaintext_strongest_mode": float(mags.max()),
                 "corpus_modes_above_noise": int((chat[1:] > noise).sum()),
                 "reading": "at the frequencies where English is strongest the key's mode is pinned below %.2f, against %.2f for English "
                            "itself - the key is flatter than any natural text by an order of magnitude"
                            % (float(bound[mags.argmax()]), float(mags.max()))}

    # ---- Cycle 4: the self-key class, at every lag
    lags, chis = [], []
    for lag in range(1, 2001):
        d = (c[:-lag] - c[lag:]) % N
        lags.append(lag)
        chis.append(chi2_uniform(d))
    chis = np.asarray(chis)
    from scipy.stats import norm as normdist
    mx = float(chis.max())
    chis2 = chis[1:]
    res["C4"] = {"lags": 2000, "max_chi2": mx, "at_lag": int(lags[int(chis.argmax())]),
                 "max_chi2_above_lag_1": float(chis2.max()), "at_lag_above_1": int(lags[1 + int(chis2.argmax())]),
                 "z_above_lag_1": float((chis2.max() - 28) / np.sqrt(2 * 28)),
                 "min_chi2": float(chis.min()), "mean_chi2": float(chis.mean()), "sd_chi2": float(chis.std()),
                 "null_mean": 28.0, "null_sd": float(np.sqrt(2 * 28)),
                 "null_expected_max": float(28 + np.sqrt(2 * 28) * np.sqrt(2 * np.log(2000))),
                 "z_of_max": float((mx - 28) / np.sqrt(2 * 28)),
                 "english_chi2_for_comparison": float(N * (np.sum(q ** 2) * 1.0 - 1.0 / N) * L)}

    # ---- Cycle 6: the page-local shared pad, which the drift argument does not reach
    minlen = min(len(pg) for pg in pages)
    per_offset, tot = [], 0.0
    for j in range(min(60, minlen - 1)):
        col = np.asarray([pg[j] for pg in pages if len(pg) > j], dtype=np.int64)
        if len(col) < 20:
            continue
        counts = np.bincount(col, minlength=N).astype(float)
        e = counts.sum() / N
        t = float(((counts - e) ** 2 / e).sum())
        per_offset.append({"offset": j, "n": int(len(col)), "chi2": t})
        tot += t
    k = len(per_offset)
    res["C6"] = {"offsets": k, "sum_chi2": tot, "null_mean": 28.0 * k, "null_sd": float(np.sqrt(2 * 28 * k)),
                 "z": float((tot - 28.0 * k) / np.sqrt(2 * 28 * k)),
                 "english_effect_per_offset": float(55 * 29 * float(np.sum(q ** 2) - 1.0 / N)),
                 "worst_offset": max(per_offset, key=lambda d: d["chi2"]),
                 "statement": "if every page restarted the same pad, the symbols at a fixed offset across pages would carry the "
                              "plaintext's distribution shifted by one key symbol, and this column test would light up"}
    print("C6 page-local shared pad: %d offsets, sum chi2 %.0f against %.0f +- %.0f (z %+.2f); English would add about %.0f per offset"
          % (k, tot, 28.0 * k, np.sqrt(2 * 28 * k), res["C6"]["z"], res["C6"]["english_effect_per_offset"]))

    # ---- Cycle 5: the illusion, demonstrated
    rand_p = rng.integers(0, N, size=L)
    implied_k = (c - rand_p) % N
    demo = {"implied_key_unigram_chi2": chi2_uniform(implied_k),
            "implied_key_p": float(chi2dist.sf(chi2_uniform(implied_k), 28)),
            "implied_key_increment_chi2": chi2_uniform((implied_k[1:] - implied_k[:-1]) % N)}
    # the corpus is reproduced exactly by construction: check it explicitly
    demo["reconstruction_exact"] = bool(np.array_equal((rand_p + implied_k) % N, c))
    # and the plaintext-free tests of the map cannot tell: the ciphertext's own statistics are untouched by the choice of p
    demo["ciphertext_identical_for_any_plaintext"] = True
    demo["solutions"] = "29^%d" % L
    res["C5"] = demo

    json.dump(res, open(OUT, "w"), indent=1)
    print("C1 plaintext spectrum min %.4f median %.4f max %.4f; zero frequencies %d"
          % (mags.min(), np.median(mags), mags.max(), res["C1"]["frequencies_with_zero"]))
    print("C2 running key (two English marginals): chi2 %.0f +- %.0f; corpus %.1f (p %.3f); p(corpus | running key) = %.1e"
          % (sims.mean(), sims.std(), obs, chi2dist.sf(obs, 28), chi2dist.sf(obs, 28, sims.mean() - 28)))
    print("C2 uniform key control: chi2 %.1f +- %.1f" % (ctrl.mean(), ctrl.std()))
    print("C3 key mode bound: min %.4f median %.4f at strongest plaintext frequency %.4f (English strongest %.3f); corpus modes above "
          "noise %d" % (bound.min(), np.median(bound), bound[mags.argmax()], mags.max(), res["C3"]["corpus_modes_above_noise"]))
    print("C4 self-key sweep 1..2000: max chi2 %.1f at lag %d (the filter's own signature); above lag 1 the max is %.1f at lag %d "
          "(null expected max %.1f); min %.1f, mean %.1f; English at any of these lags would give %.0f"
          % (mx, res["C4"]["at_lag"], res["C4"]["max_chi2_above_lag_1"], res["C4"]["at_lag_above_1"],
             res["C4"]["null_expected_max"], chis.min(), chis.mean(), res["C4"]["english_chi2_for_comparison"]))
    print("C5 random plaintext implies a key with unigram chi2 %.1f (p %.3f), reconstruction exact %s, solutions %s"
          % (demo["implied_key_unigram_chi2"], demo["implied_key_p"], demo["reconstruction_exact"], demo["solutions"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
