"""Lane 958 - the instrument lane 957 said was missing: a MAP decoder over (plaintext x repair decisions).

Lane 957 measured two things about autokey composed with the repair rule. First,
the composition is invisible in the corpus's statistics wherever one would look
first. Second, and worse, the decoder this ledger *does* have - the 29-candidate
one, which is enough for plain autokey because the whole stream follows from the
first d runes - recovers the true plaintext in **0 of 6** plants, at 2-4 per cent
agreement. `K-STAT-97` records the class as open in the strong sense: this tree
can neither see it nor read it.

    "A class that is open in the strong sense is the one place where a new
     instrument changes the answer instead of adding a negative."

This lane builds that instrument and prices it.

Why the old decoder fails, exactly. Under autokey the decoder computes
p_i = +-(c_i - p_{i-d}), so one wrong rune poisons its own residue class mod d
forever. A repair rewrites c_i, so it introduces exactly one wrong rune - and the
corpus-wide repair rate is not small: with the corpus's own doublet rate the
expected number of repaired positions is 2.8 per cent of the page. No stream of
length 12 956 survives 361 poisonings. That is a property of the *decoder*, not of
the cipher; plain autokey is not special, repair is what breaks it.

Why a search fixes it, and why the search is small. A repair affects one position
and one residue class, not the whole stream: at i+d the chain resumes from p_i, so
what propagates is a single thread, not a wavefront. Give the decoder both options
at every position - "the chain holds" (one value) and "this position was repaired"
(the other 28) - and rank them with a letter model, and the state to carry is
tiny: the last d plaintext runes for the chain, the last two for the model. The
branching is 30 wide, the prior on a repair is measurable from the corpus itself
(the observed doublet rate sets the keep probability q, so 2.8 per cent of
positions), and a beam of a few dozen hypotheses explores it.

The letter model. 2 949 runes of known English is all this book contains - the
solved pages, the front matter's plain stretch, its mirror-read warning and the
tail - and this lane measures what that buys before leaning on it: an order-3
Witten-Bell model trained only on the book scores 4.32 bits/rune on a held-out
block, against 4.86 for uniform. That is far too weak to drive a search, so the
model is interpolated with an order-3 model over a large English corpus
transliterated with this project's own rune mapping (`data/kjv.txt`), and the
author's weight is chosen on held-out blocks rather than assumed. Both numbers are
reported: what the book alone gives, and what the interpolation gives.

What comes out, and why it matters for the queue:

1. held-out bits/rune, book-only and interpolated, against uniform (4.858);
2. the beam width at which a planted autokey+repair page is recovered, per lag,
   per plant family - including plants built from real held-out prose, not from
   the model itself;
3. the measured node cost, extrapolated to a 12 956-rune page in core-hours;
4. a verdict: is the class `K-STAT-97` leaves open readable by this tree, and at
   what price.

    python analysis/lane_958_map_decoder.py
"""

import json
import math
import os
import re
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_958_map_decoder.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lp.gematria as gp  # noqa: E402
from lane_859_repaired_read import solved_runes  # noqa: E402

N = 29
PAD = 29
SEED = 20260102
CORPUS_DOUBLET = 86 / 12955        # measured on the corpus (K-COR-*)


# --------------------------------------------------------------------------- data

def master_runes():
    txt = open(os.path.join(tempfile.gettempdir(), "lp_master_15933.txt"), encoding="utf-8").read()
    return np.array([cc.IDX[c] for c in txt if c in cc.IDX], dtype=np.int64)


def author_blocks():
    """The runes of known English in the book, in four independent blocks.

    The 180-rune suffix is **not** all plaintext, which lane 959 measures and
    `K-COR-106` records: its first 85 runes are ciphertext-class runes wrapping
    the book's five-line hex block, and only the 95 after them are the PARABLE
    page. Using all 180 as English training data is what made the `tail` block
    look like the worst-modelled text in the book (7.0 bits/rune held out); the
    block here is the plain 95 only.
    """
    m = master_runes()
    return {
        "solved_pages": np.asarray(solved_runes(), dtype=np.int64),
        "front_plain": m[1600:2400],
        "front_warning": (28 - m[0:200]) % N,
        "tail_parable": m[15753 + 85:15933],
    }


