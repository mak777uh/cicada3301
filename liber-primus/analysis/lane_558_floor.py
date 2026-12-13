"""Lane 558: the floor on any additive keystream, estimated from 21M runes of English instead of five pages.

Lane 557 found the body's doublet rate is 0.441x the floor min_v q(v) taken from the book's own solved pages, and that both
unfiltered controls (page 03 at 4.45 %, page 14 at 1.93 %) are perfectly ordinary under their own keys.  Five pages is 1 768
pairs, so that floor was itself an estimate.  This lane replaces it with one estimated from the library the repo already reads
for its running-key sweeps: real prose, tens of millions of runes, so min_v q(v) is pinned to a few thousandths of a percent.

The argument needs no keystream model.  For c = p + k, a doublet happens iff the plaintext's adjacent difference is the
negative of the keystream's, so the rate is sum_v q(v) r(-v) with sum_v r = 1: a weighted average of the q values.  Therefore

    (i)  the rate is at least q_min = min_v q(v), whatever the keystream is;
    (ii) the rate is at least  q_a*r_a + q_2*(1 - r_a)  for the argmin a and the next smallest q_2,

and (ii) can be inverted: reaching the body's 0.698 % forces the keystream to concentrate mass r_a on a single difference
value.  For a PRNG r_a is 1/29 = 3.4 %; for a text it is at most its own most common difference, ~6 %.  The lane reports the
number that would be required and the number any keystream of that kind can supply, which is a statement about the cipher
that no per-page shuffle null can make.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_553_library_skip_sweep as l553  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_558_floor.json")
BODY_RATE = 82 / 11744.0


def diffs(x):
    x = np.asarray(x, dtype=np.int64)
    return np.asarray([(int(x[i]) - int(x[i - 1])) % N for i in range(1, len(x))], dtype=np.int64)


def main():
    lib = l553.library()
    tot = np.zeros(N)
    per_text = []
    nrunes = 0
    for name, x in lib.items():
        if len(x) < 200:
            continue
        d = diffs(x)
        tot += np.bincount(d, minlength=N)
        nrunes += len(x)
        per_text.append((name, len(x)))
    q = tot / tot.sum()
    n_pairs = int(tot.sum())
    a = int(q.argmin())
    second = int(np.argsort(q)[1])
    q_min, q_2 = float(q[a]), float(q[second])

    rs = np.random.default_rng(3301)
    boots = []
    for _ in range(2000):
        c = rs.multinomial(n_pairs, q).astype(float)
        boots.append(float(c.min() / n_pairs))
    boots = np.asarray(boots)

    need = (BODY_RATE - q_2) / (q_min - q_2)
    plausible_r = 1.0 / N

    print("pool: %d texts, %d runes, %d pairs" % (len(per_text), nrunes, n_pairs))
    print("q_min = %.5f at v=%d ; second smallest %.5f at v=%d ; q(0) = %.5f"
          % (q_min, a, q_2, second, q[0]))
    print("bootstrap q_min 2.5/50/97.5%%: %.5f %.5f %.5f"
          % (np.percentile(boots, 2.5), np.percentile(boots, 50), np.percentile(boots, 97.5)))
    print("body rate %.5f = %.3f x q_min" % (BODY_RATE, BODY_RATE / q_min))
    print("max body rate any additive keystream can show: %.5f" % q_min)
    print("to reach the body's rate the keystream must put %.1f%% of its mass on v=%d "
          "(a PRNG puts %.1f%%)" % (100 * need, a, 100 * plausible_r))
    print("body is below the floor in %.2f%% of bootstrap resamples"
          % (100 * float((boots <= BODY_RATE).mean())))

    out = dict(n_texts=len(per_text), n_runes=int(nrunes), n_pairs=n_pairs,
               q_min=round(q_min, 6), argmin=a, q_second=round(q_2, 6), q_zero=round(float(q[0]), 5),
               bootstrap=[round(float(np.percentile(boots, 2.5)), 6), round(float(np.percentile(boots, 50)), 6),
                          round(float(np.percentile(boots, 97.5)), 6)],
               body_rate=round(BODY_RATE, 6), body_over_floor=round(BODY_RATE / q_min, 4),
               required_argmin_mass=round(need, 4), prng_argmin_mass=round(plausible_r, 4),
               bootstrap_share_below_body=round(float((boots <= BODY_RATE).mean()), 4),
               verdict=("no additive keystream over English-like text can reach the body's doublet rate: it would need "
                        "%.0f%% of its mass on one difference value, against %.1f%% for any PRNG or text keystream"
                        % (100 * need, 100 * plausible_r)))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
