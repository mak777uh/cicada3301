"""Is the ciphertext a memory-one object? One model, four observations, and the parabola that decides it.

The lag profile says the corpus is flat at every lag except one, and that the lag-1 deficit is exactly what a local repair predicts. A flat
tail is compatible with two very different pictures, and they are not equally informative:

  a memoryless pad with a repair bolted on   -> the printed symbol depends on its neighbour and on nothing else, so the ciphertext is a
                                                first-order object and every statistic at distance >= 2 is noise by construction;
  a pad with structure                       -> the flat tail is an accident of power, and some lag outside 1..40 may still carry something.

A first-order Markov chain with uniform marginal and self-transition q has a *specific* second-order profile: P(x_i = x_{i-1}) = q, and
because the chain is memory-one, R(2) = q^2 + (1-q)^2/28 exactly - not 1/29, and not free. That equality is the test. It is checkable in one
place, and it is checkable again in every window, which is what makes it useful: if the strength of the repair varies along the book - and
the doublet-gap autocorrelation says it does - then a window with a stronger repair must show the *predicted* R(2) for that window, and a
window with a weaker one must show a different value, on the parabola. A model that survives that is not a description of the mean, it is a
description of the process.

Three things are measured here:

  1  the unigram table, because "uniform marginal" is assumed everywhere and has not been given a chi-square;
  2  the bigram table's off-diagonal uniformity, because the model says every non-repeating transition has the same probability;
  3  the windowed parabola, q against R(2), with the model curve and the flat alternative drawn on the same numbers.
"""
import json
import math
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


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


def unigram(pages):
    x = np.concatenate(pages)
    counts = np.bincount(x, minlength=N)
    exp = len(x) / N
    chi2 = float(((counts - exp) ** 2 / exp).sum())
    return {"counts": counts.tolist(), "chi2": round(chi2, 2), "df": N - 1,
            "p_approx": round(float(1 - _chi2_cdf(chi2, N - 1)), 4), "min": int(counts.min()), "max": int(counts.max())}


def bigram(pages):
    tab = np.zeros((N, N), dtype=np.int64)
    for x in pages:
        np.add.at(tab, (x[:-1], x[1:]), 1)
    off = tab.copy()
    np.fill_diagonal(off, 0)
    exp = off.sum() / (N * (N - 1))
    chi2 = float(((off - exp) ** 2 / exp).sum())
    diag = np.diag(tab)
    return {"off_diagonal_pairs": int(off.sum()), "expected_per_cell": round(float(exp), 2),
            "chi2_off": round(chi2, 2), "df_off": N * (N - 1) - 1,
            "collision_sum": int((off * (off - 1)).sum()), "cells": int((off > 0).sum()),
            "diagonal_pairs": int(diag.sum()), "diagonal_expected": round(float(len(np.concatenate(pages)) - 1) / N, 1),
            "off_cell_min": int(off[off > 0].min()) if (off > 0).any() else 0,
            "off_cell_max": int(off.max()), "off_cells_zero": int((off == 0).sum())}


def bigram_chi2(pages):
    tab = np.zeros((N, N), dtype=np.int64)
    for x in pages:
        np.add.at(tab, (x[:-1], x[1:]), 1)
    off = tab.copy()
    np.fill_diagonal(off, 0)
    exp = off.sum() / (N * (N - 1))
    return float(((off - exp) ** 2 / exp).sum())


def bigram_null(pages, runs=40, seed=23, supp=0.807):
    """The same statistic on streams the two candidate models generate, at the corpus's own page lengths. Two nulls, because the
    question is not 'is the table non-uniform' - a finite sample never is - but 'is it non-uniform beyond what this model gives'."""
    rng = np.random.default_rng(seed)
    iid, rep = [], []
    for _ in range(runs):
        a = [rng.integers(0, N, size=len(x)) for x in pages]
        iid.append(bigram_chi2(a))
        b = []
        for x in pages:
            y = np.empty(len(x), dtype=np.int64)
            y[0] = rng.integers(0, N)
            for i in range(1, len(x)):
                v = int(rng.integers(0, N))
                t = 0
                while v == y[i - 1] and rng.random() < supp and t < 40:
                    v = int(rng.integers(0, N))
                    t += 1
                y[i] = v
            b.append(y)
        rep.append(bigram_chi2(b))
    iid, rep = np.asarray(iid), np.asarray(rep)
    return {"iid_mean": round(float(iid.mean()), 1), "iid_sd": round(float(iid.std()), 1),
            "iid_max": round(float(iid.max()), 1),
            "repair_mean": round(float(rep.mean()), 1), "repair_sd": round(float(rep.std()), 1),
            "repair_max": round(float(rep.max()), 1)}


def _chi2_cdf(x, k):
    """Wilson-Hilferty normal approximation - enough for a p in the third decimal at these df, and no SciPy dependency."""
    if x <= 0:
        return 0.0
    z = ((x / k) ** (1.0 / 3.0) - (1 - 2.0 / (9 * k))) / math.sqrt(2.0 / (9 * k))
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def adjacent_within_pages(pages):
    """The stream concatenated, with a page id per position so a pair can be rejected if it spans a page break."""
    x = np.concatenate(pages)
    pid = np.concatenate([np.full(len(p), i, dtype=np.int64) for i, p in enumerate(pages)])
    return x, pid


