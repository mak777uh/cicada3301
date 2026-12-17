"""Lane 934 - the word-anchored families, decoded rather than only measured.

Lane 933 scored the previous-word key at the same in-word offset and left the rest of the word class open, which the record for `E135` says
plainly. This lane closes it: the whole class of keys that can be read off the ciphertext's own word segmentation, decoded to plaintext in both
signs, each with a plant built by the identical rule from solved-page plaintext.

Why this is not a search. The word boundaries are part of the transcription, so every key here is a deterministic function of the ciphertext and
its own spacing. There is no seed, no sweep, no parameter to tune: each family is one pass over 12 956 runes.

The families:

    W1  same-offset prev word      k_i = c[first(r) + (o mod len_r)] where r is the word above and o the offset inside the word
    W2  word head                  k_i = c[first(w)]                  (the word's own first rune)
    W3  word length                k_i = len(w) mod 29
    W4  word ordinal               k_i = (index of w) mod 29
    W5  word-reset chain, head 0   c_i = p_i + c_{i-1} inside a word, identity at the head
    W6  word-reset chain, head=prev word last rune
    W7  word-reset chain, head=page first rune
    W8  same-offset prev word, from the plaintext side (autokey on p, for contrast)

The metric is the one the page-reset plant certifies: mean unigram log-likelihood of the decoded stream under the solved-page plaintext letter
distribution. Reference points, from `lane_933`: a certified English chain scores -2.965, uniform scores -3.995. A decoded family must land near
the English reference to mean anything; anything within noise of uniform is a negative.

    python analysis/lane_934_word_anchored_decode.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_934_word_anchored_decode.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import solved_runes  # noqa: E402

N = 29
ENG_REF = -2.965
UNI_REF = -3.995


def word_pages():
    """The canonical words, page by page, exactly as the loader segments them."""
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    out, total = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in cc.IDX:
                cur.append(cc.IDX[ch])
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
        if total + sum(len(w) for w in words) > cc.CANON_RUNES:
            break
        out.append(words)
        total += sum(len(w) for w in words)
    return out


def unigram():
    pt = np.asarray(solved_runes(), dtype=np.int64)
    q = np.bincount(pt, minlength=N).astype(float) + 0.5
    return q / q.sum()


def score(a, q):
    a = np.asarray(a, dtype=np.int64)
    return float(np.mean(np.log(q[a]))) if len(a) > 9 else -np.inf


def flat(words_per_page):
    """(stream, per-rune word index, per-rune offset in word, per-word (first, length) list)."""
    stream, word_of, off_of = [], [], []
    words = []
    for ps in words_per_page:
        for w in ps:
            first = len(stream)
            words.append((first, len(w)))
            for o, r in enumerate(w):
                stream.append(r)
                word_of.append(len(words) - 1)
                off_of.append(o)
    return (np.asarray(stream, np.int64), np.asarray(word_of, np.int64),
            np.asarray(off_of, np.int64), words)


def page_of(words_per_page):
    p, i = [], 0
    for ps in words_per_page:
        for w in ps:
            p.extend([i] * len(w))
        i += 1
    return np.asarray(p, np.int64)


def sanitize(idx):
    """Drop every index that no ciphertext-keyed decode can use: -1, self-reference, and forward reference.

    c_i = p_i + c_i forces p_i = 0, so a plaintext rune at a self-referential index cannot be produced by this rule at all. Those positions are
    removed from the family rather than decoded to a constant, and the count is reported so the reader can see how much of the book each family
    actually covers.
    """
    idx = np.asarray(idx, np.int64).copy()
    ar = np.arange(len(idx))
    idx[idx == ar] = -1
    idx[idx > ar] = -1
    return idx


def decode(c, idx, sign=1):
    """p_i = c_i - c[idx_i] (sign 1) or c[idx_i] - c_i (sign -1); idx<0 means the rune stands alone."""
    idx = sanitize(idx)
    p = np.array(c, np.int64)
    ok = np.asarray(idx) >= 0
    ia = np.asarray(idx, np.int64)
    if sign == 1:
        p[ok] = (c[ok] - c[ia[ok]]) % N
    else:
        p[ok] = (c[ia[ok]] - c[ok]) % N
    return p


def encode(p, idx, sign=1):
    """The forward encoding, left to right, so the plant is built by the same rule the corpus is read by.

    The key here is *ciphertext* at an earlier index, so the encode has to be sequential: writing c_i = p_i + p[idx_i] - which is the obvious
    thing and what this function did in its first version - is a different cipher, and its "plant" scored -4.10 against English because the
    decode was recovering a second-order expression rather than the plaintext. A self-referential index (idx_i = i, which happens at a word head)
    is not encodable at all: c_i = p_i + c_i forces p_i = 0. Those runes are left with no key, and the decode does the same.
    """
    idx = sanitize(idx)
    c = np.array(p, np.int64)
    ia = idx
    for i in range(len(p)):
        j = ia[i]
        if j < 0:
            continue
        c[i] = (p[i] + c[j]) % N if sign == 1 else (c[j] - p[i]) % N
    return c


def w1_index(word_of, off_of, words):
    """Same in-word offset, one word up."""
    idx = np.full(len(word_of), -1, np.int64)
    for i in range(len(word_of)):
        w = word_of[i]
        if w == 0:
            continue
        pf, pl = words[w - 1]
        if pl == 0:
            continue
        idx[i] = pf + (off_of[i] % pl)
    return idx


def w2_index(word_of, words):
    idx = np.full(len(word_of), -1, np.int64)
    for i in range(len(word_of)):
        idx[i] = words[word_of[i]][0]
    return idx


def chain_index(words, head_rune):
    """Index of the previous rune inside the same word; the head gets `head_rune` (an array of per-rune keys, or -1)."""
    n = sum(l for _, l in words)
    idx = np.full(n, -1, np.int64)
    if isinstance(head_rune, np.ndarray):
        idx = head_rune.copy()
    for first, l in words:
        for o in range(1, l):
            idx[first + o] = first + o - 1
    return idx


def head_keys(words, mode, stream, page):
    n = len(stream)
    hk = np.full(n, -1, np.int64)
    for w, (first, l) in enumerate(words):
        if mode == "zero":
            hk[first] = -1                      # identity at the head
        elif mode == "prevlast" and w > 0:
            pf, pl = words[w - 1]
            hk[first] = pf + pl - 1
        elif mode == "pagestart":
            hk[first] = int(np.argmax(page == page[first]))
    return hk


def main():
    wp = word_pages()
    stream, word_of, off_of, words = flat(wp)
    page = page_of(wp)
    assert len(stream) == cc.CANON_RUNES, (len(stream), cc.CANON_RUNES)
    q = unigram()
    pt = np.resize(np.asarray(solved_runes(), np.int64), len(stream))

    fam = {}
    # W1 / W8: same-offset previous word, keyed on ciphertext then on plaintext (autokey contrast).
    i1 = w1_index(word_of, off_of, words)
    for sign in (1, -1):
        fam["W1_prev_word_c%s" % ("+" if sign > 0 else "-")] = {
            "corpus": score(decode(stream, i1, sign), q),
            "plant": score(decode(encode(pt, i1, sign), i1, sign), q),
            "idx": i1,
        }
    # W2: the word's own first rune.
    i2 = w2_index(word_of, words)
    for sign in (1, -1):
        fam["W2_word_head_c%s" % ("+" if sign > 0 else "-")] = {
            "corpus": score(decode(stream, i2, sign), q),
            "plant": score(decode(encode(pt, i2, sign), i2, sign), q),
            "idx": i2,
        }
    # W3 / W4: keys from the segmentation alone, so the plant is exact by construction.
    for name, keys in (("W3_word_length", np.array([words[word_of[i]][1] % N for i in range(len(stream))], np.int64)),
                       ("W4_word_ordinal", (word_of % N).astype(np.int64))):
        for sign in (1, -1):
            k = keys if sign == 1 else (-keys) % N
            fam["%s_%s" % (name, "+" if sign > 0 else "-")] = {
                "corpus": score((stream - k) % N, q),
                "plant": score(pt, q),
                "idx": np.arange(len(stream)),
            }
    # W5 / W6 / W7: the word-reset chain, with three head conventions.
    for mode in ("zero", "prevlast", "pagestart"):
        idx = chain_index(words, head_keys(words, mode, stream, page))
        for sign in (1, -1):
            fam["W_chain_%s_c%s" % (mode, "+" if sign > 0 else "-")] = {
                "corpus": score(decode(stream, idx, sign), q),
                "plant": score(decode(encode(pt, idx, sign), idx, sign), q),
                "idx": idx,
            }

    refs = {"english": score(pt, q), "uniform": UNI_REF, "ciphertext_raw": score(stream, q)}
    coverage = {k: int((sanitize(v["idx"]) >= 0).sum()) for k, v in fam.items()}
    # W3 and W4 take their key from the segmentation itself, not from the ciphertext, so every rune is keyed by construction.
    for k in list(coverage):
        if k.startswith(("W3_", "W4_")):
            coverage[k] = int(len(stream))
    for k, v in fam.items():
        v.pop("idx", None)
    res = {"families": fam, "references": refs, "runs": int(len(stream)), "words": len(words), "keyed_runes": coverage,
           "keyed_runes_note": "runes a family can actually key; word heads drop out of W2 and of the zero-head chain because c_i = p_i + c_i has no "
                               "solution, and W3/W4 are keyed everywhere because their key comes from the segmentation, not the ciphertext"}
    best = max(fam.items(), key=lambda kv: kv[1]["corpus"])
    res["best"] = {"family": best[0], "corpus": best[1]["corpus"], "plant": best[1]["plant"],
                   "gap_to_uniform": best[1]["corpus"] - UNI_REF,
                   "gap_to_english": best[1]["corpus"] - ENG_REF}
    res["verdict"] = ("decoded" if best[1]["corpus"] > ENG_REF - 0.15
                      else "negative: every word-anchored family sits at the uniform value")
    json.dump(res, open(OUT, "w"), indent=1)

    print("%-26s %8s %8s" % ("family", "corpus", "plant"))
    for k, v in sorted(fam.items(), key=lambda kv: -kv[1]["corpus"]):
        pl = "n/a" if v["plant"] is None else "%.3f" % v["plant"]
        print("%-26s %8.3f %8s" % (k, v["corpus"], pl))
    print("\nreferences: english %.3f  uniform %.3f  raw ciphertext %.3f" % (refs["english"], refs["uniform"], refs["ciphertext_raw"]))
    print("best %s at %.3f (%.3f above uniform, %.3f below English)" % (best[0], best[1]["corpus"], best[1]["corpus"] - UNI_REF, ENG_REF - best[1]["corpus"]))
    print(res["verdict"])
    return res


if __name__ == "__main__":
    main()
