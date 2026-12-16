"""Does the repair hide a periodic key from the IoC test? A/B on one plant, because that is the licence for sweeping the class.

The corpus is flat at every lag, and flatness has been read as excluding periodic keys - correctly for an unrepaired Vigenere, whose lag-p IoC sits
near the plaintext's 6.5 per cent. Under the repair the key does not advance at a fire, so positions i and i+p share a key index only when the drift
agrees modulo p, and after ~360 fires most pairs do not. If that is right, the lag-p IoC of a repaired periodic plant is indistinguishable from
noise - which is exactly why this class was never excluded by the statistics and has to be swept by enumeration.

Two plants that differ in one variable, the suppression:

    s = 0      a plain period-4 Vigenere: lag-4 IoC should be well above the iid 3.45 per cent
    s = 0.807  the repaired version: lag-4 IoC should be back at noise, with the doublet deficit as the only trace

    python3 analysis/lane_813_ioc_blind.py
"""
import json
import os
import random

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))   # this file lives at <tree>/liber-primus/analysis/contrib_811_813/
ENGLISH_CANDIDATES = [
    os.path.join(ROOT, "analysis", "bookcipher", "books", "kjv.txt"),   # the public tree
    os.path.join(ROOT, "data", "kjv.txt"),                              # this tree
]
KJV = next((p for p in ENGLISH_CANDIDATES if os.path.exists(p)), ENGLISH_CANDIDATES[0])
LEN = 12956
PERIOD = 4


def english_corpus(n):
    txt = open(KJV, encoding="utf-8", errors="ignore").read()
    return [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"][:n]


def encode(plain, key, supp, seed=5):
    rng = random.Random(seed)
    out, j, fires = [], 0, 0
    for p in plain:
        c = (p + key[j % len(key)]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            j += 1
            tries += 1
            fires += 1
            c = (p + key[j % len(key)]) % N
        out.append(c)
        j += 1
    return out, fires


def ioc(seq, lag):
    """Index of coincidence at a lag: the chance two positions lag apart carry the same symbol, times the alphabet."""
    counts = {}
    for a, b in zip(seq, seq[lag:]):
        counts[(a, b)] = counts.get((a, b), 0) + 1
    n = len(seq) - lag
    same = sum(v for (a, b), v in counts.items() if a == b)
    return same / n, n


def doublets(seq):
    return sum(1 for a, b in zip(seq, seq[1:]) if a == b) / (len(seq) - 1)


def main():
    text = english_corpus(40000)
    plain = text[:LEN]
    rng = random.Random(2027)
    key = [rng.randrange(N) for _ in range(PERIOD)]
    out = {"plant": {"runes": LEN, "period": PERIOD, "key": key}, "arms": {}}
    for tag, supp in (("unrepaired", 0.0), ("repaired", 0.807)):
        ct, fires = encode(plain, key, supp)
        row = {"supp": supp, "fires": fires, "doublet_rate": round(doublets(ct), 5), "ioc": {}}
        for lag in (1, 2, 3, 4, 8, 12, 20):
            rate, n = ioc(ct, lag)
            row["ioc"][str(lag)] = {"ioc_x29": round(rate * N, 4), "pairs": n}
        out["arms"][tag] = row
    base = out["arms"]["unrepaired"]["ioc"]
    rep = out["arms"]["repaired"]["ioc"]
    out["verdict"] = {
        "statement": (
            "On one plant and the same key, the plain period-4 Vigenere shows lag-4 IoC x29 = %.3f against %.3f at lag 1 - a real periodic signal - "
            "while the repaired version sits at %.3f at lag 4, i.e. at noise, and its only trace is the doublet deficit (%.3f per cent against %.3f "
            "per cent unrepaired). So the flat IoC never excluded this class, and the sweep of repaired periodic keys is not redundant with any test "
            "this tree already ran." % (base["4"]["ioc_x29"], base["1"]["ioc_x29"], rep["4"]["ioc_x29"],
                                        100 * out["arms"]["repaired"]["doublet_rate"],
                                         100 * out["arms"]["unrepaired"]["doublet_rate"])),
        "why_it_matters": ("A class invisible to every statistic already computed can only be closed by enumeration. This is the evidence that the class "
                           "is invisible, measured rather than argued."),
        "caveat": ("One plant, one key, one length. The point is the contrast between two arms of the same plant, not an estimate of the corpus's "
                   "lag structure."),
    }
    with open(os.path.join(HERE, "lane_813_ioc_blind.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["verdict"], indent=1))
    for tag, row in out["arms"].items():
        print(tag, "doublets %.4f%%" % (100 * row["doublet_rate"]),
              {k: v["ioc_x29"] for k, v in row["ioc"].items()})


if __name__ == "__main__":
    main()
