"""SUPERSEDED BY lane_873_balance_matched.py - kept because it is the mistake, and the mistake is instructive.

This lane reported that the ciphertext is flatter than chance at every scale. Both halves of that reading are artefacts: the reference marginal
was fitted on the same runes it then tested (which deflates the statistic by about 1 - L/n), and the plants were scored against the corpus's
marginal while carrying their own. `lane_873` refits the marginal separately on every sample and the corpus lands inside both the OTP-class and
the shuffled-deck plants. Do not quote this file; quote `K-STAT-80`.

----

Lane 872 - the ciphertext is flatter than chance at every scale. Is that a balanced keystream?

Lane 871 found something the tree has not recorded: at 1 000, 2 000 and 3 000 runes, every stretch of the book has rune frequencies *closer* to the
book average than independent sampling allows - mean monogram chi-square 22.8 / 20.3 / 18.9 against 28 degrees of freedom, z between -3.3 and -3.7 -
and no stretch is ever above the null's maximum. Lane 870 saw the same at page scale in pooled form (1 350.7 against 1 540 df).

That is under-dispersion, and under-dispersion of counts means distinct runes repel each other slightly: the stream is *more balanced* than random.
One mechanism produces exactly this and it is a natural one for a hand-built cipher: a keystream that is a **permutation of all 29 runes repeated**,
a shuffled deck rather than independent draws. This lane tests that against two controls, all on a matched null.

  * null: filtered-iid drawn from the book's own marginal (lane 871 drew from uniform, which biases the null upward and inflates the effect).
  * plant A: English plaintext + independent uniform key - the plain OTP-class model, must look like the null.
  * plant B: English plaintext + key = a random permutation of 0..28 per 29 runes - must reproduce the corpus deficit if the deck model is right.
  * also: the book-wide chi-square, and the same statistic on the solved pages, as a language control.

    python3 analysis/lane_872_balance.py          (~3 min)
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
DRAWS = 300
SCALES = (250, 500, 1000, 2000, 3000)


def window_chi2_mean(a, ref, L):
    vals = []
    for s in range(0, len(a) - L + 1, L):
        seg = np.asarray(a[s:s + L], dtype=np.int64)
        c = np.bincount(seg, minlength=N).astype(float)
        e = ref * L
        vals.append(float((((c - e) ** 2) / e).sum()))
    return float(np.mean(vals)), len(vals)


def book_chi2(a, ref):
    c = np.bincount(np.asarray(a, dtype=np.int64), minlength=N).astype(float)
    e = ref * c.sum()
    return float((((c - e) ** 2) / e).sum())


def iid_from(n, ref, rng, supp=0.8075):
    out = np.empty(n, dtype=np.int64)
    prev = -1
    for i in range(n):
        c = int(rng.choice(N, p=ref))
        while c == prev and rng.random() < supp:
            c = int(rng.choice(N, p=ref))
        out[i] = c
        prev = c
    return out


def encipher(p, key, rule=0):
    p = np.asarray(p, dtype=np.int64)
    key = np.asarray(key, dtype=np.int64)[:len(p)]
    return (p + key) % N if rule == 0 else (p - key) % N


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    ref = np.bincount(a, minlength=N).astype(float)
    ref /= ref.sum()
    out = {"n": n, "draws": DRAWS, "scales": list(SCALES)}

    obs = {}
    for L in SCALES:
        m, k = window_chi2_mean(a, ref, L)
        obs[L] = {"mean_chi2": round(m, 2), "windows": k}
    obs_book = round(book_chi2(a, ref), 2)
    print("observed:", json.dumps({str(k): v for k, v in obs.items()}, ensure_ascii=False), "book", obs_book, flush=True)

    # null: matched marginal
    rng = np.random.default_rng(872)
    nul = {L: [] for L in SCALES}
    nul_book = []
    for _ in range(DRAWS):
        sim = iid_from(n, ref, rng)
        for L in SCALES:
            m, _ = window_chi2_mean(sim, ref, L)
            nul[L].append(m)
        nul_book.append(book_chi2(sim, ref))
    for L in SCALES:
        arr = np.asarray(nul[L])
        obs[L]["null_mean"] = round(float(arr.mean()), 2)
        obs[L]["null_sd"] = round(float(arr.std(ddof=1)), 2)
        obs[L]["z"] = round(float((obs[L]["mean_chi2"] - arr.mean()) / (arr.std(ddof=1) + 1e-9)), 2)
        obs[L]["p_lower"] = round(float((arr <= obs[L]["mean_chi2"]).mean()), 3)
    obs_book_arr = np.asarray(nul_book)
    out["book"] = {"chi2": obs_book, "null_mean": round(float(obs_book_arr.mean()), 2),
                   "null_sd": round(float(obs_book_arr.std(ddof=1)), 2),
                   "z": round(float((obs_book - obs_book_arr.mean()) / (obs_book_arr.std(ddof=1) + 1e-9)), 2)}
    out["observed"] = {str(L): obs[L] for L in SCALES}
    print("book:", json.dumps(out["book"], ensure_ascii=False), flush=True)
    for L in SCALES:
        print(L, json.dumps(obs[L], ensure_ascii=False), flush=True)

    # ---- plants: English plaintext, three keystreams
    pr = np.random.default_rng(99)
    p_src = np.asarray(m859.solved_runes(), dtype=np.int64) if callable(getattr(m859, "solved_runes", None)) else np.asarray(m859.solved_runes, dtype=np.int64)
    if len(p_src) < 100:
        raise SystemExit("solved runes too few")
    p = np.resize(p_src, n)

    def measure(seq, tag):
        d = {}
        for L in SCALES:
            m, _ = window_chi2_mean(seq, ref, L)
            base = np.asarray(nul[L])
            d[str(L)] = {"mean_chi2": round(m, 2), "z_vs_null": round(float((m - base.mean()) / (base.std(ddof=1) + 1e-9)), 2)}
        d["book"] = round(book_chi2(seq, ref), 2)
        print("plant", tag, json.dumps(d, ensure_ascii=False), flush=True)
        return d

    plants = {}
    k_iid = rng.integers(N, size=n)
    plants["uniform_key"] = measure(encipher(p, k_iid), "uniform key (OTP-class)")
    # deck key: random permutation per 29
    deck = np.empty(n, dtype=np.int64)
    for s in range(0, n, N):
        blk = rng.permutation(N)
        deck[s:s + N] = blk[:min(N, n - s)]
    plants["deck_key"] = measure(encipher(p, deck), "deck key (permutation per 29)")
    plants["deck_key_sub"] = measure(encipher(p, deck, rule=1), "deck key, c = p - k")
    out["plants"] = plants

    # ---- language control: the solved pages, as their own sequence
    seq = p_src
    ref_s = np.bincount(seq, minlength=N).astype(float)
    ref_s /= ref_s.sum()
    ctrl = {"n": int(len(seq)), "book_chi2": round(book_chi2(seq, ref_s), 2), "df": N - 1}
    if len(seq) >= 500:
        m, k = window_chi2_mean(seq, ref_s, 250)
        ctrl["mean_chi2_L250"] = round(m, 2)
        ctrl["windows"] = k
    out["solved_control"] = ctrl
    print("solved control:", json.dumps(ctrl, ensure_ascii=False), flush=True)

    with io.open(os.path.join(HERE, "lane_872_balance.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_872_balance.json")


if __name__ == "__main__":
    main()
