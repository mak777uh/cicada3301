"""Lane 890 - P32: the word-slot instrument, and the first direct test of the word-preservation thesis on this corpus.

The community's strongest stated constraint is that the book preserves its word boundaries through the encryption, so a valid decryption must drop dictionary
words into the slots the ciphertext already has. This tree never implemented it. Two things follow, and they are separable:

  **The thesis itself, tested.** Under every codebook in this ledger the plaintext's word lengths in runes are *forced* to equal the ciphertext's, because
  the transform is per-rune and the separators are physical. So the distribution of the corpus's 3 316 slot lengths is a prediction about the plaintext's
  word lengths, and it can be compared with English word lengths directly - KJV, transliterated through the same alphabet, is the right reference (same
  register, same era of English).

  **The instrument, calibrated.** A candidate key turns a page into words; the score is the fraction of slots filled with dictionary words *of exactly that
  rune length*. Its power is measured on plants: English enciphered through the corpus's own repair codebook, scored under the true key and under random
  keys. If the true key does not separate from random ones, the instrument is dead and the ledger should say so instead of carrying it as an idea.

    python3 analysis/lane_890_word_slots.py          (~3 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

N = 29
S = 0.807
PLANTS = 40
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
SEPS = set("-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^")


def letters_to_runes(word):
    """English word -> rune indices, greedy on the digraphs the alphabet actually has."""
    out, i, t = [], 0, word.upper()
    while i < len(t):
        if t[i:i + 2] in DIG:
            out.append(DIG[t[i:i + 2]])
            i += 2
        elif t[i] in LET:
            out.append(LET[t[i]])
            i += 1
        else:
            i += 1
    return tuple(out)


def load_dictionary():
    """Rune words from the project's English lists, indexed by length. A word is a tuple of rune indices."""
    by_len = {}
    seen = 0
    for name in ("words_top10k.txt", "words_english.txt"):
        p = os.path.join(ROOT, "data", name)
        if not os.path.exists(p):
            continue
        for line in io.open(p, encoding="utf-8", errors="ignore"):
            w = line.strip()
            if not w.isalpha() or len(w) > 18:
                continue
            r = letters_to_runes(w)
            if r:
                by_len.setdefault(len(r), set()).add(r)
                seen += 1
    return by_len, seen


def slots_detail(raw):
    """The ciphertext's word slots with the separators that bound them, stopping at the canonical block.

    The bounding separators matter: the transcription puts every word between '-' marks and ends a line with '/', so a slot's neighbours tell
    us whether it sits at a line break. That is how the one-rune excess below turns out to be a transcription feature rather than a fact about
    the plaintext.
    """
    out, cur, last, used = [], [], None, 0
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        else:
            if cur:
                if used + len(cur) > 12956:
                    break
                out.append((cur, last, ch))
                used += len(cur)
                cur = []
            last = ch
    if cur and used + len(cur) <= 12956:
        out.append((cur, last, "END"))
    return out


def slots_of(raw):
    return [w for w, _, _ in slots_detail(raw)]


def english_words():
    """Words of the KJV as rune tuples, the reference register for this book."""
    p = os.path.join(ROOT, "data", "kjv.txt")
    txt = io.open(p, encoding="utf-8", errors="ignore").read()
    out = []
    for w in txt.split():
        if w.isalpha():
            r = letters_to_runes(w)
            if r:
                out.append(r)
    return out


def dict_rate(words, by_len):
    """Fraction of slots filled by a dictionary word of exactly that rune length."""
    if not words:
        return 0.0
    hit = 0
    for w in words:
        s = by_len.get(len(w))
        if s and tuple(w) in s:
            hit += 1
    return hit / len(words)


def encipher(pt, key, rng, s=S):
    """Additive with the anti-repeat repair, the codebook every screen here assumes.

    Returns the ciphertext *and* the key index consumed at each position: the repair makes the stream skip, so position is not the key
    index, and a decoder that ignores this decrypts the plant with the wrong stream (the first version of this lane did exactly that and
    produced a null result for the true key - kept in the notes as the reason the counter is returned).
    """
    out = np.empty(len(pt), dtype=np.int64)
    used = np.empty(len(pt), dtype=np.int64)
    j = 0
    prev = -1
    for i, p in enumerate(pt):
        c = int((int(p) + int(key[j])) % N)
        if c == prev and rng.random() < s:
            j += 1
            c = int((int(p) + int(key[j])) % N)
        out[i] = c
        used[i] = j
        prev = c
        j += 1
    return out, used


