"""Lane 858 - the external audit's F1, decided: can the flagship decoder read the book's real alphabet?

What the audit says
-------------------
`lane_836_drift_cap3.score_drift_batch` decodes with

    p_of = (ct[i] - ks[i + drift]) % 29 ;  ok = p_of < 26 ;  val = src + logp[src_ps, ps]

and `logp` comes from `l834.trigram_model(letters(...))`, where `letters()` returns `ord(c) - 97` - the Latin
order a..z. So in Gematria space the gate `p < 26` **forbids Y (26), IA (27) and EA (28)**, and the model
scores Gematria index 18 (E) as if it were the Latin letter `s`, 24 (A) as `y`, and so on. The plant in the
same file is `plain = letters(...)[:LENGTH]`, which lives in a 26-letter alphabet the book does not have, so
it passes the gate by construction and measures power against the wrong alphabet. The audit calls the
consequence power = 0 against the real target and says every whole-book "0 read" is void until it is fixed:
E61/E67/E68/E70/E71, i.e. the six lanes that import this decoder (841 keytexts, 847 quagmires, 848 alphabet
integers, 850 clock, 851 clock null, 852 hash keys).

What is measured here
---------------------
  A. **Registration, no cipher involved.** Genuine runic plaintext (5 solved pages, 1 796 runes from
     `SOLVED-PAGES.json`) scored by the flagship's own model and gate, against uniform runes of the same
     length. Then the same plaintext scored by a *matched* model (bigrams in Gematria space, trained on the
     same English through the same rune mapping). The first pair cannot separate text from noise; the second
     must, by a wide margin. This is the falsifier in its cheapest form: it needs no keystream at all.
  B. **The true key, inside the decoder.** The same plaintext enciphered under a known keystream with the
     repair rule, then handed to `score_drift_batch` with its own true keystream. A decoder with power must
     return a finite score above every wrong key. Prediction if the audit is right: -inf, at the first
     forbidden rune.
  C. **The same decoder with the two defects repaired** (all 29 plaintext values allowed, matched rune-space
     model): the same plant, the true key ranked against 200 wrong keys.
  D. **Coverage.** What fraction of positions a correctly-decoded English plaintext would be forbidden at,
     hence the expected read length the broken gate imposes - the number that makes "read 155/186/180 of 256"
     look like a near miss when it is a structural death.

    python3 analysis/lane_858_alphabet_power.py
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
import lane_816_keytext_repair as k816  # noqa: E402
import lane_834_fire_multiplicity as l834  # noqa: E402
import lane_836_drift_cap3 as l836  # noqa: E402

N = 29
TRANSLIT = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T",
            "B", "E", "M", "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
INV = {}
for _i in sorted(range(N), key=lambda i: -len(TRANSLIT[i])):
    INV.setdefault(TRANSLIT[_i], _i)
FORBIDDEN = [i for i in range(N) if i >= 26]


def letters_to_runes(text):
    """Lossy transliteration -> Gematria indices, longest rune first (TH, NG, EO, OE, AE, IA, EA)."""
    out, i = [], 0
    t = text.upper()
    while i < len(t):
        for L in (2, 1):
            chunk = t[i:i + L]
            if chunk in INV:
                out.append(INV[chunk])
                i += L
                break
        else:
            i += 1
    return out


def solved_plaintext():
    """The five solved pages as one rune sequence, plus the transliteration it came from."""
    d = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    seq, txt = [], ""
    for p in d["pages"]:
        t = p["plaintext_transliteration"]
        txt += t
        seq.extend(letters_to_runes(t))
    return seq, txt


def rune_bigram_model(plain_rune_seq, smoothing=0.5):
    """A model in Gematria space: the registration the flagship does not have."""
    counts = np.full((N, N), smoothing)
    uni = np.full(N, smoothing)
    for a, b in zip(plain_rune_seq, plain_rune_seq[1:]):
        counts[a, b] += 1
        uni[b] += 1
    return np.log(counts / counts.sum(axis=1, keepdims=True)), np.log(uni / uni.sum())


def model_from_english(n=40000, smoothing=0.5):
    """English -> runes -> bigrams in Gematria space, from the same English source the flagship uses."""
    idx = l834.english(n)
    txt = "".join(chr(65 + int(v) % 26) for v in idx)
    return rune_bigram_model(letters_to_runes(txt), smoothing)


def score_seq(seq, logp, logu, gate26):
    """Exactly the flagship's scoring rule, with the gate switchable: sum over bigrams, -inf on a forbidden value."""
    if gate26 and seq[0] >= 26:
        return -np.inf, 0
    s = float(logu[seq[0]])
    for i in range(1, len(seq)):
        if gate26 and seq[i] >= 26:
            return -np.inf, i
        s += float(logp[seq[i - 1], seq[i]])
    return s, len(seq)


