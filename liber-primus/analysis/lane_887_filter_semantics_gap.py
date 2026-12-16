"""Lane 887 - the paste's one new argument, tested: does any filter semantics produce the gap clustering we see?

The paste argues, without running anything, that all four standard filter semantics (single-shot, recursive, skip-by-two, rewrite) give a doublet-gap
autocorrelation near zero, because a doublet is a *refusal* on an i.i.d. would-be repeat and the refusals do not remember each other. If that is true, the
corpus's +0.3795 is not a property of the transition model at all, and the live class narrows to a position-dependent filter strength, or to a
fluctuation.

That argument is cheap to test and it is the discriminator the ledger already priced, so it is tested here rather than accepted. Four semantics, each
run over the same 12 956-rune block, the same plaintext (the solved pages tiled) and the same uniform key draw per trial, with the suppression rate that
reproduces the corpus's own doublet rate:

  **single**    on a would-be repeat, redraw once with probability s; if the redraw collides too, keep it.
  **recursive** on a would-be repeat, redraw until it differs, each redraw attempted with probability s.
  **skip2**     on a would-be repeat, advance the key by two and redraw (the "skip_by_two" reading).
  **rewrite**   on a would-be repeat, redraw from a key position far ahead (a rewrite policy rather than a skip).

For each semantics, 40 independent plants give the distribution of the gap autocorrelation that the semantics itself produces; the corpus value is then a
statement about where it sits in that distribution. A permutation null fixes the scale of the statistic at the observed gap count, so a semantics that
merely produces few doublets is not credited with clustering.

    python3 analysis/lane_887_filter_semantics_gap.py          (~2 min)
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
TRIALS = 40
SHUFFLES = 2000
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}


def to_runes(s):
    o, i = [], 0
    t = s.upper()
    while i < len(t):
        if t[i:i + 2] in DIG:
            o.append(DIG[t[i:i + 2]])
            i += 2
        elif t[i] in LET:
            o.append(LET[t[i]])
            i += 1
        else:
            i += 1
    return o


def solved_plaintext():
    d = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    seq = []
    for p in d["pages"]:
        seq.extend(to_runes(p["plaintext_transliteration"]))
    return np.asarray(seq, dtype=np.int64)


def encipher(pt, key, semantics, rng, s=S):
    out = np.empty(len(pt), dtype=np.int64)
    j, prev = 0, -1
    for i, p in enumerate(pt):
        c = int((int(p) + int(key[j % len(key)])) % N)
        if c == prev and rng.random() < s:
            if semantics == "single":
                j += 1
                c = int((int(p) + int(key[j % len(key)])) % N)
            elif semantics == "recursive":
                guard = 0
                while c == prev and guard < 64:
                    j += 1
                    guard += 1
                    if rng.random() < s:
                        c = int((int(p) + int(key[j % len(key)])) % N)
            elif semantics == "skip2":
                j += 2
                c = int((int(p) + int(key[j % len(key)])) % N)
            else:  # rewrite
                j += 7
                c = int((int(p) + int(key[j % len(key)])) % N)
        out[i] = c
        prev = c
        j += 1
    return out


def gaps_of(seq):
    a = np.asarray(seq)
    pos = np.where(a[1:] == a[:-1])[0]
    return np.diff(pos) if len(pos) > 2 else np.asarray([])


def ac1(x):
    if len(x) < 3:
        return None
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    d = (x * x).sum()
    return float((x[:-1] * x[1:]).sum() / d) if d > 0 else None


def perm_null(g, shuffles=SHUFFLES, seed=887):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(shuffles):
        vals.append(ac1(rng.permutation(g)))
    v = np.asarray([x for x in vals if x is not None])
    return {"mean": float(v.mean()), "sd": float(v.std()), "p95": float(np.quantile(v, 0.95)), "max": float(v.max())}


def main():
    runes, pages = cc.load()
    ct = np.asarray(runes, dtype=np.int64)
    L = len(ct)
    pt = np.resize(solved_plaintext(), L)
    out = {"n": L, "s": S, "trials": TRIALS, "semantics": {}}

    g = gaps_of(ct)
    corpus_ac = ac1(g)
    out["corpus"] = {"doublets": int(len(g) + 1), "gaps": int(len(g)), "ac1": round(corpus_ac, 4), "null": perm_null(g)}
    z = (corpus_ac - out["corpus"]["null"]["mean"]) / out["corpus"]["null"]["sd"]
    out["corpus"]["z_vs_permutation"] = round(float(z), 2)
    print("corpus: %d doublets, %d gaps, ac1 %+.4f, permutation null %+.3f +- %.3f, z %+.2f"
          % (len(g) + 1, len(g), corpus_ac, out["corpus"]["null"]["mean"], out["corpus"]["null"]["sd"], z), flush=True)

    rng = np.random.default_rng(887)
    for sem in ("single", "recursive", "skip2", "rewrite"):
        acs, dbl = [], []
        for _ in range(TRIALS):
            key = rng.integers(0, N, L + 64)
            seq = encipher(pt, key, sem, rng)
            gg = gaps_of(seq)
            dbl.append(len(gg) + 1)
            a = ac1(gg)
            if a is not None:
                acs.append(a)
        acs = np.asarray(acs)
        out["semantics"][sem] = {"doublets_mean": round(float(np.mean(dbl)), 1), "doublet_rate": round(float(np.mean(dbl)) / (L - 1), 5),
                                 "ac1_mean": round(float(acs.mean()), 4), "ac1_sd": round(float(acs.std()), 4),
                                 "ac1_max": round(float(acs.max()), 4),
                                 "frac_at_or_above_corpus": round(float((acs >= corpus_ac).mean()), 3)}
        s = out["semantics"][sem]
        print("%-10s doublets %5.1f (%.4f%%)  ac1 %+.3f +- %.3f  max %+.3f  P(ac1 >= corpus) %.3f"
              % (sem, s["doublets_mean"], 100 * s["doublet_rate"], s["ac1_mean"], s["ac1_sd"], s["ac1_max"], s["frac_at_or_above_corpus"]),
              flush=True)

    any_sem = max(out["semantics"][k]["ac1_max"] for k in out["semantics"])
    reached = [k for k in out["semantics"] if out["semantics"][k]["frac_at_or_above_corpus"] > 0.05]
    out["verdict"] = (
        "the paste's argument holds: no semantics reaches the corpus's %+.3f in %d trials, the largest it produces is %+.3f, so the clustering is not a "
        "property of the transition model and the live class narrows to a position-dependent filter strength or a fluctuation" % (corpus_ac, TRIALS, any_sem)
        if not reached else
        "the argument fails for %s: that semantics reaches the corpus value in more than 5 per cent of its own plants, so a transition model could "
        "produce the clustering and the T7 mechanism stays open on that branch" % ", ".join(reached))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_887_filter_semantics_gap.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_887_filter_semantics_gap.json")


if __name__ == "__main__":
    main()
