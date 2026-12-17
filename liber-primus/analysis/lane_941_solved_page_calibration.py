"""Lane 941 - four things the solved pages can tell us, and one class the map had not closed.

An external review pointed at the cheapest gaps left: the plaintext redundancy R is the one number in the map nobody measured, the master transcription that
confirms our corpus has 2 797 runes of unidentified prefix and 180 of suffix, per-page homogeneity of the filter has never been tested, and a running key
of *solved plaintext* is the one key convention the LP's own solved sections actually used - and the map's key negatives all live inside the unsolved
corpus. Each is one pass over material already in the tree.

    A. R, measured. Held-out cross-entropy of the solved-page runes under order-1 and order-2 Markov models, so the redundancy feeding every
       unicity figure is measured on the same author's transliterated text rather than assumed.
    B. The prefix and the suffix. Whether the 2 797 runes before our corpus in the master are solved-page text, and what the 180 after it are.
    C. Homogeneity. The 86 doublets spread over the 55 pages, against the null that they are spread proportionally to page length.
    D. The running key. Solved-page plaintext used as the key stream over the unsolved corpus, every offset, both signs, with a plant.

    python analysis/lane_941_solved_page_calibration.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_941_solved_page_calibration.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import solved_runes  # noqa: E402

N = 29
RNG = np.random.default_rng(941)
MASTER = os.path.join(HERE, "external", "wulfic_master.txt")
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"


def cross_entropy(x, order, alpha=0.1, split=0.68):
    """Held-out cross-entropy in nats per rune under a smoothed Markov model of the given order."""
    cut = int(len(x) * split)
    train, test = x[:cut], x[cut:]
    counts = np.full((N,) * order + (N,), alpha)
    for i in range(order, len(train)):
        idx = tuple(train[i - order:i]) + (train[i],)
        counts[idx] += 1
    flat = counts.reshape(-1, N)
    probs = flat / flat.sum(axis=1, keepdims=True)
    total, n = 0.0, 0
    for i in range(order, len(test)):
        ctx = tuple(test[i - order:i])
        c = 0
        for v in ctx:
            c = c * N + int(v)
        total += -np.log(probs[c, int(test[i])])
        n += 1
    return total / n, n


def main():
    a = np.asarray(cc.load()[0], dtype=np.int64)
    pages = [np.asarray(p, dtype=np.int64) for p in cc.load()[1]]
    sr = np.asarray(solved_runes(), dtype=np.int64)
    res = {}

    # A. redundancy on the solved pages
    r1, n1 = cross_entropy(sr, 1)
    r2, n2 = cross_entropy(sr, 2)
    unif = np.log(N)
    res["redundancy"] = {"solved_runes": int(len(sr)), "H1_nats": float(r1), "H2_nats": float(r2),
                         "R1_nats": float(unif - r1), "R2_nats": float(unif - r2),
                         "test_runes_order1": n1, "test_runes_order2": n2,
                         "ledger_R_nats": 0.596,
                         "runes_to_pin_32_bits_measured": float(32 / ((unif - r2) / np.log(2))),
                         "runes_to_pin_32_bits_ledger": float(32 / (0.596 / np.log(2)))}

    # B. the master's prefix and suffix
    txt = io.open(MASTER, encoding="utf-8").read()
    master = np.asarray([RUNES.index(c) for c in txt if c in RUNES], dtype=np.int64)
    ours = "".join(RUNES[i] for i in a)
    mstr = "".join(RUNES[i] for i in master)
    off = mstr.find(ours)
    prefix = mstr[:off] if off >= 0 else ""
    suffix = mstr[off + len(ours):] if off >= 0 else ""

    def gram_hit(needle, hay, k=30):
        if len(needle) < k:
            return 0.0, 0
        g = {needle[i:i + k] for i in range(len(needle) - k + 1)}
        h = {hay[i:i + k] for i in range(len(hay) - k + 1)}
        return len(g & h) / len(g), len(g)

    solved_str = "".join(RUNES[i] for i in sr)
    ph, pn = gram_hit(prefix, solved_str)
    sh, sn = gram_hit(suffix, solved_str)
    res["master"] = {"length": int(len(master)), "corpus_offset": off, "prefix_len": len(prefix), "suffix_len": len(suffix),
                     "prefix_30gram_agreement_with_solved": float(ph), "prefix_grams": pn,
                     "suffix_30gram_agreement_with_solved": float(sh), "suffix_grams": sn,
                     "prefix_head": prefix[:60], "suffix_head": suffix[:60],
                     "prefix_is_solved_text": bool(ph > 0.9)}

    # C. per-page homogeneity of the doublets
    counts = np.array([int((p[1:] == p[:-1]).sum()) for p in pages])
    pairs = np.array([len(p) - 1 for p in pages])
    k = int(counts.sum())
    exp = k * pairs / pairs.sum()
    chi = float(((counts - exp) ** 2 / exp).sum())
    sims = []
    for _ in range(4000):
        draw = RNG.multinomial(k, pairs / pairs.sum())
        sims.append(float(((draw - exp) ** 2 / exp).sum()))
    sims = np.asarray(sims)
    res["homogeneity"] = {"doublets": k, "pages": int(len(pages)), "chi2": chi, "df": int(len(pages) - 1),
                          "mc_mean": float(sims.mean()), "mc_p": float((sims >= chi).mean()),
                          "per_page_max": int(counts.max()), "per_page_max_at": int(counts.argmax()),
                          "per_page_min": int(counts.min()), "per_page_zero_pages": int((counts == 0).sum()),
                          "counts": counts.tolist(), "page_pairs": pairs.tolist()}

    # D. the running key: solved plaintext over the unsolved corpus
    def score(p):
        q = np.bincount(sr, minlength=N).astype(float) + 0.5
        q /= q.sum()
        return float(np.mean(np.log(q[p])))

    K = sr
    best = {"score": -9e9}
    L = len(a)
    for sign in (1, -1):
        for o in range(len(K)):
            ks = np.resize(np.roll(K, -o), L)
            p = (a - ks) % N if sign == 1 else (ks - a) % N
            s = score(p)
            if s > best["score"]:
                best = {"score": s, "offset": int(o), "sign": sign}
    # plant: an English stream enciphered under this family must come back at the English reference
    # the plant must not be periodic, or the key's own period makes several offsets decode alike: sample a fresh English-like stream from the
    # order-2 model of the solved pages instead of repeating them
    counts = np.full((N,) * 2 + (N,), 0.1)
    for i in range(2, len(sr)):
        counts[sr[i - 2], sr[i - 1], sr[i]] += 1
    probs = counts / counts.sum(axis=2, keepdims=True)
    english = np.empty(L, dtype=np.int64)
    english[0], english[1] = int(sr[0]), int(sr[1])
    for i in range(2, L):
        english[i] = int(RNG.choice(N, p=probs[english[i - 2], english[i - 1]]))
    o_star, sign_star = 137, 1
    ks = np.resize(np.roll(K, -o_star), L)
    planted = (english + ks) % N if sign_star == 1 else (english - ks) % N
    plant_best = {"score": -9e9}
    for sign in (1, -1):
        for o in range(len(K)):
            ks2 = np.resize(np.roll(K, -o), L)
            p = (planted - ks2) % N if sign == 1 else (ks2 - planted) % N
            s = score(p)
            if s > plant_best["score"]:
                plant_best = {"score": s, "offset": int(o), "sign": sign}
    res["running_key"] = {"corpus_best": best, "plant_best": plant_best,
                          "english_reference": score(english), "uniform_reference": score(RNG.integers(0, N, L)),
                          "offsets_tested": int(len(K)), "signs": 2, "key_runes": int(len(K))}

    json.dump(res, open(OUT, "w"), indent=1)

    rd = res["redundancy"]
    print("R on solved pages: order-1 %.4f, order-2 %.4f nats/rune (test %d runes); ledger assumes 0.596"
          % (rd["R1_nats"], rd["R2_nats"], rd["test_runes_order2"]))
    print("   32-bit key pinned by %.1f runes measured, %.1f as the ledger states" % (rd["runes_to_pin_32_bits_measured"], rd["runes_to_pin_32_bits_ledger"]))
    ms = res["master"]
    print("master %d runes; corpus at %d; prefix %d, suffix %d; prefix 30-gram agreement with solved text %.3f"
          % (ms["length"], ms["corpus_offset"], ms["prefix_len"], ms["suffix_len"], ms["prefix_30gram_agreement_with_solved"]))
    print("   prefix head: %s" % ms["prefix_head"][:50])
    ho = res["homogeneity"]
    print("doublets per page: chi2 %.1f on %d df, MC mean %.1f, p %.3f; max %d on page %d, zero-doublet pages %d"
          % (ho["chi2"], ho["df"], ho["mc_mean"], ho["mc_p"], ho["per_page_max"], ho["per_page_max_at"], ho["per_page_zero_pages"]))
    rk = res["running_key"]
    print("running key: corpus best %.3f (offset %d, sign %d) against plant %.3f recovered at offset %d; english %.3f, uniform %.3f"
          % (rk["corpus_best"]["score"], rk["corpus_best"]["offset"], rk["corpus_best"]["sign"], rk["plant_best"]["score"],
             rk["plant_best"]["offset"], rk["english_reference"], rk["uniform_reference"]))


if __name__ == "__main__":
    main()