def main():
    out = {}
    plain, txt = solved_plaintext()
    n = len(plain)
    cnt = np.bincount(plain, minlength=N)
    forbidden_share = float(cnt[26:].sum() / n)
    out["A_registration"] = {
        "plaintext_runes": n,
        "y_ia_ea": {"Y": int(cnt[26]), "IA": int(cnt[27]), "EA": int(cnt[28])},
        "forbidden_share": round(forbidden_share, 4),
        "audit_figure": "21 Y, 2 IA, 9 EA in 776 characters of LP1_REAL (their own count)",
        "expected_read_length_if_gate26": round(1.0 / forbidden_share, 1) if forbidden_share else None,
    }
    print("genuine plaintext:", n, "runes; Y %d, IA %d, EA %d -> %.2f %% forbidden by p<26"
          % (cnt[26], cnt[27], cnt[28], 100 * forbidden_share), flush=True)

    # the flagship's model and gate, on text vs noise
    latin_text = l836.letters(40000)
    logp_flagship, logu_flagship = l836.trigram_model(latin_text[20000:])
    s_text, stop_text = score_seq(plain, logp_flagship, logu_flagship, gate26=True)
    rng = random.Random(3301)
    noise_scores, noise_stops = [], []
    for _ in range(200):
        noise = [rng.randrange(N) for _ in range(n)]
        s, st = score_seq(noise, logp_flagship, logu_flagship, gate26=True)
        noise_scores.append(s)
        noise_stops.append(st)
    finite_noise = [s for s in noise_scores if np.isfinite(s)]
    out["A_registration"]["flagship_model"] = {
        "text_score": None if not np.isfinite(s_text) else round(s_text / n, 4),
        "text_stop_index": int(stop_text),
        "noise_finite": len(finite_noise),
        "noise_score_mean": round(float(np.mean(finite_noise)) / n, 4) if finite_noise else None,
        "noise_stop_mean": round(float(np.mean(noise_stops)), 1),
    }
    print("flagship model + p<26 gate on genuine plaintext:",
          out["A_registration"]["flagship_model"], flush=True)

    # a matched model in Gematria space, same text, same noise
    logp_rune, logu_rune = model_from_english()
    s_text_r, _ = score_seq(plain, logp_rune, logu_rune, gate26=False)
    noise_r = []
    for _ in range(200):
        noise = [rng.randrange(N) for _ in range(n)]
        noise_r.append(score_seq(noise, logp_rune, logu_rune, gate26=False)[0])
    out["A_registration"]["matched_model"] = {
        "text_score_per_rune": round(s_text_r / n, 4),
        "noise_score_per_rune": round(float(np.mean(noise_r)) / n, 4),
        "noise_sd_per_rune": round(float(np.std(noise_r, ddof=1)) / n, 4),
        "z": round(float((s_text_r - np.mean(noise_r)) / np.std(noise_r, ddof=1)), 1),
        "separation_nats_per_rune": round(float((s_text_r - np.mean(noise_r)) / n), 3),
    }
    print("matched rune-space model:", out["A_registration"]["matched_model"], flush=True)

    # ---- B. the true key inside the flagship decoder
    LEN = 400
    krng = random.Random(2027)
    true_ks = [krng.randrange(N) for _ in range(LEN + 600)]
    seg = plain[:LEN]
    ct, fires, _ = k816.encode(seg, true_ks)
    ks = np.asarray(true_ks[:len(ct) + 600], dtype=np.int64)[None, :]
    sc, stop = l836.score_drift_batch(ct, ks, logp_flagship, logu_flagship, cap=3, max_drift=520)
    # the score the decoder *would* have given if the plaintext had been allowed
    direct, _ = score_seq(seg, logp_flagship, logu_flagship, gate26=True)
    out["B_true_key_in_flagship"] = {
        "segment": len(ct), "fires": fires,
        "score": None if not np.isfinite(sc[0]) else round(float(sc[0]) / len(ct), 4),
        "stop_index": int(stop),
        "direct_score_same_rule": None if not np.isfinite(direct) else round(direct / len(ct), 4),
        "verdict": "the decoder returns -inf on its own true key" if not np.isfinite(sc[0]) else "finite",
    }
    print("B true key in the flagship:", out["B_true_key_in_flagship"], flush=True)

    # ---- C. repaired: all 29 allowed, matched model, same plant, true key against 200 wrong keys
    def score_repaired(ct, ksm, logp, logu, cap=3, max_drift=520):
        K, nn, D = len(ksm), len(ct), max_drift
        kk = np.asarray(ksm, dtype=np.int64)
        if kk.shape[1] < nn + D:
            kk = np.resize(kk, (K, nn + D))
        kk = kk[:, :nn + D]
        arr = np.asarray(ct, dtype=np.int64)
        offs = np.arange(D + 1)
        score = np.full((K, D + 1), -np.inf)
        prev = np.zeros((K, D + 1), dtype=np.int64)
        for i in range(nn):
            p_of = (arr[i] - kk[:, i + offs]) % N
            ok = p_of < N                      # every Gematria value is legal: the fix
            if i == 0:
                score = np.where(ok & (offs[None, :] == 0), logu[p_of], -np.inf)
                prev = p_of
                continue
            best = np.full((K, D + 1), -np.inf)
            for k in range(cap + 1):
                if k == 0:
                    src, src_p = score, prev
                else:
                    src = np.full((K, D + 1), -np.inf)
                    src_p = np.zeros((K, D + 1), dtype=np.int64)
                    src[:, k:] = score[:, :D + 1 - k]
                    src_p[:, k:] = prev[:, :D + 1 - k]
                val = src + logp[src_p, p_of]
                if k:
                    legal = np.isfinite(src)
                    for m in range(1, k + 1):
                        idx = i + offs - m
                        legal &= (p_of + kk[:, np.clip(idx, 0, None)]) % N == arr[i - 1]
                    val = np.where(legal, val, -np.inf)
                best = np.maximum(best, val)
            score = np.where(ok, best, -np.inf)
            prev = p_of
        return score.max(axis=1)

    wrong = [[rng.randrange(N) for _ in range(len(ct) + 600)] for _ in range(200)]
    all_ks = np.asarray([true_ks[:len(ct) + 600]] + wrong, dtype=np.int64)
    rep = score_repaired(ct, all_ks, logp_rune, logu_rune)
    order = np.argsort(-rep)
    rank = int(np.flatnonzero(order == 0)[0]) + 1
    out["C_repaired"] = {
        "true_key_score_per_rune": round(float(rep[0]) / len(ct), 4),
        "best_wrong_per_rune": round(float(np.max(rep[1:])) / len(ct), 4),
        "wrong_mean_per_rune": round(float(np.mean(rep[1:])) / len(ct), 4),
        "true_key_rank_of_201": rank,
        "recovered": bool(np.isfinite(rep[0])),
    }
    print("C repaired decoder:", out["C_repaired"], flush=True)

    # ---- D. how the gate caps a read: the longest run without a forbidden value in real plaintext
    longest = cur = 0
    for x in plain:
        cur = 0 if x >= 26 else cur + 1
        longest = max(longest, cur)
    out["D_gate_cap"] = {"longest_forbidden_free_run": longest,
                         "plaintext_runes": n,
                         "note": "with p < 26 the flagship cannot read past this many runes of real plaintext, "
                                 "however right the key is"}
    print("D gate cap:", out["D_gate_cap"], flush=True)

    with io.open(os.path.join(HERE, "lane_858_alphabet_power.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_858_alphabet_power.json")


if __name__ == "__main__":
    main()
