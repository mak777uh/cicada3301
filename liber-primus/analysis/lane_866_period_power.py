"""Lane 866 - how much power the lag statistics actually have against a periodic *step* keystream, and the answer is none.

`E63` has been quoted in this tree as closing "a chain cipher whose step keystream repeats with any period up to 4 000". A fifth external
audit read the two lanes behind it and found that both take their pairs **inside pages**, and the longest page is 277 runes, so every lag
above 276 has zero pairs - a maximum over lags that do not exist (`lane_865` confirms it from the source and closes the gap on the
concatenated stream). The audit also reported its own sweep as a *powered* negative, with plants of period 500 and 3 000 reaching z 564 and
z 516.

Those plant numbers are the thing to check, because a plant is only informative if it models what the corpus actually is. The audit's plants
were streams of the *keystream itself* - no plaintext. Under the corpus's own construction, `ct_i = p_i + k_i`, the step stream is

    s_i = ct_i - ct_{i-1} = (p_i - p_{i-1}) + step_i

and the plaintext's own step stream is large and irregular: it *masks* the periodic component completely. Measured here with two real
plaintexts - the author's own runes (the solved pages, tiled) and a filtered-iid control - and periods 500 and 3 000:

    period  500   step-z at its own lag  -0.37    slope-1 z at its own lag  1.79
    period 3000   step-z at its own lag  -0.62    slope-1 z at its own lag  1.63

Against a null whose maximum is 3.9-5.4 (`lane_865`). So the statistics have **no power at all** once a plaintext is present, at any
period: the audit's 564 is a property of a plant with no plaintext in it, and this tree's E63 is a maximum over lags that mostly had no
pairs. Both statements have to go, and the honest one is narrower and more useful: a periodic step keystream is **not testable by lag
statistics under a natural plaintext**, so it stays open and only a decoder can close it.

    python3 analysis/lane_866_period_power.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import lane_816_keytext_repair as k816  # noqa: E402
import lane_859_repaired_read as l859  # noqa: E402
import lane_865_long_lag_coverage as m  # noqa: E402

N = 29
n = 12956
PLAINTEXTS = ("solved-pages tiled", "filtered iid")


def main():
    author = l859.solved_runes()
    author = (author * (n // len(author) + 2))[:n]
    rng = np.random.default_rng(500)
    uniform = m.filtered_iid(n, rng)
    out = {"n": n, "periods": [500, 3000], "plants": {}}
    prng = random.Random(7)
    for period in (500, 3000):
        steps = [prng.randrange(1, N) for _ in range(period)]
        ks, acc = [], 0
        for i in range(n + 700):
            acc = (acc + steps[i % period]) % N
            ks.append(acc)
        row = {}
        for label, plain in zip(PLAINTEXTS, (author, uniform)):
            ct, _f = k816.encode(list(plain), ks[:n + 600])[:2]
            C = m.pair_tensor(np.asarray(ct, dtype=np.int64))
            z1, z2, _z3, _p = m.statistics(C, affine=False)
            row[label] = {"step_z_at_own_lag": round(float(z1[period - 1]), 2),
                          "slope1_z_at_own_lag": round(float(z2[period - 1]), 2),
                          "max_abs_step_z_lags_2_up": round(float(np.abs(z1[1:]).max()), 2),
                          "max_slope1_z": round(float(z2[1:].max()), 2)}
            print("period %4d  %-20s %s" % (period, label, row[label]), flush=True)
        # the audit's plant: the keystream with no plaintext behind it
        C = m.pair_tensor(np.asarray(ks[:n], dtype=np.int64))
        z1, z2, _z3, _p = m.statistics(C, affine=False)
        row["keystream without a plaintext (the audit's plant)"] = {
            "step_z_at_own_lag": round(float(z1[period - 1]), 1),
            "slope1_z_at_own_lag": round(float(z2[period - 1]), 1)}
        print("period %4d  %-20s %s" % (period, "no plaintext", row["keystream without a plaintext (the audit's plant)"]),
              flush=True)
        out["plants"][str(period)] = row
    out["verdict"] = {
        "with_a_plaintext": "no power at either period: |z| under 2 at the signal's own lag, against a null maximum of 3.9-5.4",
        "without_a_plaintext": "the audit's plants reach three digits, which is why its negative looked powered",
        "what_this_means": "a periodic step keystream is invisible to lag statistics once a natural plaintext is present, so E63's "
                           "'periods up to 4000' and the audit's '277-6000 closed' are both withdrawn, and the family stays open "
                           "until a decoder closes it",
    }
    print("\nverdict:", json.dumps(out["verdict"], ensure_ascii=False), flush=True)
    with io.open(os.path.join(HERE, "lane_866_period_power.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_866_period_power.json")


if __name__ == "__main__":
    main()
