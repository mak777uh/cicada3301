"""Two cycles that decide what can still be decided: the shape of the gap anomaly, and what actually bounds decryption.

The object is a symmetric random walk on Z_29 with a zero-increment deficit of 0.00664 (`K-INST-423`). One measurement resists that model -
the arrangement of the gaps between doublets (`K-INST-425`) - and the map's plan for it had two branches: check the anomaly against an
independent transcription, or ask whether it is a strength that varies along the book. The first branch is now closed without computation:
`K-COR-13` established that the relikd transcription in `data/sources/` is the same rune stream as ours, so it cannot arbitrate. This lane
takes the second branch and adds the question the map has never asked in a formula.

Cycle A - the shape of the anomaly. A strength that decays inside stretches of a few hundred runes produces gaps that correlate over several
lags and lose correlation gradually. A few long quiet stretches that happen to bunch produce correlation at lag one and almost none at lag
two. So the autocorrelation of the gap sequence *as a function of lag* separates the two readings, and the permutation null of `EXP-837` is
the right null for every lag at once.

Cycle B - what bounds decryption. Under the model, c = p + k with the key uniform and independent, so no statistic of c can reach p
(`K-INST-423`); but the *converse* question has an answer in closed form and it has never been put in the map. If the key is the output of a
generator with b bits of entropy, then a crib of

    U = b ln 2 / D          runes

determines it, where D is the plaintext's redundancy per rune in nats - the classical unicity distance, measured here on the solved pages
rather than quoted. And the expected number of wrong keys that decrypt N runes to something as prose-like as the real one is

    |K| exp(-N D).

Those two numbers decide whether the barrier in front of the corpus is *information* or *computation*, and that decides what the next
thousand hours should be spent on.

    python3 analysis/lane_921_gap_shape_and_unicity.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_921_gap_shape_and_unicity.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
LOGN = np.log(N)
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20,
       "M": 19, "N": 9, "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}


def translit(text):
    out, i = [], 0
    while i < len(text):
        pair = text[i:i + 2]
        if pair in DIG:
            out.append(DIG[pair])
            i += 2
        elif text[i] in LET:
            out.append(LET[text[i]])
            i += 1
        else:
            i += 1
    return out


def gap_ac(g, k):
    if len(g) <= k + 2 or g.std() == 0:
        return 0.0
    a, b = g[:-k], g[k:]
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def main():
    corpus, pages = load()
    a = np.asarray(corpus, dtype=np.int64)
    idx = np.flatnonzero(a[1:] == a[:-1]) + 1          # positions of the second rune of each doublet
    gaps = np.diff(idx).astype(float)
    pi0 = len(idx) / (len(a) - 1)
    res = {"doublets": int(len(idx)), "gaps": int(len(gaps)), "gap_mean": float(gaps.mean()), "pi0": float(pi0)}

    # ---- Cycle A: the autocorrelation of the gaps as a function of lag, against the permutation null
    rng = np.random.default_rng(921)
    perm = rng.permuted(np.tile(gaps, (20000, 1)), axis=1)
    lags = list(range(1, 11))
    shape = {}
    for k in lags:
        obs = gap_ac(gaps, k)
        null = np.array([gap_ac(row, k) for row in perm])
        shape[str(k)] = {"ac": obs, "null_mean": float(null.mean()), "null_sd": float(null.std()),
                         "z": float((obs - null.mean()) / null.std()) if null.std() > 0 else None,
                         "p": float((np.abs(null) >= abs(obs)).mean())}
    res["A"] = {"lag_autocorrelation_of_gaps": shape,
                "note": "permutation null preserves the multiset of gaps, so every lag tests only their arrangement"}
    # a smooth decay would look like |ac(k)| falling off over several lags; a bunch of adjacent long gaps dies at lag two
    z1, z2 = shape["1"]["z"], shape["2"]["z"]
    res["A"]["reading"] = ("local bunching: correlation at lag 1 (z %+.2f) with nothing at lag 2 (z %+.2f)" % (z1, z2)
                           if abs(z1) > 2 and abs(z2) < 2 else
                           "extended dependence: correlation survives to lag 2 (z %+.2f)" % z2)

    # ---- Cycle B: unicity distance and the size of the wrong-key set, from the corpus's own plaintext
    sp = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    plain = [r for pg in sp["pages"] for r in translit(pg.get("plaintext_transliteration", ""))]
    pa = np.asarray(plain, dtype=np.int64)
    h1 = float(-(np.bincount(pa, minlength=N)[np.bincount(pa, minlength=N) > 0] / len(pa) *
                 np.log(np.bincount(pa, minlength=N)[np.bincount(pa, minlength=N) > 0] / len(pa))).sum())
    big = np.bincount(pa[:-1] * N + pa[1:], minlength=N * N).reshape(N, N).astype(float)
    rows = big.sum(axis=1, keepdims=True)
    hp = big[rows[:, 0] > 0] / rows[rows[:, 0] > 0]
    h2 = float(-(big[big > 0] / big.sum() * np.log(hp[big > 0])).sum())
    tri = np.zeros(len(pa) - 2, dtype=np.int64)
    tri = pa[:-2] * N * N + pa[1:-1] * N + pa[2:]
    t = np.bincount(tri, minlength=N ** 3).astype(float)
    # conditional entropy of the third symbol given the first two, Miller-Madow corrected
    ctx = np.bincount(pa[:-2] * N + pa[1:-1], minlength=N * N)
    t3 = t.reshape(N * N, N)
    tot = t3.sum()
    h3 = 0.0
    for i in range(N * N):
        if ctx[i] == 0:
            continue
        row = t3[i]
        rr = row.sum()
        if rr == 0:
            continue
        p = row[row > 0] / rr
        h3 += (ctx[i] / tot) * float(-(p * np.log(p)).sum())
    h3_mm = h3 + (int((t3 > 0).sum()) - int((ctx > 0).sum())) / (2.0 * tot)
    res["B"] = {"plaintext_runes": int(len(pa)), "H1": h1, "H2_conditional": h2,
                "H3_conditional": h3, "H3_conditional_mm": h3_mm, "log29": float(LOGN),
                "redundancy_per_rune_H2": float(LOGN - h2), "redundancy_per_rune_H3": float(LOGN - h3_mm)}
    # The order-3 plug-in collapses because nearly every trigram context occurs once, so the conditional entropy is
    # estimated out of sample instead: fit on one half, score the other, with a backoff to the order-1 estimate.
    def cv_order(pa, order, alpha=0.5):
        n = len(pa)
        half = n // 2
        chunks = [pa[:half], pa[half:]]
        losses = []
        for fit, test in ((chunks[0], chunks[1]), (chunks[1], chunks[0])):
            ctx_len = order - 1
            if ctx_len == 0:
                counts = np.bincount(fit, minlength=N).astype(float) + alpha
                probs = counts / counts.sum()
                losses.append(float(-np.mean(np.log(probs[test]))))
                continue
            base = N ** ctx_len
            ctab = np.zeros((base, N), dtype=float)
            for i in range(len(fit) - order + 1):
                c = 0
                for t in range(ctx_len):
                    c = c * N + int(fit[i + t])
                ctab[c, int(fit[i + ctx_len])] += 1.0
            glob = ctab.sum(axis=0) + alpha
            glob = glob / glob.sum()
            tot_loss, cnt = 0.0, 0
            for i in range(len(test) - order + 1):
                c = 0
                for t in range(ctx_len):
                    c = c * N + int(test[i + t])
                row = ctab[c]
                s = row.sum()
                if s >= 2:                                    # back off where the context was not seen enough
                    p = (row + alpha) / (s + alpha * N)
                else:
                    p = glob
                tot_loss += -np.log(p[int(test[i + ctx_len])])
                cnt += 1
            losses.append(tot_loss / max(1, cnt))
        return float(np.mean(losses))
    h1_cv = cv_order(pa, 1)
    h2_cv = cv_order(pa, 2)
    h3_cv = cv_order(pa, 3)
    res["B"]["cross_validated"] = {"H1": h1_cv, "H2": h2_cv, "H3": h3_cv,
                                   "source": "fit on one half of the solved plaintext, scored on the other, both directions, "
                                             "backing off to the order-1 distribution where a context was seen fewer than twice"}
    D = LOGN - h3_cv
    res["B"]["redundancy_cv_H3"] = float(D)
    res["B"]["redundancy_plug_in_H3"] = float(LOGN - h3_mm)
    corpus_positions = len(a) - 1
    table = {}
    for bits in (24, 32, 40, 48, 64, 128):
        hk = bits * np.log(2)
        u = hk / D
        log10_wrong = bits * np.log10(2) - corpus_positions * D / np.log(10)
        table[str(bits)] = {"key_entropy_nats": hk, "unicity_runes": u,
                            "crib_fraction_of_corpus": u / corpus_positions,
                            "log10_expected_wrong_keys_at_full_length": float(log10_wrong)}
    res["B"]["by_key_entropy"] = table
    res["B"]["reading"] = ("the corpus carries %.0f times the text needed to pin a 32-bit key; the barrier is search time, not information"
                           % (corpus_positions / table["32"]["unicity_runes"]))
    res["B"]["redundancy_used"] = float(D)

    json.dump(res, open(OUT, "w"), indent=1)
    print("A  gap autocorrelation by lag: " + "  ".join(
        "k%d %+.3f(z %+.1f)" % (int(k), v["ac"], v["z"]) for k, v in shape.items()))
    print("A  " + res["A"]["reading"])
    print("B  plug-in H1 %.3f H2cond %.3f H3cond %.3f; cross-validated H1 %.3f H2 %.3f H3 %.3f (nats)"
          % (h1, h2, h3_mm, h1_cv, h2_cv, h3_cv))
    print("B  redundancy %.3f nats/rune cross-validated (%.3f plug-in, which collapses because contexts are singletons)"
          % (D, LOGN - h3_mm))
    for bits, v in table.items():
        print("B  %3s bits: unicity %8.1f runes (%.4f of the corpus), log10 wrong keys at full length %.1f"
              % (bits, v["unicity_runes"], v["crib_fraction_of_corpus"], v["log10_expected_wrong_keys_at_full_length"]))
    print("B  " + res["B"]["reading"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
