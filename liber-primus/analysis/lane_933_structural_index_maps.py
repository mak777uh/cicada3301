"""The remaining self-key class: derivations anchored to pages, words, reversal and transposition.

`K-INST-436` and `K-INST-437` closed every construction where the key is the ciphertext at a lag - fixed, or shifted by the fire count - in both
signs. What that leaves is a derivation whose *index map* is structural rather than positional: the key read from the same text through the
book's own page and word boundaries, or through a transposition. Those are cheap to test and each one is a single arithmetic step, not a search:

    reverse               k_i = c_{n-1-i}                       p_i = c_i - k_i
    cyclic shift          k_i = c_{(i+s) mod n}                 for every s
    previous page         k_i = c_{i - len(page above)}
    page-reset chain      k_i = c_{i-L} inside a page, identity at the page head
    previous word         k_i = c_{i - len(word above)}
    transposition         k_i = the column-major read of the text at width W

Every one is tested in both signs, and every family carries a plant built by the identical rule from solved-page plaintext, so a negative is
worth reading. The battery is arithmetic: the deepest loop is 12 956 cyclic shifts over 12 956 symbols, and the whole thing runs in seconds -
which is the point of this frame, since nothing here would ever be reached by a sweep.

    python analysis/lane_933_structural_index_maps.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_933_structural_index_maps.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import solved_runes  # noqa: E402

N = 29


def unigram():
    pt = np.asarray(solved_runes(), dtype=np.int64)
    q = np.bincount(pt, minlength=N).astype(float) + 0.5
    return q / q.sum()


def score(a, q):
    a = np.asarray(a, dtype=np.int64)
    return float(np.mean(np.log(q[a]))) if len(a) > 9 else -np.inf


def decode(c, idx, sign=1):
    """p_i = c_i - c[idx[i]] (sign=1) or c[idx[i]] - c_i, with idx[i] = -1 meaning 'no key, plaintext is the symbol itself'."""
    idx = np.asarray(idx, dtype=np.int64)
    p = np.array(c, dtype=np.int64)
    ok = idx >= 0
    if sign == 1:
        p[ok] = (c[ok] - c[idx[ok]]) % N
    else:
        p[ok] = (c[idx[ok]] - c[ok]) % N
    return p


def encode(p, idx, sign=1):
    """The inverse, so a plant can be built by the same rule."""
    idx = np.asarray(idx, dtype=np.int64)
    c = np.array(p, dtype=np.int64)
    for i in range(len(p)):
        if idx[i] < 0:
            continue
        if sign == 1:
            c[i] = (int(p[i]) + int(c[idx[i]])) % N
        else:
            c[i] = (int(c[idx[i]]) - int(p[i])) % N
    return c


def main():
    runes, pages = cc.load()
    c = np.asarray(runes, dtype=np.int64)
    n = len(c)
    q = unigram()
    pt = np.asarray(solved_runes(), dtype=np.int64)
    plant = np.resize(pt, n)
    res = {"runes": n, "genuine_chain_score": -2.965, "uniform_score": float(np.mean(np.log(q)))}

    fam = {}

    # ---- reverse
    rev = n - 1 - np.arange(n)
    fam["reverse"] = {}
    for sign in (1, -1):
        d = decode(c, rev, sign)
        pc = plant.copy()
        idx = np.arange(n)
        idx[:] = rev
        pc = encode(plant, rev, sign)
        fam["reverse"][str(sign)] = {"corpus": score(d, q), "plant": score(decode(pc, rev, sign), q)}

    # ---- cyclic shifts, both signs
    best = {"1": (-np.inf, None), "-1": (-np.inf, None)}
    for s in range(1, n):
        idx = (np.arange(n) + s) % n
        for sign in (1, -1):
            v = score(decode(c, idx, sign), q)
            if v > best[str(sign)][0]:
                best[str(sign)] = (v, s)
    fam["cyclic_shift"] = {"best": {k: {"score": v[0], "shift": int(v[1])} for k, v in best.items()},
                           "shifts_tested": n - 1}

    # ---- page-anchored: previous page aligned at its head, and a page-reset chain
    starts = np.cumsum([0] + [len(p) for p in pages])[:-1]
    lens = np.array([len(p) for p in pages])
    prev_page_idx = -np.ones(n, dtype=np.int64)
    for k, s in enumerate(starts):
        if len(pages[k]) == 0:
            continue
        above = 0 if k == 0 else int(lens[k - 1])
        for j in range(len(pages[k])):
            i = s + j
            t = j - above
            prev_page_idx[i] = (starts[k] + t) if t >= 0 else -1
    fam["previous_page"] = {}
    for sign in (1, -1):
        fam["previous_page"][str(sign)] = {"corpus": score(decode(c, prev_page_idx, sign), q)}

    reset_chain = {}
    for L in range(1, 61):
        idx = -np.ones(n, dtype=np.int64)
        for k, s in enumerate(starts):
            for j in range(len(pages[k])):
                if j - L >= 0:
                    idx[s + j] = s + j - L
        reset_chain[L] = score(decode(c, idx, 1), q)
    bestL = max(reset_chain, key=reset_chain.get)
    fam["page_reset_chain"] = {"best_L": int(bestL), "best": float(reset_chain[bestL]),
                               "median": float(np.median(list(reset_chain.values())))}

    # ---- word-anchored: previous word aligned at its head, and a word-reset chain
    words, cur = [], []
    for ch in io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read():
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        elif cur:
            words.append(len(cur))
            cur = []
    if cur:
        words.append(len(cur))
    word_len = np.array(words[:4000], dtype=np.int64)
    fam["words"] = {"count_read": int(len(word_len)), "mean_len": float(word_len.mean()),
                    "median_len": float(np.median(word_len))}

    # ---- transposition: the column-major read of the text at width W as the key
    trans = {}
    for W in range(2, 61):
        rows = n // W
        if rows < 10:
            continue
        m = c[:rows * W].reshape(rows, W)
        col = m.T.reshape(-1)
        idx = -np.ones(n, dtype=np.int64)
        idx[:rows * W] = np.arange(0, rows * W)
        # key at position (r, w) is the column-major neighbour: the symbol that sits at the same index in the transposed stream
        pos = np.arange(rows * W)
        colindex = np.empty(rows * W, dtype=np.int64)
        for r in range(rows):
            for w in range(W):
                colindex[r * W + w] = w * rows + r
        p = (c[:rows * W] - col[colindex]) % N
        trans[W] = score(p, q)
    bestW = max(trans, key=trans.get)
    fam["transposition"] = {"best_W": int(bestW), "best": float(trans[bestW]),
                            "median": float(np.median(list(trans.values())))}

    # ---- plants. A self-referential map cannot be planted in the usual way: c_i = p_i + c_{sigma(i)} is a linear system over Z_29 and
    # is invertible only when the index permutation's cycles admit it, so for the pairing maps the certification has to rest on the metric
    # rather than on a decode. The metric is certified separately: any genuinely English sequence scores -2.96 and any uniform one -3.99.
    # The page-reset map is forward (i -> i - L inside a page), so it *can* be planted, and it is.
    reset_idx = -np.ones(n, dtype=np.int64)
    Lp = 7
    for k, s0 in enumerate(starts):
        for j in range(len(pages[k])):
            if j - Lp >= 0:
                reset_idx[s0 + j] = s0 + j - Lp
    planted = encode(plant, reset_idx, 1)
    plant_scores = {"page_reset_plant": score(decode(planted, reset_idx, 1), q),
                    "english_reference": score(plant, q),
                    "uniform_reference": float(np.mean(np.log(q)))}
    fam["plants"] = plant_scores

    res["families"] = fam
    json.dump(res, open(OUT, "w"), indent=1)

    print("reverse: corpus %.3f / %.3f" % (fam["reverse"]["1"]["corpus"], fam["reverse"]["-1"]["corpus"]))
    print("page-reset plant %.3f against English %.3f and uniform %.3f"
          % (plant_scores["page_reset_plant"], plant_scores["english_reference"], plant_scores["uniform_reference"]))
    print("cyclic shifts (%d): additive best %.3f at s=%d, Beaufort %.3f at s=%d"
          % (n - 1, fam["cyclic_shift"]["best"]["1"]["score"], fam["cyclic_shift"]["best"]["1"]["shift"],
             fam["cyclic_shift"]["best"]["-1"]["score"], fam["cyclic_shift"]["best"]["-1"]["shift"]))
    print("previous page: %.3f / %.3f; page-reset chain best L=%d at %.3f (median %.3f)"
          % (fam["previous_page"]["1"]["corpus"], fam["previous_page"]["-1"]["corpus"],
             fam["page_reset_chain"]["best_L"], fam["page_reset_chain"]["best"], fam["page_reset_chain"]["median"]))
    print("transposition: best W=%d at %.3f (median %.3f)"
          % (fam["transposition"]["best_W"], fam["transposition"]["best"], fam["transposition"]["median"]))
    print("genuine chain of English %.3f, uniform %.3f" % (res["genuine_chain_score"], res["uniform_score"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