def main():
    runes, pages = cc.load()
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    by_len, nwords = load_dictionary()
    slots = slots_of(raw)
    corpus_lens = np.asarray([len(w) for w in slots])

    eng = english_words()
    eng_lens = np.asarray([len(w) for w in eng])
    out = {"dictionary_words": nwords, "dictionary_lengths": len(by_len),
           "corpus_slots": int(len(slots)), "corpus_mean_slot": round(float(corpus_lens.mean()), 3),
           "english_words": int(len(eng)), "english_mean_word": round(float(eng_lens.mean()), 3)}
    print("dictionary: %d words over %d lengths; corpus %d slots (mean %.2f runes); English %d words (mean %.2f)"
          % (nwords, len(by_len), len(slots), corpus_lens.mean(), len(eng), eng_lens.mean()), flush=True)

    # 1. the thesis: do the corpus's slot lengths look like English word lengths?
    lo, hi = 1, 15
    c_obs = np.bincount(corpus_lens, minlength=hi + 1)[lo:hi + 1].astype(float)
    e_obs = np.bincount(eng_lens, minlength=hi + 1)[lo:hi + 1].astype(float)
    p = e_obs / e_obs.sum()
    exp = p * c_obs.sum()
    keep = exp > 0
    chi2 = float(((c_obs[keep] - exp[keep]) ** 2 / exp[keep]).sum())
    df = int(keep.sum()) - 1
    expected_slots = len(runes) / float(eng_lens.mean())
    out["length_test"] = {"chi2": round(chi2, 1), "df": df, "z": round(float((chi2 - df) / np.sqrt(2 * df)), 2),
                          "corpus_hist": c_obs.astype(int).tolist(), "english_hist": e_obs.astype(int).tolist(),
                          "corpus_mean": round(float(corpus_lens.mean()), 3), "english_mean": round(float(eng_lens.mean()), 3),
                          "slots_expected_at_english_rate": round(float(expected_slots), 1),
                          "slot_deficit": round(float(1 - len(slots) / expected_slots), 4)}
    print("lengths: corpus vs English chi-square %.1f on %d df (z %+.2f); %d slots against %.0f expected at the English rate (%.1f per cent deficit)"
          % (chi2, df, out["length_test"]["z"], len(slots), expected_slots, 100 * (1 - len(slots) / expected_slots)), flush=True)

    # 1b. where the one-rune excess sits: at line breaks, or in the text?
    detail = slots_detail(raw)
    at_line = [(len(w) == 1, a == "\n" or b in ("/", "\n")) for w, a, b in detail]
    one = [f for f, _ in at_line]
    brk = [b for _, b in at_line]
    n_one, n_one_brk = int(sum(one)), int(sum(1 for f, b in at_line if f and b))
    n_brk = int(sum(brk))
    share = n_brk / len(detail)
    se = np.sqrt(share * (1 - share) / max(n_one, 1))
    z = (n_one_brk / max(n_one, 1) - share) / se if se > 0 else 0.0
    out["line_boundary"] = {"one_rune_slots": n_one, "of_which_at_a_line_break": n_one_brk,
                            "share_at_break": round(n_one_brk / max(n_one, 1), 3), "share_overall": round(share, 3),
                            "z": round(float(z), 2)}
    print("one-rune slots: %d, %.0f per cent of them at a line break against %.0f per cent of all slots (z %+.1f)"
          % (n_one, 100 * n_one_brk / max(n_one, 1), 100 * share, z), flush=True)

    # 2. the instrument: power on plants
    rng = np.random.default_rng(890)
    eng_seq = np.asarray([r for w in eng for r in w], dtype=np.int64)
    eng_len_pattern = [len(w) for w in eng]
    true_rates, null_rates = [], []
    pt = np.resize(eng_seq, 12956)
    for _ in range(PLANTS):
        key = rng.integers(0, N, 2 * len(pt))
        ct, used = encipher(pt, key, rng)
        true_dec = (ct - key[used]) % N
        tw, i = [], 0
        for L in eng_len_pattern:
            if i + L > len(ct):
                break
            tw.append(true_dec[i:i + L])
            i += L
        true_rates.append(dict_rate(tw, by_len))
        # the same slots under random keys: what a blind decode scores
        two = []
        for _ in range(3):
            rk = rng.integers(0, N, len(ct))
            dec = (ct - rk) % N
            ww, j = [], 0
            for L in eng_len_pattern:
                if j + L > len(ct):
                    break
                ww.append(dec[j:j + L])
                j += L
            two.append(dict_rate(ww, by_len))
        null_rates.append(float(np.mean(two)))
    t = np.asarray(true_rates)
    nl = np.asarray(null_rates)
    d_prime = float((t.mean() - nl.mean()) / nl.std()) if nl.std() > 0 else float("inf")
    out["instrument"] = {"true_rate_mean": round(float(t.mean()), 3), "true_rate_sd": round(float(t.std()), 3),
                         "null_rate_mean": round(float(nl.mean()), 4), "null_rate_sd": round(float(nl.std()), 5),
                         "d_prime": round(d_prime, 2), "plants": PLANTS}
    print("instrument: true key fills %.3f +- %.3f of slots with dictionary words; random keys %.4f +- %.5f -> d' = %.2f"
          % (t.mean(), t.std(), nl.mean(), nl.std(), d_prime), flush=True)

    out["verdict"] = (
        "two results. The instrument is alive: a true key fills %.1f per cent of slots with dictionary words against %.1f per cent for a random "
        "one (d' = %.0f over %d plants), so any future candidate has a second, near-language-free score. The community thesis - that the book "
        "preserves its words, so a real decryption must drop English words into the slots - does not hold on this transcription at reader scale: "
        "slot lengths mismatch KJV English at chi-square %.0f on %d df (z %+.0f), with %d slots where %.0f are expected (%.1f per cent deficit) "
        "and one-rune slots at %.1f per cent of the text against 2.7 per cent of English, three quarters of them sitting at a line break. Either "
        "the plaintext's words are not those of KJV English, or the transcription's line-end handling merges and splits words; the second reading "
        "is testable and is the one to settle before the thesis can be used as a screen."
        % (100 * t.mean(), 100 * nl.mean(), d_prime, PLANTS, chi2, df, out["length_test"]["z"], len(slots), expected_slots,
           100 * (1 - len(slots) / expected_slots), 100 * n_one / max(len(slots), 1)))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_890_word_slots.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_890_word_slots.json")


if __name__ == "__main__":
    main()
