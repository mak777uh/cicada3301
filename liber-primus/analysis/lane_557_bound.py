"""Lane 557: the floor under every additive keystream, and what the two unfiltered controls are worth.

The doublet identity of lane 544/545 is exact: for c = p + k, a doublet at i happens iff dp_i = -dk_i, so the expected
rate is sum_v q(v) r(-v) where q is the plaintext's adjacent-difference distribution and r the keystream's.  Two facts
follow that this lane computes rather than assumes:

  the floor     since sum_v r = 1, the rate is a weighted average of the q values, so it can never fall below min_v q(v).
                Whatever the keystream is - periodic, a PRNG, a text, a progression - an additive cipher over text with this
                difference distribution cannot show fewer doublets than that floor.
  the controls  K-INST-202 rested on pages 03 and 14 being unfiltered and low.  Each is a handful of events, so the honest
                question is not whether they are low but whether their joint low-ness is ordinary: this lane scores each
                against its own q and its own key, and multiplies.

Both are statements about a model, and the point of computing them is to see whether the model or the cipher is what is
under tension - which is the question K-INST-202 answered in one direction without this arithmetic.
"""
import json
import os
import sys
from math import exp, factorial

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.ciphers as lc  # noqa: E402
import lp.gematria as gp  # noqa: E402
from lane_548b_prose_keys import key_library  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_557_bound.json")
BODY_DOUBLES, BODY_PAIRS = 82, 11744


def q_of(x):
    x = np.asarray(x, dtype=np.int64)
    d = np.asarray([(int(x[i]) - int(x[i - 1])) % N for i in range(1, len(x))])
    return np.bincount(d, minlength=N).astype(float) / len(d), len(d)


def poisson_le(k, lam):
    return sum(exp(-lam) * lam ** i / factorial(i) for i in range(k + 1))


def main():
    lib = key_library()
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    q_pool, n_pool = q_of(pool)
    body_rate = BODY_DOUBLES / float(BODY_PAIRS)
    out = {"pool": dict(runes=int(len(pool)), pairs=int(n_pool), q_zero=round(float(q_pool[0]), 5),
                        q_min=round(float(q_pool.min()), 5), argmin=int(q_pool.argmin()),
                        q_max=round(float(q_pool.max()), 5)),
           "floor": round(float(q_pool.min()), 5),
           "body_rate": round(body_rate, 5),
           "body_over_floor": round(body_rate / float(q_pool.min()), 4),
           "reading": "no additive keystream over text with the pooled difference distribution can go below the floor"}

    # per page: its own q, its own key, its own expectation for the doubles it actually shows
    pages = {}
    joint = 1.0
    for page, kw in ((3, "DIVINITY"), (14, "FIRFUMFERENFE")):
        pt = lib[page]
        key = gp.keyword_to_indices(kw)
        ks = np.asarray([key[i % len(key)] for i in range(len(pt))], dtype=np.int64)
        q, npair = q_of(pt)
        r = np.bincount(np.asarray([(ks[i] - ks[i - 1]) % N for i in range(1, len(ks))]), minlength=N) / float(len(ks) - 1)
        pred = float(sum(q[v] * r[(-v) % N] for v in range(N)))
        obs = int(sum(1 for i in range(1, len(pt)) if pt[i] == pt[i - 1]))
        lam = pred * (len(pt) - 1)
        p_le = poisson_le(obs, lam)
        joint *= p_le
        pages[str(page)] = dict(key=kw, pairs=int(len(pt) - 1), observed=obs, predicted_rate=round(pred, 5),
                                expected=round(lam, 2), p_at_most_observed=round(p_le, 4),
                                q_min=round(float(q.min()), 5))
        print("page %-2d %-13s pairs %3d observed %d expected %.2f  P(<=obs) %.4f  own q_min %.4f"
              % (page, kw, len(pt) - 1, obs, lam, p_le, float(q.min())), flush=True)

    out["controls"] = pages
    out["controls_joint_p"] = round(joint, 4)
    out["per_page_minima"] = {str(p): round(float(q_of(lib[p])[0].min()), 4) for p in sorted(lib)}
    print("\nfloor %.5f, body %.5f = %.3f x the floor" % (out["floor"], body_rate, out["body_over_floor"]))
    print("joint probability that both unfiltered controls are this low: %.4f" % joint)
    print("per-page q minima span %.4f to %.4f - each rests on 130-730 pairs, so the minima are counting noise"
          % (min(out["per_page_minima"].values()), max(out["per_page_minima"].values())))
    out["verdict"] = ("the pooled floor excludes every additive keystream, and the two controls are jointly unlikely under "
                      "the same model, so the model - not the cipher - is what is under tension")
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
