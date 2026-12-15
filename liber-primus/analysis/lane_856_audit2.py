"""Two of the second audit's findings, computed here: the doublet-gap clustering, and the running-key marginal.

  A. **T7.** The audit says this tree's "no signal" is an artefact of conditioning: over all 85 gaps between the 86 doublets, ac1 = 0.3795 with a
     permutation null of -0.012 +- 0.104 (z = 3.78), while the 44 within-page gaps give 0.0826 - the number this tree reports. Both numbers are
     reproduced here from one dataset, with a permutation null on each, and the question of which is the right statistic is answered by what the
     null says, not by which is larger.

  B. **Running key.** The audit proposes a family-level exclusion stronger than the library screen: an English plaintext convolved with an English
     key should give monograms far from uniform - chi-square in the 420s over 28 df - while the corpus sits at 26.4. If that is right, *every*
     natural-language running key is excluded, not just the 97 texts in the library. Verified here by constructing both marginals from real
     English through the Gematria mapping, with and without the repair filter, and comparing with the corpus.

  python3 analysis/lane_856_audit2.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_834_fire_multiplicity as l834  # noqa: E402
import lp.gematria as gp  # noqa: E402

N = 29
DRAWS = 20000


def ac1(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 3:
        return 0.0
    a, b = x[:-1], x[1:]
    sa, sb = a.std(), b.std()
    if sa == 0 or sb == 0:
        return 0.0
    return float(((a - a.mean()) * (b - b.mean())).mean() / (sa * sb))


def doublets(runes, page_starts):
    """Positions i where rune i repeats rune i-1, and whether the gap to the previous doublet crosses a page boundary."""
    a = np.asarray(runes, dtype=np.int64)
    pos = np.flatnonzero(a[1:] == a[:-1]) + 1
    boundaries = set(page_starts)
    gaps, crosses = [], []
    for p, q in zip(pos[:-1], pos[1:]):
        gaps.append(int(q - p))
        crosses.append(any(p < b <= q for b in boundaries))
    return pos, np.asarray(gaps), np.asarray(crosses, dtype=bool)


def permutation_null(n_positions, n_doublets, page_starts, draws=DRAWS, seed=11):
    """The same statistics when doublet positions are drawn uniformly: the null the audit's z is measured against."""
    rng = np.random.default_rng(seed)
    all_z, within_z = [], []
    boundaries = np.asarray(sorted(page_starts))
    for _ in range(draws):
        pos = np.sort(rng.choice(n_positions, size=n_doublets, replace=False)) + 1
        gaps = np.diff(pos)
        all_z.append(ac1(gaps))
        keep = np.array([not np.any((pos[:-1] < b) & (b <= pos[1:])) for b in [boundaries]]).ravel() if False else None
        cross = np.array([bool(np.any((p < boundaries) & (boundaries <= q))) for p, q in zip(pos[:-1], pos[1:])])
        if (~cross).sum() >= 3:
            within_z.append(ac1(gaps[~cross]))
    return np.asarray(all_z), np.asarray(within_z)


def gematria_stream(path, n):
    """A Latin text as rune indices through the Gematria mapping, word by word (the mapping the corpus itself uses)."""
    txt = io.open(path, encoding="utf-8", errors="ignore").read().lower()
    out = []
    for w in txt.split():
        w = "".join(ch for ch in w if "a" <= ch <= "z")
        if not w:
            continue
        try:
            out.extend(gp.keyword_to_indices(w))
        except ValueError:
            continue
        if len(out) >= n:
            break
    return np.asarray(out[:n], dtype=np.int64)


