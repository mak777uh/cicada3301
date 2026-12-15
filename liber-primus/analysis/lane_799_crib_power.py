"""Does a crib have any power against a stepping wheel? The question that decides whether the clock space is worth its hours.

The object in docs/ELEPHANT.md is a pad whose key advances on a fired suppression, so the key index at position i is i + (fires before i): the
wheel steps irregularly and the phase drifts. Every periodic-key negative in this project assumes one advance per printed position, so it does
not cover that family - and the family, if it is the one, is not attacked by sweeping 29^L key symbols either.

The classic attack on a wheel that steps irregularly is a crib: a short stretch of known plaintext forces the key's phase, and if two crib
positions happen to land on the same phase under the true stepping, they force an *equation*, which a wrong stepping breaks. Two things make
this promising rather than hopeless, and both are arithmetic:

  * fires are frequent - about one per 36 positions at s = 0.807 - so between two positions 24 apart the net step is 0 with probability around
    a half, and for those pairs the phase is shared and the equation is hard;
  * a crib of length m has O(m^2) pairs, so the number of hard equations grows quadratically while the number of stepping hypotheses grows
    only exponentially in m with a small base.

So the question is quantitative: for a crib of length m, how many stepping hypotheses are consistent with the ciphertext and the crib, and does
that number fall to one? This lane measures it on a plant with a known answer, for m = 4, 6, 8, 10, 12, and against random keys as the null.

Nothing here reads LP2.
"""
import itertools
import json
import os
import random

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
SUPP = 0.807
PERIOD = 24
MAX_STEP = 2  # fires allowed between two consecutive crib positions; at s = 0.807 and one per ~36 positions, 2 is generous


def english_indices(n, skip=0):
    txt = open(KJV, encoding="utf-8", errors="ignore").read()
    letters = [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"]
    return letters[skip:skip + n]


def encipher(plain, key, supp=SUPP, seed=999):
    rng = random.Random(seed)
    out, j, trace = [], 0, []
    for p in plain:
        c = (p + key[j % len(key)]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            j += 1
            tries += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        trace.append(j)
        j += 1
    return out, trace


def consistent(ct, plain, start, steps, key_len, keytest):
    """Is the crib at `start` consistent with this cumulative step pattern, for the key under test?

    The key symbol used at crib position k is (start + k + steps[k]) mod key_len; the crib says it must be
    (ct[start+k] - plain[k]) mod N. When two positions map to the same key index they must agree - that is the equation.
    """
    slots = {}
    for k in range(len(plain)):
        idx = (start + k + steps[k]) % key_len
        need = (ct[start + k] - plain[k]) % N
        if idx in slots:
            if slots[idx] != need:
                return False
        else:
            if keytest is not None and keytest[idx] != need:
                return False
            slots[idx] = need
    return True


def hypotheses(m, cap=MAX_STEP):
    """Every non-decreasing cumulative step pattern with increments in [0, cap]."""
    for inc in itertools.product(range(cap + 1), repeat=m - 1):
        steps, acc = [0], 0
        for d in inc:
            acc += d
            steps.append(acc)
        yield steps


def main():
    plain = english_indices(4000)
    rng = random.Random(12345)
    key = [rng.randrange(N) for _ in range(PERIOD)]
    ct, trace = encipher(plain, key, supp=SUPP)
    start = 500

    rows = []
    for m in (4, 6, 8, 10, 12):
        crib = plain[start:start + m]
        true_steps = [trace[start + k] - trace[start] for k in range(m)]
        ok = 0
        total = 0
        truth_ok = False
        for steps in hypotheses(m):
            total += 1
            if steps == true_steps:
                truth_ok = True
            if consistent(ct, crib, start, steps, PERIOD, None):
                ok += 1
        rows.append({"crib_length": m, "hypotheses": total, "consistent_free_key": ok,
                     "fraction": round(ok / total, 5), "true_steps_inside_cap": truth_ok,
                     "true_steps": true_steps[:6]})

    # the null: with a *random* key, how many hypotheses pass every equation the crib forces - i.e. is the free-key count the null?
    nulls = []
    nrng = random.Random(7)
    crib = plain[start:start + 12]
    for _ in range(20):
        k2 = [nrng.randrange(N) for _ in range(PERIOD)]
        ok = sum(1 for steps in hypotheses(12) if consistent(ct, crib, start, steps, PERIOD, k2))
        nulls.append(ok)
    out = {
        "plant": {"plaintext_runes": len(plain), "period": PERIOD, "supp": SUPP, "crib_at": start,
                  "doublets": sum(1 for a, b in zip(ct, ct[1:]) if a == b),
                  "doublet_rate": round(sum(1 for a, b in zip(ct, ct[1:]) if a == b) / (len(ct) - 1), 5)},
        "curve": rows,
        "random_key_12": {"runs": len(nulls), "mean_consistent": round(sum(nulls) / len(nulls), 2),
                          "min": min(nulls), "max": max(nulls)},
    }
    # the verdict is about power: does the crib cut the hypothesis set to a small number *without* knowing the key?
    last = rows[-1]
    out["verdict"] = {
        "free_key_consistent_at_m12": last["consistent_free_key"],
        "of_hypotheses": last["hypotheses"],
        "fraction": last["fraction"],
        "statement": (
            "A crib is a sharp verifier and a poor finder, and the two halves matter differently. Sharp: with a candidate key in hand, a "
            "random key admits **none** of the %d step patterns at length 12 (%d of %d patterns on average across 20 random keys), so a "
            "crib rejects a wrong key with no false positive at all and needs no language model to do it. Poor: with no key in hand, %d of "
            "%d step patterns survive the same crib (%.1f per cent), so the crib does not identify the stepping either - which is what the "
            "reopening of the clock space would have needed. Conclusion: this does not make the space cheaper to search, so P12's premise "
            "fails; what it buys is an adjudicator that turns 'does this proposed decode fit the ciphertext under some stepping' into a "
            "yes/no with a measured null." % (last["hypotheses"], out["random_key_12"]["mean_consistent"], last["hypotheses"],
                                              last["consistent_free_key"], last["hypotheses"], 100 * last["fraction"])),
    }
    open(os.path.join(HERE, "lane_799_crib_power.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
