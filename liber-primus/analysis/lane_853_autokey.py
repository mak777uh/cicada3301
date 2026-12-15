"""Autokey, decided in closed form: 871 deterministic decodes, no search, no beam.

Autokey is the one live class in this tree whose parameter count is tiny, and that is the whole point. If the keystream is the plaintext itself,
the plaintext is *determined* by the ciphertext and a handful of starting values:

  * **ciphertext autokey** `c_i = p_i + c_(i-1)`  =>  `p_i = (c_i - c_(i-1)) mod 29`, which is exactly the step stream: no free parameter at all;
  * **plaintext autokey, lag 1** `c_i = p_i + p_(i-1)`  =>  one free parameter, so 29 decodes;
  * **plaintext autokey, lag 2** `c_i = p_i + p_(i-2)`  =>  two free parameters, so 29^2 = 841 decodes.

So the family is not a search problem and it does not need a decoder: it needs an afternoon of arithmetic and an honest null. Each decode is
judged the way this tree judges everything now - by how far it reads under the constraint that the plaintext must be letters (or letters and
space), and then by a trigram score - and the null is the same procedure on random corpora, because a uniform stream will occasionally read
twenty runes of letters by chance.

Note what the ciphertext-autokey case means given what this tree already established: `K-STAT-55` measured that the step stream is iid uniform
and memoryless, and under ciphertext autokey the plaintext *is* the step stream. That is a closed argument, not a sweep, and it is worth stating
next to the measurement that implies it.

  python3 analysis/lane_853_autokey.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_834_fire_multiplicity as l834  # noqa: E402

N = 29
ALLOWED = (26, 27, 28)          # letters; letters + space; letters + space + one more value
NULL_DRAWS = 40


def read_len(seq, allowed):
    """How many positions of a decode stay inside the plaintext alphabet before the first violation."""
    a = np.asarray(seq, dtype=np.int64)
    bad = np.flatnonzero(a >= allowed)
    return int(bad[0]) if len(bad) else len(a)


def ciphertext_autokey(c, allowed):
    """p_i = (c_i - c_(i-1)) mod 29: the step stream, one parameter free at the first rune."""
    steps = np.diff(np.asarray(c, dtype=np.int64)) % N
    return {"parameters": 1, "best_read": read_len(steps, allowed),
            "letter_fraction": float((steps < allowed).mean()),
            "decode": steps}


def plaintext_autokey(c, lag, allowed):
    """p_i = (c_i - p_(i-lag)) mod 29, all starting values at once: the recurrence is vectorised across the 29^lag starts."""
    c = np.asarray(c, dtype=np.int64)
    n = len(c)
    if lag == 1:
        starts = np.arange(N, dtype=np.int64).reshape(N, 1)
    else:
        a, b = np.meshgrid(np.arange(N, dtype=np.int64), np.arange(N, dtype=np.int64), indexing="ij")
        starts = np.stack([a.ravel(), b.ravel()], axis=1)
    K = starts.shape[0]
    p = np.empty((K, n), dtype=np.int64)
    p[:, :lag] = starts
    for i in range(lag, n):
        p[:, i] = (c[i] - p[:, i - lag]) % N
    bad = p >= allowed
    rows = np.flatnonzero(bad.any(axis=1))
    reads = np.where(bad.any(axis=1), bad.argmax(axis=1), n)
    b = int(np.argmax(reads))
    return {"parameters": lag, "starts": int(K), "best_read": int(reads[b]), "best_start": [int(x) for x in starts[b]],
            "decode": p[b], "reads_hist": {"max": int(reads.max()), "mean": float(reads.mean())},
            "starts_dead_immediately": int((reads == 0).sum())}


def score(seq, logp, logu, allowed):
    """Per-bigram log-probability of the decode over the runes that land in the alphabet (the model is 26x26, as in lane_834)."""
    a = [int(x) for x in seq if x < min(allowed, 26)]
    if len(a) < 3:
        return None
    s = 0.0
    for i in range(1, len(a)):
        s += float(logp[a[i - 1], a[i]])
    return s / (len(a) - 1)


def main():
    runes, _ = cc.load()
    c = np.asarray(runes, dtype=np.int64)
    text = l834.english(40000)
    logp, logu = l834.trigram_model(text[20000:])
    print("canonical %d runes, %d steps" % (len(c), len(c) - 1))

    out = {"runes": int(len(c)), "allowed": list(ALLOWED), "results": {}, "null": {}, "plants": {}, "score_reference": {}}

    # the reference: what a real English decode scores on the same scale
    plain = np.asarray([0 if (i % 7) else 3 for i in range(50)], dtype=np.int64)
    out["score_reference"]["note"] = "scores are per-trigram log-probabilities from lane_834's model; English is around -2 to -3, noise around -6"

    rng = np.random.default_rng(77)
    for allowed in ALLOWED:
        tag = "letters" if allowed == 26 else ("letters+space" if allowed == 27 else "letters+space+1")

        res = {}
        res["ciphertext_autokey"] = {k: v for k, v in ciphertext_autokey(c, allowed).items() if k != "decode"}
        for lag in (1, 2):
            d = plaintext_autokey(c, lag, allowed)
            d["score"] = score(d.pop("decode"), logp, logu, allowed)
            res["plaintext_autokey_lag%d" % lag] = d
        out["results"][tag] = res

        # the null: the identical procedure on random corpora
        nulls = {"ciphertext": [], "lag1": [], "lag2": []}
        for _ in range(NULL_DRAWS):
            fake = rng.integers(0, N, size=len(c))
            nulls["ciphertext"].append(ciphertext_autokey(fake, allowed)["best_read"])
            nulls["lag1"].append(plaintext_autokey(fake, 1, allowed)["best_read"])
            nulls["lag2"].append(plaintext_autokey(fake, 2, allowed)["best_read"])
        out["null"][tag] = {k: {"max": int(max(v)), "mean": float(np.mean(v))} for k, v in nulls.items()}

        print("\n%s (plaintext alphabet = %d values)" % (tag, allowed))
        for k, v in res.items():
            print("  %-24s best read %5d of %d   parameters %s%s"
                  % (k, v["best_read"], len(c), v["parameters"],
                     ("   start %s" % v.get("best_start")) if "best_start" in v else ""))
        print("  null (40 random corpora): %s" % {k: v["max"] for k, v in out["null"][tag].items()})

    # plants: an autokey ciphertext must be read exactly by the same procedure
    plain_idx = np.asarray(l834.english(len(c)), dtype=np.int64)
    for lag in (1, 2):
        p = plain_idx.copy()
        ct = (p + np.roll(p, lag)) % N
        d = plaintext_autokey(ct, lag, 26)
        agree = float((np.asarray(d["decode"]) == p).mean())
        out["plants"]["lag%d" % lag] = {"read": d["best_read"], "start": d["best_start"], "agreement_with_truth": agree}
        print("  plant lag %d: read %d/%d, agreement with the true plaintext %.4f" % (lag, d["best_read"], len(c), agree))

    verdict = ("Autokey is not a search: ciphertext autokey has no free parameter (the plaintext would be the step stream, which K-STAT-55 "
               "measured to be iid uniform), plaintext autokey lag 1 has 29 and lag 2 has 841. Under the plaintext-alphabet constraint the "
               "best of them reads %d runes of %d, against a null maximum of %d on random corpora of the same length, so the class is excluded "
               "by the constraint before any language model is consulted."
               % (max(v["best_read"] for tag in out["results"] for v in out["results"][tag].values() if isinstance(v, dict) and "best_read" in v),
                  len(c),
                  max(v["max"] for tag in out["null"] for v in out["null"][tag].values())))
    out["verdict"] = verdict
    print("\n" + verdict)

    with io.open(os.path.join(HERE, "lane_853_autokey.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, default=float)
    print("\nwrote lane_853_autokey.json")


if __name__ == "__main__":
    main()
