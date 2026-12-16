"""The doublet law in closed form: the deficit is a measurement of the filter, not a fit, and the corpus pins the suppression at 0.8128.

The count of adjacent equal runes in LP2 - 86 in 12 955 pairs, 0.664 per cent against the 446.7 a uniform stream carries - was explained by
running the encoder at a chosen suppression and comparing. That is a fit. `lean/lp2/LP2/Doublet.lean` supplies the part that is not
stochastic, and this lane supplies the part that is:

    a position is (k, last): k rejected draws and the symbol printed. Every rejected draw printed the previous symbol, by the filter's own
    rule. So hits = fires + doublets and draws = positions + fires - identities, proved in Lean, with no probability in them.

    each draw is (plaintext + key) mod 29, so with a uniform key it prints any given symbol with probability 1/29 *whatever the plaintext
    is*. Hence E[hits] = draws / 29, and substituting:

        29 (fires + doublets) = positions + fires

    which solves to fires = (positions - 29 doublets)/28. The one stochastic input left is how many draws a position consumes when the coin
    keeps rejecting: a geometric sum, because a rejection requires the draw to equal the previous symbol (probability 1/29) and the coin to
    sustain it (probability s) - so

        P(doublet) = sum_{m>=0} (1/29)^{m+1} s^m (1-s) = (1/29)(1-s)/(1-s/29)

    and the inversion of that map is

        s = (1 - 29 P)/(1 - P)

The lane checks the closed form against the encoder itself, inverts it on the corpus with an error bar, computes the fire count and the key
consumption the law implies, and then applies it to the one page inside LP2 that is already solved - where the doublet rate is *above* the
uniform floor, which is the opposite of the deficit and needs to be stated.

    python3 analysis/lane_916_doublet_law.py
"""
import io
import json
import os
import random
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_916_doublet_law.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
SUPP = 0.807
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"


def law(s):
    """P(doublet) as a function of the suppression, exactly, as a Fraction."""
    s = Fraction(s)
    return (Fraction(1, N) * (1 - s)) / (1 - s / N)


def invert(P):
    """The suppression implied by an observed doublet rate."""
    P = Fraction(P)
    return (1 - N * P) / (1 - P)


def encode(plain, key, s, rng):
    out, j = [], 0
    for p in plain:
        c = (p + key[j % len(key)]) % N
        while out and c == out[-1] and rng.random() < s:
            j += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        j += 1
    return out


def doublet_rate(seq):
    a = list(seq)
    return sum(1 for x, y in zip(a[:-1], a[1:]) if x == y) / max(len(a) - 1, 1)


def main():
    corpus, pages = load()
    n = len(corpus)
    d = sum(1 for x, y in zip(corpus[:-1], corpus[1:]) if x == y)
    P_obs = Fraction(d, n - 1)
    s_hat = invert(P_obs)

    # 1. the closed form against the encoder itself
    checks = []
    for s in (0.0, 0.5, 0.807, 0.95):
        rates = []
        for k in range(6):
            rng = random.Random(3301 + k)
            key = [rng.randrange(N) for _ in range(997)]
            plain = [rng.randrange(N) for _ in range(4000)]
            rates.append(doublet_rate(encode(plain, key, s, rng)))
        checks.append({"s": s, "law": float(law(s)), "simulated_mean": sum(rates) / len(rates),
                       "simulated_sd": (sum((r - sum(rates) / len(rates)) ** 2 for r in rates) / (len(rates) - 1)) ** 0.5})

    # 2. the plaintext-independence the law implies: same key, two different plaintexts, same rate
    rng = random.Random(7)
    key = [rng.randrange(N) for _ in range(997)]
    plain_a = [rng.randrange(N) for _ in range(4000)]
    plain_b = [(i * 7) % N for i in range(4000)]
    indep = {"uniform_plaintext": doublet_rate(encode(plain_a, key, 0.807, random.Random(11))),
             "structured_plaintext": doublet_rate(encode(plain_b, key, 0.807, random.Random(12)))}

    # 3. the corpus reading, with an error bar from the counting statistics
    sd_d = (n * float(P_obs) * (1 - float(P_obs))) ** 0.5
    lo = invert(Fraction(max(d - round(sd_d), 1), n - 1))
    hi = invert(Fraction(min(d + round(sd_d), n - 2), n - 1))

    # 4. what the law says the key stream consumed, and the internal consistency of that number
    fires = Fraction(n - N * d, N - 1)
    draws = n + fires
    per_position = Fraction(1) / (1 - s_hat / N)

    # 5. the solved page inside LP2, where the rate points the other way
    anend_rate = Fraction(2, 44)  # AN END: two adjacent doublets in 45 runes (K-COR-36, EXP-270)
    anend_lawless = Fraction(1, N)
    # probability of seeing >= 2 doublets in 44 pairs under LP2's own filter
    lam = 44 * float(law(s_hat))
    p_ge2 = 1 - (1 + lam) * pow(2.718281828459045, -lam)

    result = {
        "corpus": {"runes": n, "doublets": d, "rate": float(P_obs), "uniform_rate": 1.0 / N,
                   "ratio": float(P_obs) / (1.0 / N)},
        "closed_form": {"law": "(1/29)(1-s)/(1-s/29)", "s_hat": float(s_hat),
                        "s_hat_lo": float(lo), "s_hat_hi": float(hi),
                        "s_hat_exact": str(s_hat)},
        "simulation_check": checks,
        "plaintext_independence": indep,
        "consumption": {"fires": float(fires), "draws": float(draws),
                        "draws_per_position": float(draws / n), "law_draws_per_position": float(per_position)},
        "an_end": {"rate": float(anend_rate), "uniform_floor": float(anend_lawless),
                   "s_implied": float(invert(anend_rate)) if anend_rate < Fraction(1, N) else None,
                   "p_two_or_more_under_lp2_filter": p_ge2},
        "lean": ["hits_eq_fires_add_doublets", "draws_eq_length_add_fires", "doublets_le_draws",
                 "fires_from_doublets"],
        "note": ("The law is exact given a uniform key and the burn rule; the only fitted quantity is s, and the corpus determines it by "
                 "inversion rather than by search. The identities it rests on are proved in lean/lp2/LP2/Doublet.lean."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("corpus: %d doublets in %d pairs = %.5f, uniform %.5f, ratio %.3f" % (d, n - 1, float(P_obs), 1.0 / N,
                                                                                float(P_obs) * N))
    for c in checks:
        print("  s %.3f  law %.5f  simulated %.5f +- %.5f" % (c["s"], c["law"], c["simulated_mean"], c["simulated_sd"]))
    print("plaintext independence: uniform %.5f  structured %.5f" % (indep["uniform_plaintext"],
                                                                     indep["structured_plaintext"]))
    print("inversion: s = %.4f  [%.4f, %.4f]  exact %s" % (float(s_hat), float(lo), float(hi), s_hat))
    print("consumption: fires %.1f, draws %.1f = %.4f per position (law %.4f)"
          % (float(fires), float(draws), float(draws / n), float(per_position)))
    print("AN END: %.4f against the uniform floor %.4f; P(>=2 doublets under LP2's filter) = %.3f"
          % (float(anend_rate), float(anend_lawless), p_ge2))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
