"""Take the plaintext from the ciphertext along the book-guided path, and hash it.

Their own challenge text settles what the plaintext is: "lightly edited public-domain English that is not in this
repository".  That is exactly what we see - Wells ch. I with ~8% divergence - and it also settles what the book is for.
The book must not be *copied* into the answer (it demonstrably is not any window of it, K-INST-251); it must be used to
choose the path: the key phase and the filter's skip decisions.  Once the path is right, the plaintext is what the cipher
says, plain = ciphertext - key, edits and all.

lane_614 built its candidate by copying the book's runes at the chosen positions, which is the wrong way round.  This one
takes the chosen path and reads the plaintext off the ciphertext, then hashes it: whole, and every 100-rune block.
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
KEY = np.asarray([20, 23, 19, 24, 4, 10, 6, 3], dtype=np.int64)
PAY, PEN_S = 10, 6
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]
SLOTS = {t: set(com[t]["block_hashes_padded"]) for t in ("1", "2", "3")}
WHOLE = {t: com[t]["plaintext_sha256"] for t in ("1", "2", "3")}


def translit(text):
    out, up, i = [], text.upper(), 0
    while i < len(up):
        for t, idx in TRANS:
            if up.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            a = ALIAS.get(up[i])
            if a is not None:
                out.append(a)
            i += 1
    return np.asarray(out, dtype=np.int64)


raw_txt = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw_txt[raw_txt.find("*** START OF THIS PROJECT GUTENBERG"):raw_txt.find("*** END OF THIS PROJECT GUTENBERG")]
book = translit(body)
a_off = "".join("%02d" % v for v in book).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
slots, whole = SLOTS["1"], WHOLE["1"]


def path_and_plain(cipher, D=300, dpen=8, key=KEY):
    W = 2 * D + 1
    neg = -10 ** 9
    best = np.full((8, W), neg, dtype=np.int64)
    best[0, D] = 0
    back = np.zeros((len(cipher), 8, W), dtype=np.int8)
    deltas = np.arange(W) - D
    for i in range(len(cipher)):
        c = int(cipher[i])
        gidx = i + a_off + deltas
        ok = (gidx >= 0) & (gidx < len(book))
        p = np.where(ok, book[np.clip(gidx, 0, len(book) - 1)], 0)
        r = (c - p) % N
        prev = best
        skip = np.full_like(prev, neg)
        skip[1:] = prev[:-1] - PEN_S
        skip[0] = prev[7] - PEN_S
        dm = np.full_like(prev, neg)
        dm[:, 1:] = prev[:, :-1] - dpen
        dp_ = np.full_like(prev, neg)
        dp_[:, :-1] = prev[:, 1:] - dpen
        cand = np.stack([prev, skip, dm, dp_])
        back[i] = cand.argmax(axis=0)
        nxt = cand.max(axis=0)
        for s in range(8):
            nxt[s] += np.where(ok & (r == key[(i + deltas + s) % 8]), PAY, 0)
        best = nxt
    s, d = np.unravel_index(int(best.argmax()), best.shape)
    phase = np.zeros(len(cipher), dtype=np.int64)
    for i in range(len(cipher) - 1, -1, -1):
        phase[i] = (i + (d - D) + s) % 8
        mv = int(back[i, s, d])
        if mv == 1:
            s = (s - 1) % 8
        elif mv == 2:
            d -= 1
        elif mv == 3:
            d += 1
    plain = (cipher - key[phase]) % N
    return plain, int(best.max())


def test(seq, label, tier="1"):
    s = "".join("%02d" % int(v) for v in seq)
    hits = [b // 100 for b in range(0, len(seq) - 99, 100)
            if hashlib.sha256("".join("%02d" % int(v) for v in seq[b:b + 100]).encode()).hexdigest() in SLOTS[tier]]
    tail = len(seq) % 100
    if tail and hashlib.sha256("".join("%02d" % int(v) for v in seq[len(seq) - tail:]).encode()).hexdigest() in SLOTS[tier]:
        hits.append("tail")
    print("%-28s %4d runes: whole %s, blocks %d %s"
          % (label, len(seq), "MATCH" if hashlib.sha256(s.encode()).hexdigest() == WHOLE[tier] else "no",
             len(hits), hits[:6]))
    return hits


cand, score = path_and_plain(core)
print("book-guided path score %d of %d" % (score, len(core)))
print("plaintext:", gp.indices_to_translit(cand[:120], ""))
hits = test(cand, "book path, cipher plaintext")

# control: the same path with the plaintext taken from the decoder's own phase decisions (no book guidance)
json.dump({"hits": hits, "score": int(score), "first": gp.indices_to_translit(cand[:200], "")},
          open(os.path.join(HERE, "lane_619_path_plain.json"), "w"), indent=1)
print("wrote lane_619_path_plain.json")
