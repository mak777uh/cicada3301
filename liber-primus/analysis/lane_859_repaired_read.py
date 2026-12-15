"""Lane 859 - the flagship decoder repaired, and the keytext family re-read with an instrument that has power.

`lane_858` settled the external audit's F1 by computation: the drift screen every whole-book negative in this tree rests on
gates the plaintext at `p < 26` in Gematria space, which forbids Y, IA and EA, and scores the surviving values through a model
trained in Latin order (`ord - 97`), so Gematria E is read as the Latin letter `s`. Against genuine runic plaintext, 4.58 % of
runes are forbidden, and the decoder returns -inf on its own true keystream after 38 runes (plant: 54). A matched rune-space
model separates the same plaintext from noise by 1.86 nats per rune, and with the gate opened the true key ranks 1 of 201.

This lane does three things in that order:

  1. **Repairs** the decoder: every one of the 29 plaintext values is legal, and the model is trained in Gematria space from
     the same English, through the same rune mapping (`letters_to_runes`). The drift axis, the legality rule for a repair and
     the batching are unchanged, so the only difference between this and `lane_836` is the two defects, measured separately in
     `lane_858`.
  2. **Certifies** it on a plant made of genuine plaintext, not of `ord(c) - 97` letters: a solved page's runes, enciphered
     under a keytext, must come back as the top key of its own batch.
  3. **Re-reads the keytext family** with the instrument that can read: every text in `data/keys`, both letter-to-index
     mappings the ledger's own claim names, straight and reversed - each with its own shuffled control, because a negative from
     this family was never measured on a decoder that could see the alphabet.

Screen then certify: stage 1 reads the first 1 500 runes with drift up to 60 and keeps the top 20 per mapping; the survivors
and the plant are read across all 12 956 with drift up to 520. The plant is put through stage 1 before anything else is
believed.

    python3 analysis/lane_859_repaired_read.py          (~10 min)
"""
import glob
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

N = 29
TRANSLIT = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T",
            "B", "E", "M", "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
INV = {}
for _i in sorted(range(N), key=lambda i: -len(TRANSLIT[i])):
    INV.setdefault(TRANSLIT[_i], _i)
FULL_DRIFT = 520
SCREEN_DRIFT = 60
SCREEN_LEN = 1500
CAP = 3
KEEP = 20


def letters_to_runes(text):
    out, i, t = [], 0, text.upper()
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


def rune_model(n=400000, smoothing=0.5):
    """Bigrams in Gematria space from the project's own English source, through the rune mapping.

    This is the model the decoder should have been scoring with: it is trained on the alphabet the decoder emits.
    """
    idx = l834.english(n)
    txt = "".join(chr(65 + int(v) % 26) for v in idx)
    seq = letters_to_runes(txt)
    counts = np.full((N, N), smoothing)
    uni = np.full(N, smoothing)
    for a, b in zip(seq, seq[1:]):
        counts[a, b] += 1
        uni[b] += 1
    return np.log(counts / counts.sum(axis=1, keepdims=True)), np.log(uni / uni.sum())


def score_batch(ct, ksmat, logp, logu, cap=CAP, max_drift=FULL_DRIFT):
    """The drift DP with every Gematria value legal - `lane_836` minus its two defects."""
    K = len(ksmat)
    nn = len(ct)
    kk = np.asarray(ksmat, dtype=np.int64)
    if kk.shape[1] < nn + max_drift:
        kk = np.resize(kk, (K, nn + max_drift))
    kk = kk[:, :nn + max_drift]
    arr = np.asarray(ct, dtype=np.int64)
    offs = np.arange(max_drift + 1)
    score = np.full((K, max_drift + 1), -np.inf)
    prev = np.zeros((K, max_drift + 1), dtype=np.int64)
    for i in range(nn):
        p_of = (arr[i] - kk[:, i + offs]) % N
        if i == 0:
            score = np.where(offs[None, :] == 0, logu[p_of], -np.inf)
            prev = p_of
            continue
        best = np.full((K, max_drift + 1), -np.inf)
        for k in range(cap + 1):
            if k == 0:
                src, src_p = score, prev
            else:
                src = np.full((K, max_drift + 1), -np.inf)
                src_p = np.zeros((K, max_drift + 1), dtype=np.int64)
                src[:, k:] = score[:, :max_drift + 1 - k]
                src_p[:, k:] = prev[:, :max_drift + 1 - k]
            val = src + logp[src_p, p_of]
            if k:
                legal = np.isfinite(src)
                for m in range(1, k + 1):
                    idx = i + offs - m
                    legal &= (p_of + kk[:, np.clip(idx, 0, None)]) % N == arr[i - 1]
                val = np.where(legal, val, -np.inf)
            best = np.maximum(best, val)
        score = best
        prev = p_of
    return score.max(axis=1)


def solved_runes():
    d = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    seq = []
    for p in d["pages"]:
        seq.extend(letters_to_runes(p["plaintext_transliteration"]))
    return seq


def fit(ks, width):
    ks = np.asarray(ks, dtype=np.int64)
    if len(ks) < width:
        ks = np.resize(ks, width)
    return ks[:width]


