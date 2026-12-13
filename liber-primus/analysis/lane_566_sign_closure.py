"""Lane 566: close the per-position sign family, and verify the floor's identity while doing it.

Row 4 of the queue asks for an enumeration nobody has run: a sign that flips at an interrupter, so that c = p +- v(key)
position by position.  The book justifies the shape - 14.jpg reads with c = p - v(key) - and a search would be expensive.

It is unnecessary, and the reason is K-INST-220's inequality.  If the sign s_i is a function of *position* (a marker in the
stream: an interrupter, a word parity, a line parity), then c_i = p_i + s_i k_i is still an additive cipher with effective
stream k'_i = s_i k_i, so the doublet identity applies to k' and the floor applies to k' exactly as to k.  No positional
sign rule can reach the corpus's 0.698 %, and enumerating keys would only confirm one keystream at a time.

Two things this lane had to get right before that argument is worth anything, and the first version of it got both wrong.
Both are recorded here because both are easy to repeat:

  signed, not absolute   the doublet condition is p_i - p_(i-1) = -(k_i - k_(i-1)) mod 29.  An earlier version of this
                         lane used |difference|, which folds v and -v together and reports a floor at the wrong index.
                         The identity is verified below by enciphering and measuring, which is how the error surfaced.
  which q applies        word-internal English has a far thinner difference distribution than running English, so the floor
                         depends on whether the plaintext carries its word markers.  In this book it does not: the
                         transcription's `-` carries the spaces and is not a rune, while F in the stream is the *letter* F at
                         3.6 % of runes (K-COR-40).  So the plaintext stream is unspaced and the unspaced q of K-INST-220 is
                         the one that applies - 1.494 %, not the within-word 0.0002 that an earlier draft substituted.

The bound that closes row 4 is therefore the unspaced floor, weakened as far as honesty requires: the 7.05 % of pairs that
sit next to an interrupter are allowed to contribute nothing at all, since the interrupter is where the additive identity
does not hold.
"""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_566_sign_closure.json")
BODY_RATE = 82 / 11744.0
PER = {"F": "F", "U": "U", "V": "U", "O": "O", "R": "R", "C": "C", "K": "C", "G": "G", "W": "W", "H": "H",
       "N": "N", "I": "I", "J": "I", "P": "P", "X": "X", "S": "S", "Z": "S", "T": "T", "B": "B", "E": "E",
       "M": "M", "L": "L", "D": "D", "A": "A", "Y": "Y", "Q": "C"}


def unspaced_stream(path, limit=300000, target=11744):
    """running English with spaces dropped, letters mapped - the same structure as the book's plaintext stream."""
    text = open(path, errors="ignore").read(limit)
    out = []
    for raw in re.findall(r"[A-Za-z]+", text):
        mapped = "".join(PER[c] for c in raw.upper() if c in PER)
        if mapped:
            out.extend(gp.keyword_to_indices(mapped))
        if len(out) >= target:
            break
    return np.asarray(out[:target], dtype=np.int64)


def signed_q(x):
    d = (np.diff(np.asarray(x, dtype=np.int64))) % N
    c = np.bincount(d, minlength=N).astype(float)
    return c / c.sum(), d


def main():
    pt = unspaced_stream(os.path.join(ROOT, "data", "kjv.txt"))
    q, d = signed_q(pt)
    qmin, argmin = float(q.min()), int(q.argmin())

    ds = json.load(open(os.path.join(ROOT, "dataset", "liber_primus.json")))
    adjF = tot_pairs = 0
    for e in ds["pages"]:
        p = int(e["page"])
        if p in (0, 1, 3, 5, 6, 14):
            continue
        x = np.asarray(gp.runes_to_indices(e["runes"]), dtype=np.int64)
        if len(x) < 3:
            continue
        a, b = x[:-1], x[1:]
        adjF += int(((a == 0) | (b == 0)).sum())
        tot_pairs += len(a)
    share = adjF / float(tot_pairs)

    # verify the identity the whole argument rests on: a constant-step keystream must give exactly q(-a)
    rs = np.random.default_rng(3301)
    checks = []
    for a in (1, 4, 7, 18, 25):
        k = (a * np.arange(len(pt))) % N
        ct = (pt + k) % N
        simulated = float((np.diff(ct) % N == 0).mean())
        predicted = float(q[(-a) % N])
        checks.append(dict(step=a, predicted=round(predicted, 5), simulated=round(simulated, 5),
                           abs_error=round(abs(predicted - simulated), 6)))
        print("step %-2d predicted %.5f  simulated %.5f  error %.6f"
              % (a, predicted, simulated, abs(predicted - simulated)))
    uniform = float((np.diff((pt + rs.integers(0, N, size=len(pt))) % N) % N == 0).mean())
    print("uniform keystream simulated %.5f (1/29 = %.5f)" % (uniform, 1.0 / N))

    bound = (1.0 - share) * qmin
    print("\nunspaced q: min %.5f at v=%d, max %.5f, q(0) %.5f"
          % (qmin, argmin, float(q.max()), float(q[0])))
    print("corpus marker-adjacent share of pairs %.4f (%d of %d)" % (share, adjF, tot_pairs))
    print("bound for any positional sign rule: (1 - %.4f) x %.5f = %.5f" % (share, qmin, bound))
    print("corpus %.5f = %.3f x that bound -> %s"
          % (BODY_RATE, BODY_RATE / bound, "EXCLUDED" if BODY_RATE < bound else "not excluded"))

    out = dict(runes=int(len(pt)), q_min=round(qmin, 6), argmin=argmin, q_max=round(float(q.max()), 6),
               q_zero=round(float(q[0]), 5), identity_checks=checks, uniform_simulated=round(uniform, 5),
               marker_adjacent_share=round(share, 5), marker_adjacent_pairs=int(adjF), pairs=int(tot_pairs),
               generous_bound=round(bound, 6), body_rate=round(BODY_RATE, 5),
               body_over_bound=round(BODY_RATE / bound, 4), closed=bool(BODY_RATE < bound),
               verdict=("every positional sign rule is inside the additive class and excluded by the floor: even with "
                        "interrupter-adjacent pairs contributing nothing, the bound is %.4f against the corpus's %.4f"
                        % (bound, BODY_RATE)))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