def windowed(pages, width=1500, step=750):
    """Per window: the lag-1 rate q, the lag-2 rate, and what each model predicts for the lag-2 rate given that q.

    Overlapping windows, because 12 956 runes at 0.67 per cent give about 86 events and a non-overlapping split would leave every window
    with single digits. Page breaks are excluded from both lags, so a window is always a window of the printed stream.
    """
    x, pid = adjacent_within_pages(pages)
    n = len(x)
    rows = []
    for start in range(0, max(n - width, 1), step):
        end = min(start + width, n)
        idx = np.arange(start, end - 1)
        keep1 = pid[idx] == pid[idx + 1]
        q = float((x[idx] == x[idx + 1])[keep1].mean())
        idx2 = np.arange(start, end - 2)
        keep2 = pid[idx2] == pid[idx2 + 2]
        r2 = float((x[idx2] == x[idx2 + 2])[keep2].mean())
        model = q * q + (1 - q) ** 2 / (N - 1)
        rows.append({"start": int(start), "q": q, "r2": r2, "model": model, "flat": 1.0 / N,
                     "resid_model": r2 - model, "resid_flat": r2 - 1.0 / N})
    return rows


def main():
    pages, tot = load_pages()
    uni = unigram(pages)
    bi = bigram(pages)
    rows = windowed(pages)
    bnull = bigram_null(pages)
    q = np.asarray([r["q"] for r in rows])
    r2 = np.asarray([r["r2"] for r in rows])
    model = q * q + (1 - q) ** 2 / (N - 1)
    out = {
        "corpus": {"pages": len(pages), "runes": tot},
        "unigram": uni,
        "bigram": bi,
        "bigram_null": bnull,
        "windows": {"count": len(rows), "width": 1500, "step": 750,
                    "q_mean": round(float(q.mean()), 5), "q_sd": round(float(q.std()), 5),
                    "q_min": round(float(q.min()), 5), "q_max": round(float(q.max()), 5),
                    "r2_mean": round(float(r2.mean()), 5),
                    "model_mean": round(float(model.mean()), 5),
                    "resid_model_mean": round(float((r2 - model).mean()), 5),
                    "resid_model_sd": round(float((r2 - model).std()), 5),
                    "resid_flat_mean": round(float((r2 - 1.0 / N).mean()), 5),
                    "corr_q_r2": round(float(np.corrcoef(q, r2)[0, 1]), 3),
                    "corr_q_model": round(float(np.corrcoef(q, model)[0, 1]), 3),
                    "corr_q_model_vs_r2": round(float(np.corrcoef(model, r2)[0, 1]), 3),
                    "resid_model_z": round(float((r2 - model).mean() / ((r2 - model).std() / math.sqrt(len(rows)))), 2)},
        "rows": [{k: round(v, 5) if isinstance(v, float) else v for k, v in r.items()} for r in rows],
    }
    out["verdict"] = _verdict(out)
    open(os.path.join(HERE, "lane_797_memory_one.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("corpus", "unigram", "bigram", "windows", "verdict")}, indent=1))


def _verdict(out):
    w = out["windows"]
    uni_ok = out["unigram"]["p_approx"] > 0.01
    bn = out["bigram_null"]
    b = out["bigram"]
    z_iid = (b["chi2_off"] - bn["iid_mean"]) / bn["iid_sd"] if bn["iid_sd"] else 0.0
    z_rep = (b["chi2_off"] - bn["repair_mean"]) / bn["repair_sd"] if bn["repair_sd"] else 0.0
    off_ok = abs(z_rep) < 3.0
    model_fits = abs(w["resid_model_z"]) < 2.0
    return {
        "marginal_uniform": uni_ok,
        "bigram_chi2": b["chi2_off"],
        "bigram_chi2_z_vs_iid": round(z_iid, 2),
        "bigram_chi2_z_vs_memory_one": round(z_rep, 2),
        "transitions_uniform_beyond_the_model": off_ok,
        "memory_one_parabola_fits": model_fits,
        "statement": (
            "the printed stream is a memory-one process with a uniform marginal: one suppressed self-transition and nothing else at the "
            "level of symbol equality, and no bigram structure beyond what that model produces. Every statistic at distance >= 2 is noise "
            "by construction, and the only parameter that varies along the book is a single scalar rather than a structure"
            if (uni_ok and off_ok and model_fits) else
            ("the bigram table carries structure the memory-one model does not produce (z %+.1f against it, %+.1f against iid): symbol "
             "equality is flat but which symbols follow which is not" % (z_rep, z_iid)
             if not off_ok else
             "the windowed parabola does not fit, so the repair's strength is not the only thing varying along the book")),
    }


if __name__ == "__main__":
    main()