def suffix_fragment():
    """The 85 ciphertext-class runes between the corpus and the PARABLE page (K-COR-106)."""
    return master_runes()[15753:15753 + 85]


def words_to_runes(word):
    out, i = [], 0
    while i < len(word):
        for t, idx in gp._TRANS_SORTED:
            if word.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            return None
    return out


def external_runes(path="data/kjv.txt", limit=1_200_000):
    """English prose transliterated with this project's own rune mapping, words only."""
    txt = open(os.path.join(ROOT, path), encoding="utf-8", errors="ignore").read(limit)
    out = []
    for w in re.findall(r"[A-Za-z]+", txt):
        r = words_to_runes(w.upper())
        if r:
            out.extend(r)
    return np.asarray(out, dtype=np.int64)


# ---------------------------------------------------------------- the letter model

class LM:
    """Order-3 interpolated (Witten-Bell) model over 29 runes, vectorised for search."""

    def __init__(self):
        self.c1 = np.zeros(N)
        self.c2 = np.zeros((N + 1, N))
        self.c3 = np.zeros((N + 1, N + 1, N))

    def fit(self, streams):
        """streams: list of (rune array, weight)"""
        for s, w in streams:
            s = np.asarray(s, dtype=np.int64)
            if not len(s):
                continue
            idx = np.concatenate([[PAD, PAD], s])
            a, b, x = idx[1:-1], idx[:-2], s
            codes3 = (b * (N + 1) + a) * N + x
            self.c3 += w * np.bincount(codes3, minlength=(N + 1) * (N + 1) * N).reshape(self.c3.shape)
            self.c2 += w * np.bincount(a * N + x, minlength=(N + 1) * N).reshape(self.c2.shape)
            self.c1 += w * np.bincount(x, minlength=N)
        return self

    def finish(self):
        p1 = (self.c1 + 0.5) / (self.c1.sum() + 0.5 * N)
        t2 = (self.c2 > 0).sum(axis=1)[:, None].astype(float)
        d2 = self.c2.sum(axis=1)[:, None] + t2
        p2 = (self.c2 + t2 * p1) / np.where(d2 > 0, d2, 1.0)
        p2 = np.where(d2 > 0, p2, p1[None, :])
        t3 = (self.c3 > 0).sum(axis=2)[:, :, None].astype(float)
        d3 = self.c3.sum(axis=2)[:, :, None] + t3
        p3 = (self.c3 + t3 * p2[:, None, :]) / np.where(d3 > 0, d3, 1.0)
        p3 = np.where(d3 > 0, p3, p2[:, None, :])
        self.log3 = np.log(np.maximum(p3, 1e-12))
        self.p1 = p1
        return self

    def score(self, seq):
        s = np.asarray(seq, dtype=np.int64)
        n = len(s)
        a = np.full(n, PAD, dtype=np.int64)
        b = np.full(n, PAD, dtype=np.int64)
        if n > 1:
            a[1:] = s[:-1]
        if n > 2:
            b[2:] = s[:-2]
        tot = float(self.log3[b, a, s].sum())
        return tot, tot / max(1, n)


# ------------------------------------------------------------------ the MAP decoder

def repair_channel(c, q, rng):
    """lane 957's rule: length kept, adjacent repeats thinned to the corpus's own rate"""
    out = c.copy()
    for i in range(1, len(out)):
        if out[i] == out[i - 1] and rng.random() > q:
            v = int(rng.integers(0, N - 1))
            out[i] = v + (v >= out[i - 1])
    return out