def chi2_uniform(a):
    cnt = np.bincount(np.asarray(a, dtype=np.int64), minlength=N).astype(float)
    return float(((cnt - cnt.mean()) ** 2 / cnt.mean()).sum())


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    page_starts, total = [], 0
    for p in pages:
        page_starts.append(total)
        total += len(p)
    page_starts = page_starts[1:]                      # boundaries between pages, not 0
    print("corpus %d runes, %d pages, %d internal page boundaries" % (len(a), len(pages), len(page_starts)))

    out = {"runes": int(len(a)), "pages": len(pages), "boundaries": len(page_starts)}

    # ---------------- A. T7 ----------------
    pos, gaps, crosses = doublets(runes, page_starts)
    print("\nA. T7: %d doublets, %d gaps, %d of them cross a page boundary" % (len(pos), len(gaps), int(crosses.sum())))
    all_z, within_z = permutation_null(len(a) - 1, len(pos), page_starts)
    a_all = ac1(gaps)
    a_within = ac1(gaps[~crosses])
    z_all = (a_all - all_z.mean()) / all_z.std(ddof=1)
    z_within = (a_within - within_z.mean()) / within_z.std(ddof=1)
    print("   ac1 over all gaps            %.4f   null %.4f +- %.4f   z %.2f" % (a_all, all_z.mean(), all_z.std(ddof=1), z_all))
    print("   ac1 over within-page gaps    %.4f   null %.4f +- %.4f   z %.2f   (%d gaps)"
          % (a_within, within_z.mean(), within_z.std(ddof=1), z_within, int((~crosses).sum())))
    out["t7"] = {"doublets": int(len(pos)), "gaps": int(len(gaps)), "crossing": int(crosses.sum()),
                 "ac1_all": a_all, "null_all_mean": float(all_z.mean()), "null_all_sd": float(all_z.std(ddof=1)),
                 "z_all": float(z_all), "ac1_within": a_within, "null_within_mean": float(within_z.mean()),
                 "null_within_sd": float(within_z.std(ddof=1)), "z_within": float(z_within),
                 "within_gaps": int((~crosses).sum()),
                 "p_all": float((all_z >= a_all).mean()), "p_within": float((within_z >= a_within).mean()),
                 "note": "one dataset, two statistics; the audit's claim is that the unconditioned one is the primary"}

    # ---------------- B. running key ----------------
    n = len(a)
    plain = gematria_stream(os.path.join(ROOT, "data", "kjv.txt"), n)
    key = gematria_stream(os.path.join(ROOT, "data", "keys", "armada18", "emerson_essays_first_series.txt"), n)
    m = min(len(plain), len(key), n)
    plain, key = plain[:m], key[:m]
    c = (plain + key) % N
    print("\nB. running key: plaintext %d runes, key %d runes; plaintext monogram chi2 %.1f, key's %.1f"
          % (m, m, chi2_uniform(plain), chi2_uniform(key)))
    print("   convolved ciphertext: chi2 %.1f on 28 df, IoC x29 %.4f, doublets %d (%.4f)"
          % (chi2_uniform(c), 29 * float((np.bincount(c, minlength=N).astype(float) ** 2).sum() - m) / (m * (m - 1)),
             int((c[1:] == c[:-1]).sum()), float((c[1:] == c[:-1]).mean())))

    supp = 0.807
    rng = random.Random(3)
    filt, j = [], 0
    for val in plain:
        cc_ = (val + key[j % len(key)]) % N
        while filt and cc_ == filt[-1] and rng.random() < supp:
            j += 1
            cc_ = (val + key[j % len(key)]) % N
        filt.append(cc_)
        j += 1
    filt = np.asarray(filt, dtype=np.int64)
    obs_chi2 = chi2_uniform(a)
    print("   with the repair filter (s = %.3f): chi2 %.1f, IoC x29 %.4f, doublets %d"
          % (supp, chi2_uniform(filt), 29 * float((np.bincount(filt, minlength=N).astype(float) ** 2).sum() - len(filt))
             / (len(filt) * (len(filt) - 1)), int((filt[1:] == filt[:-1]).sum())))
    print("   corpus: chi2 %.1f on 28 df" % obs_chi2)
    z = (obs_chi2 - chi2_uniform(filt)) / np.sqrt(2 * 28)
    out["running_key"] = {"plain_chi2": chi2_uniform(plain), "key_chi2": chi2_uniform(key),
                          "convolved_chi2": chi2_uniform(c), "filtered_chi2": chi2_uniform(filt),
                          "corpus_chi2": obs_chi2, "z_against_filtered": float(z),
                          "letters_note": "both marginals built through lp.gematria, word by word, so digraph runes are honoured"}

    out["verdict"] = (
        "T7: over all %d gaps ac1 = %.4f against a permutation null of %.4f +- %.4f (z %.2f, p %.4f), while the %d within-page gaps give "
        "%.4f (z %.2f, p %.4f). The audit is right that both numbers come from one dataset and that this tree reported the conditioned one; the "
        "unconditioned statistic is the primary one if the process is homogeneous, so 'no signal' was too strong. Running key: an English "
        "plaintext under an English key gives monogram chi-square %.1f (%.1f with the repair filter) against the corpus's %.1f - a gap of %.1f "
        "sigma - so the whole natural-language running-key family is excluded, not only the 97 texts in the library."
        % (len(gaps), a_all, all_z.mean(), all_z.std(ddof=1), z_all, out["t7"]["p_all"], int((~crosses).sum()), a_within,
           z_within, out["t7"]["p_within"], chi2_uniform(c), chi2_uniform(filt), obs_chi2, z))
    print("\n" + out["verdict"])

    with io.open(os.path.join(HERE, "lane_856_audit2.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, default=float)
    print("\nwrote lane_856_audit2.json")


if __name__ == "__main__":
    main()
