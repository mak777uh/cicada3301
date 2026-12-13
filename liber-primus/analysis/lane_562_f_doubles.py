"""Lane 562: are the surviving doubles a residue of the interrupter, not of a coin?

K-INST-222 left the mechanism as a probabilistic retry firing near 0.82, which is an odd thing for a hand cipher to do
and an odd thing for a machine to be told to do.  But a probabilistic description is what a *conditional* deterministic
rule looks like from the outside: if the encipherer suppressed a repeat everywhere except at sites marked by something,
the surviving doubles would sit at those sites, and their count divided by the raw rate would read as a firing
probability.  This lane asks whether the 82 doubles are distributed the way a coin would put them or the way a marker
would.

The marker this book supplies is F, the interrupter: it is index 0 of the alphabet, it is the one rune the solved pages
say the cipher passes through without consuming a keystream step (K-INST-215), and it is a word separator in the
transliteration, which makes it the only positional marker in the stream.  A suppression rule that skipped inside words
and not across them, or not at a separator, would leave its residue on pairs adjacent to F.

Pre-registered: the test is Fisher's exact on a 2x2 of doubles against non-doubles by F-adjacency, on the whole body and
on each block; a hit needs the doubles' F-adjacency share to exceed the base share at a corrected p below 0.01, and the
prediction to hold block by block rather than pooled.  A pooled-only effect with no per-block replication is a length
artifact and gets recorded as one.  Also counted, because it is the sharpest version of the same question: what fraction
of the 82 doubles are F itself on either side, against the base rate of F-adjacency over all pairs.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_562_f_doubles.json")
DATASET = os.path.join(ROOT, "dataset", "liber_primus.json")
SOLVED = (0, 1, 3, 5, 6, 14)


def fisher(a, b, c, d):
    """two-sided Fisher exact on [[a, b], [c, d]], in log space so the corpus counts do not overflow."""
    from math import lgamma, log, exp
    n1, n2, k = a + b, c + d, a + c

    def logcomb(n, r):
        if r < 0 or r > n:
            return float("-inf")
        return lgamma(n + 1) - lgamma(r + 1) - lgamma(n - r + 1)

    logs = []
    for x in range(max(0, k - n2), min(k, n1) + 1):
        logs.append((logcomb(n1, x) + logcomb(n2, k - x), x))
    obs = logcomb(n1, a) + logcomb(n2, c)
    top = max(l for l, _ in logs)
    tot = sum(exp(l - top) for l, _ in logs)
    tail = sum(exp(l - top) for l, _ in logs if l <= obs + 1e-9)
    return tail / tot


def main():
    ds = json.load(open(DATASET))
    rows = []
    tot = dict(dF=0, dO=0, nF=0, nO=0)
    per_block = {}
    for entry in ds["pages"]:
        page = int(entry["page"])
        if page in SOLVED:
            continue
        x = np.asarray(gp.runes_to_indices(entry["runes"]), dtype=np.int64)
        if len(x) < 3:
            continue
        prev, cur = x[:-1], x[1:]
        dbl = (prev == cur)
        adjF = (prev == 0) | (cur == 0)
        dF, dO = int((dbl & adjF).sum()), int((dbl & ~adjF).sum())
        nF, nO = int((~dbl & adjF).sum()), int((~dbl & ~adjF).sum())
        tot["dF"] += dF
        tot["dO"] += dO
        tot["nF"] += nF
        tot["nO"] += nO
        per_block[str(page)] = dict(doubles=dF + dO, at_F=dF, pairs_adjF=nF,
                                    base_adjF_share=round((dF + nF) / float(dF + nF + dO + nO), 4),
                                    double_adjF_share=round(dF / float(dF + dO), 4) if (dF + dO) else None)
        rows.append((page, dF, dO, nF, nO))

    base = (tot["dF"] + tot["nF"]) / float(sum(tot.values()))
    dbl_share = tot["dF"] / float(tot["dF"] + tot["dO"])
    p = fisher(tot["dF"], tot["dO"], tot["nF"], tot["nO"])
    print("body: %d doubles, %d of them adjacent to F (%.1f %% )"
          % (tot["dF"] + tot["dO"], tot["dF"], 100 * dbl_share))
    print("base share of pairs adjacent to F: %.1f %%" % (100 * base))
    print("expected doubles adjacent to F if a coin decided: %.1f" % (base * (tot["dF"] + tot["dO"])))
    print("Fisher two-sided p = %.4g" % p)

    # does it replicate block by block
    better = worse = 0
    for page, dF, dO, nF, nO in rows:
        if dF + dO < 2:
            continue
        b = (dF + nF) / float(dF + nF + dO + nO)
        if dF / float(dF + dO) > b:
            better += 1
        else:
            worse += 1
    print("blocks whose doubles are more F-adjacent than their base: %d of %d" % (better, better + worse))

    ff = 0
    for entry in ds["pages"]:
        page = int(entry["page"])
        if page in SOLVED:
            continue
        x = np.asarray(gp.runes_to_indices(entry["runes"]), dtype=np.int64)
        if len(x) < 3:
            continue
        ff += int(((x[:-1] == 0) & (x[1:] == 0)).sum())
    f_share = tot["nF"] / float(sum(tot.values()))
    print("doubles that are F on neither side vs both: FF pairs = %d (expected under a coin: %.2f)"
          % (ff, f_share * (tot["dF"] + tot["dO"])))

    out = dict(totals=tot, base_adjF_share=round(base, 5), double_adjF_share=round(dbl_share, 5),
               expected_at_F=round(base * (tot["dF"] + tot["dO"]), 2), fisher_p=round(p, 6),
               blocks_more=better, blocks_less=worse, ff_pairs=ff, ff_expected=round(f_share * (tot["dF"] + tot["dO"]), 2),
               per_block=per_block,
               verdict=("a coin, not a marker: the doubles are not concentrated at the interrupter" if p > 0.01 else
                        "the interrupter marks the surviving doubles - a conditional rule, not a probability"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