def map_decode(c, d, sign, lm, width, rate, truth=None):
    """beam search over (plaintext, repair decisions): best plaintext, node count, truth survival"""
    n = len(c)
    log_chain = math.log(max(1e-9, 1.0 - rate))
    log_free = math.log(max(1e-9, rate / (N - 1)))
    L = max(d, 2)
    mem = np.full((1, L), PAD, dtype=np.int64)
    score = np.zeros(1)
    out = np.zeros((1, 0), dtype=np.int64)
    truth_alive = np.ones(1, dtype=bool)
    nodes = 0
    t0 = time.time()
    for i in range(n):
        ctx2, ctx1 = mem[:, -2], mem[:, -1]
        if i >= d:
            chain = (c[i] - sign * mem[:, -d]) % N
            vals = np.concatenate([chain[:, None], np.tile(np.arange(N), (len(chain), 1))], axis=1)
            prior = np.concatenate([[log_chain], np.full(N, log_free)])
        else:
            vals = np.tile(np.arange(N), (len(mem), 1))
            prior = np.full(N, -math.log(N))
        nodes += vals.size
        tot = score[:, None] + lm.log3[ctx2[:, None], ctx1[:, None], vals] + prior[None, :]
        flat = tot.ravel()
        keep = np.argsort(-flat)[:width]
        hyp, br = keep // vals.shape[1], keep % vals.shape[1]
        newv = vals[hyp, br].astype(np.int64)
        score = flat[keep]
        mem = np.concatenate([mem[hyp, 1:], newv[:, None]], axis=1)
        out = np.concatenate([out[hyp], newv[:, None]], axis=1)
        if truth is not None:
            truth_alive = truth_alive[hyp] & (newv == truth[i])
    dt = time.time() - t0
    best = int(np.argmax(score))
    stat = {"positions": n, "width_requested": int(width), "nodes": int(nodes),
            "seconds": round(dt, 3), "nodes_per_second": int(nodes / max(1e-9, dt)),
            "final_beam": int(len(score))}
    if truth is not None:
        stat["best_agreement"] = round(float((out[best] == truth).mean()), 3)
        stat["truth_in_final_beam"] = bool(truth_alive.sum() > 0)
        stat["truth_is_winner"] = bool(truth_alive.sum() > 0 and np.array_equal(out[best], truth))
    return out[best], stat


def encode(plant, d, sign, q, rng):
    key = np.concatenate([np.zeros(d, dtype=np.int64), plant[:-d]])
    return repair_channel((plant + sign * key) % N, q, rng)


def markov_sample(src, n, rng, order=2):
    cnt = {}
    for i in range(len(src) - order):
        k = (int(src[i]), int(src[i + 1]))
        cnt.setdefault(k, np.zeros(N))
        cnt[k][src[i + order]] += 1
    probs = {k: (v + 0.5) / (v + 0.5).sum() for k, v in cnt.items()}
    out = np.empty(n, dtype=np.int64)
    ctx = [int(src[0]), int(src[1])]
    for i in range(n):
        p = probs.get((ctx[-2], ctx[-1]), np.full(N, 1.0 / N))
        v = int(rng.choice(N, p=p))
        out[i] = v
        ctx.append(v)
    return out


# ---------------------------------------------------------------------------- main