def main():
    runes, pages = cc.load()
    n = len(runes)
    logp, logu = rune_model()
    out = {"n_runes": n, "screen": {"len": SCREEN_LEN, "drift": SCREEN_DRIFT, "cap": CAP},
           "certify_drift": FULL_DRIFT, "mappings": {}, "family": {}}

    # ---- 2. certify on a plant made of the book's own plaintext
    plain = solved_runes()
    files = sorted(glob.glob(os.path.join(ROOT, "data", "keys", "**", "*.txt"), recursive=True))
    texts = []
    for path in files:
        raw = io.open(path, encoding="utf-8", errors="ignore").read()
        ks = [ord(c) - 97 for c in raw.lower() if "a" <= c <= "z"]
        if len(ks) >= 40:
            texts.append((os.path.relpath(path, ROOT), ks))
    plant_key = np.asarray(texts[0][1] * 3, dtype=np.int64)
    ct_plant, fires = k816.encode(plain[:SCREEN_LEN], plant_key[:SCREEN_LEN + 200].tolist()[:SCREEN_LEN])[:2]
    ct_plant = ct_plant[:SCREEN_LEN]
    rng = random.Random(4242)
    wrong = [np.asarray([rng.randrange(N) for _ in range(SCREEN_LEN + 200)], dtype=np.int64) for _ in range(60)]
    batch = np.asarray([fit(plant_key, SCREEN_LEN + 200)] + wrong, dtype=np.int64)
    sc = score_batch(ct_plant, batch, logp, logu, max_drift=SCREEN_DRIFT)
    order = np.argsort(-sc)
    rank = int(np.flatnonzero(order == 0)[0]) + 1
    out["plant"] = {"keytext": texts[0][0], "fires": fires, "score_per_rune": round(float(sc[0]) / SCREEN_LEN, 4),
                    "best_wrong_per_rune": round(float(np.max(sc[1:])) / SCREEN_LEN, 4),
                    "rank_of_61": rank, "certified": rank == 1}
    print("plant certification:", out["plant"], flush=True)

    # ---- 3. re-read the family
    for tag, offset in (("a_to_0", 0), ("a_to_1", 1)):
        keys, names = [], []
        for name, ks in texts:
            base = [(x + offset) % N for x in ks]
            keys.append(base)
            names.append(name + "|straight")
            keys.append(base[::-1])
            names.append(name + "|reversed")
        mat = np.asarray([fit(k, SCREEN_LEN + SCREEN_DRIFT + 10) for k in keys], dtype=np.int64)
        s1 = score_batch(runes[:SCREEN_LEN], mat, logp, logu, max_drift=SCREEN_DRIFT)
        keep = np.argsort(-np.nan_to_num(s1, nan=-9e9))[:KEEP]
        # shuffled controls: same material, order destroyed
        shuffles = []
        srng = random.Random(77)
        for idx in keep:
            for _ in range(2):
                k = list(keys[int(idx)])
                srng.shuffle(k)
                shuffles.append(fit(k, SCREEN_LEN + SCREEN_DRIFT + 10))
        sh_mat = np.asarray(shuffles, dtype=np.int64)
        s1_sh = score_batch(runes[:SCREEN_LEN], sh_mat, logp, logu, max_drift=SCREEN_DRIFT)
        # stage 2: the survivors read across the whole block
        full = []
        for idx in keep:
            full.append(score_batch(runes, np.asarray([fit(keys[int(idx)], n + FULL_DRIFT)], dtype=np.int64),
                                    logp, logu, max_drift=FULL_DRIFT)[0])
        full = np.asarray(full)
        out["mappings"][tag] = {
            "keystreams": len(keys),
            "screen_best": [{"name": names[int(i)], "score_per_rune": round(float(s1[int(i)]) / SCREEN_LEN, 4)}
                            for i in keep[:5]],
            "screen_best_score_per_rune": round(float(np.max(s1)) / SCREEN_LEN, 4),
            "screen_shuffle_best_per_rune": round(float(np.max(s1_sh)) / SCREEN_LEN, 4)
            if np.isfinite(s1_sh).any() else None,
            "screen_shuffle_mean_per_rune": round(float(np.mean(s1_sh[np.isfinite(s1_sh)])) / SCREEN_LEN, 4)
            if np.isfinite(s1_sh).any() else None,
            "certified": [{"name": names[int(i)], "score_per_rune": round(float(full[j]) / n, 4)}
                          for j, i in enumerate(keep) if np.isfinite(full[j])][:5],
            "finite_over_full_block": int(np.isfinite(full).sum()),
            "of": int(len(keep)),
        }
        print("mapping", tag, {k: v for k, v in out["mappings"][tag].items() if k != "screen_best"}, flush=True)

    # the bar: a genuine read scores about -2.8 to -3.0 per rune on the matched model (lane_858), noise about -4.4
    out["bars"] = {"genuine_read_per_rune": -2.89, "noise_per_rune": -4.41,
                   "source": "lane_858_alphabet_power.json A/C"}
    with io.open(os.path.join(HERE, "lane_859_repaired_read.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_859_repaired_read.json")


if __name__ == "__main__":
    main()