def main():
    rng = np.random.default_rng(SEED)
    bl = author_blocks()
    print("blocks of known English in the book:")
    for k, v in bl.items():
        print("  %-14s %5d runes, %2d distinct" % (k, len(v), len(set(v.tolist()))))
    print("  total          %5d runes" % sum(len(v) for v in bl.values()))

    ext = external_runes()
    print("external prose transliterated with this project's rune map: %d runes" % len(ext))

    # --- 1. what does the book alone buy, and what does the interpolation buy?
    names = list(bl)
    book_only, interp = [], []
    for held in names:
        train = [(bl[k], 1.0) for k in names if k != held]
        lm_book = LM().fit(train).finish()
        tot, mean = lm_book.score(bl[held])
        book_only.append({"held_out": held, "bits_per_rune": round(-mean / math.log(2), 3)})
        best = None
        for w in (0.5, 2.0, 8.0, 32.0):
            lm_i = LM().fit([(ext, 1.0)] + [(bl[k], w) for k in names if k != held]).finish()
            _, mean_i = lm_i.score(bl[held])
            if best is None or mean_i > best[1]:
                best = (w, mean_i)
        interp.append({"held_out": held, "best_author_weight": best[0],
                       "bits_per_rune": round(-best[1] / math.log(2), 3)})
    print("\nheld-out bits/rune (uniform = %.3f):" % math.log(N, 2))
    for a, b in zip(book_only, interp):
        print("  %-14s book only %.3f   interpolated %.3f (author weight %.0f)" % (
            a["held_out"], a["bits_per_rune"], b["bits_per_rune"], b["best_author_weight"]))
    book_mean = float(np.mean([r["bits_per_rune"] for r in book_only]))
    interp_mean = float(np.mean([r["bits_per_rune"] for r in interp]))
    print("  mean: book only %.3f, interpolated %.3f bits/rune" % (book_mean, interp_mean))

    weight = float(np.median([r["best_author_weight"] for r in interp]))
    lm = LM().fit([(ext, 1.0)] + [(bl[k], weight) for k in names]).finish()

    h_true = lm.score(bl["tail_parable"])[1]
    wrong = [lm.score(rng.integers(0, N, len(bl["tail_parable"])))[1] for _ in range(200)]
    margin = h_true - float(np.mean(wrong))
    print("  per-rune margin, real English vs random: %.3f nats (random sd %.3f)" % (
        margin, float(np.std(wrong))))

    # --- 2/3. the decoder, and what it costs
    q = CORPUS_DOUBLET * N
    rate = (1.0 / N) * (1.0 - q)
    print("\nrepair channel: q = %.4f, repaired positions %.2f %% of a page" % (q, 100 * rate))

    families = []
    for held in ("solved_pages", "front_plain", "tail_parable"):
        families.append((held, bl[held][:1200],
                         LM().fit([(ext, 1.0)] + [(bl[k], weight) for k in names if k != held]).finish()))
    families.append(("generated_markov", None, lm))
    src = np.concatenate([bl[k] for k in names])

    results = []
    for d, sign in ((1, 1), (2, 1), (3, 1)):
        for width in (1, 4, 16, 64, 256):
            for name, pl, model in families:
                truth = pl if pl is not None else markov_sample(src, 1200, rng)
                c = encode(truth, d, sign, q, rng)
                _, st = map_decode(c, d, sign, model, width, rate, truth=truth)
                st.update({"lag": d, "sign": sign, "plant": name})
                results.append(st)
                print("  d=%d w=%-3d %-16s agreement %.3f  truth wins %-5s %8d nodes %6.1f s" % (
                    d, width, name, st["best_agreement"], st["truth_is_winner"],
                    st["nodes"], st["seconds"]))

    # --- point the instrument at the target: the corpus itself, and the 85-rune fragment
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    frag = suffix_fragment()
    calib = float(np.mean([lm.score(bl[k])[1] for k in names]))
    print("\ntarget runs (model calibration on real English: %.3f nats/rune):" % calib)
    targets = []
    for d in (1, 2, 3):
        for width in (8, 32):
            for label, stream in (("corpus", corpus), ("suffix_85", frag)):
                best, st = map_decode(stream, d, 1, lm, width, rate)
                head = "".join(cc.RUNES[t] for t in best[:60])
                score = lm.score(best)[1]
                st.update({"lag": d, "target": label, "lm_nats_per_rune": round(score, 3),
                           "head": head})
                targets.append(st)
                print("  d=%d w=%-3d %-9s %6.1f s  LM %+.3f nats/rune  %s" % (
                    d, width, label, st["seconds"], score, head[:40]))

    # --- price
    per_node = float(np.median([r["seconds"] / r["nodes"] for r in results]))
    price = {}
    print("\nmeasured %.3e s/node -> a 12 956-rune page:" % per_node)
    for w in (1, 4, 16, 64, 256):
        nodes = 12956 * w * (N + 1)
        price[w] = round(nodes * per_node / 3600.0, 2)
        print("  width %-3d %.2e nodes  %.2f core-hours" % (w, nodes, price[w]))

    good = [w for w in (4, 16, 64, 256)
            if all(r["truth_is_winner"] for r in results if r["width_requested"] == w)]
    smallest = min(good) if good else None
    print("\nsmallest beam that decodes every plant: %s (a real page: %s core-hours)" % (
        smallest, price.get(smallest)))

    res = {"lane": "958", "blocks": {k: int(len(v)) for k, v in bl.items()},
           "external_runes": int(len(ext)), "author_weight": weight,
           "book_only_cv": book_only, "interpolated_cv": interp,
           "mean_bits_book_only": round(book_mean, 3),
           "mean_bits_interpolated": round(interp_mean, 3),
           "per_rune_margin_nats": round(margin, 4),
           "repair_q": round(float(q), 4), "repair_rate": round(float(rate), 5),
           "decoder": results, "price_core_hours_12956": price,
           "targets": targets, "english_calibration_nats": round(calib, 3),
           "seconds_per_node": per_node, "smallest_beam_decoding_all": smallest}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
