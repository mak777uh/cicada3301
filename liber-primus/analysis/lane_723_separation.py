"""Can a within-word letter model even see the duplications? A supervised separation test.

Before writing another decoder it is worth asking whether the statistic it would optimise can tell the true placement from the false
one. The solved tier 1 publishes its phase per position (analysis/c20/tier1_spec.json), so the true duplications are known: 50
positions where the key index advances by two instead of one. That makes the question measurable rather than a matter of decoder
engineering.

The path is rebuilt exactly as analysis/c20/read_tier1.py rebuilds it - decoys removed, span repairs applied - so the phase used
here is the published one. For every position, two errors are scored over a window of L plaintext runes: a missed duplication,
where the phase lags one key symbol from here on, and a spurious one, where it leads. Each is compared against the truth by the
within-word bigram log-likelihood ratio. Reported: means and the AUC, the chance a true position separates from a false one.
An AUC near one half means no decoder of this family can work and the model, not the search, is what has to change.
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
from lane_721_word_bigram import bigram  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
RUNE = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
IDX = {c: i for i, c in enumerate(RUNE)}
spec = json.load(open(os.path.join(C20, "tier1_spec.json")))
printed = [IDX[c] for c in open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read() if c in IDX]
key = spec["key"]
decoys = set(spec["decoys"])
cipher = [printed[i] for i in range(len(printed)) if i not in decoys]
ph = list(spec["phase"])
for lo, hi, d in spec["spans"]:
    for i in range(lo, hi):
        ph[i] = (ph[i] + d) % 8
skips = {i: d for i, d in spec["skips"]}
plain = [(cipher[i] - key[(ph[i] + skips.get(i, 0)) % 8]) % N for i in range(len(cipher))]
tail = list(spec["tail"])
plain = plain[:1800] + tail                      # the last 81 runes are carried as data, exactly as read_tier1.py does
assert len(plain) == len(cipher) == 1881, (len(plain), len(cipher))


def phase_of(j):
    return (ph[j] + skips.get(j, 0)) % 8


def step(j):
    return (phase_of(j + 1) - phase_of(j)) % 8


steps = [step(j) for j in range(len(plain) - 1)]
dup = {j for j, s in enumerate(steps) if s == 2}
assert len(dup) == 50, len(dup)
dups_sorted = sorted(dup)
csum = np.cumsum([1 if j in dup else 0 for j in range(len(plain))])


def path(lag, lead):
    """letters along the same ciphertext with the phase displaced by lag missed and lead spurious duplications"""
    out = []
    for j in range(len(plain)):
        base = phase_of(j)
        missed = csum[j - 1] if (lag and j) else 0
        spoiled = csum[j - 1] if (lead and j) else 0
        out.append((cipher[j] - key[(base - int(missed) + int(spoiled)) % 8]) % N)
    return out


truth = list(plain)
miss = path(True, False)
extra = path(False, True)
print("truth     head : %s" % gp.indices_to_translit(truth[:48]))
print("missed-dup head : %s" % gp.indices_to_translit(miss[:48]))


def window_delta(alt, L, positions):
    big = bigram()
    out = []
    for p in positions:
        if p + L > len(truth) or p < 1:
            continue
        pt = truth[p - 1]
        pa = alt[p - 1]
        dt = da = 0.0
        for t in range(L):
            dt += big[pt, truth[p + t]]
            da += big[pa, alt[p + t]]
            pt, pa = truth[p + t], alt[p + t]
        out.append(dt - da)
    return out


def auc(pos, neg):
    pos, neg = np.array(pos, dtype=float), np.array(neg, dtype=float)
    if not len(pos) or not len(neg):
        return float("nan")
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def main():
    bigram()
    table = {}
    for L in (4, 8, 12, 24, 48, 96):
        rows = {}
        for name, alt in (("missed", miss), ("spurious", extra)):
            pos = window_delta(alt, L, dups_sorted)
            far = [j for j in range(1, len(truth) - L)
                   if j not in dup and not any(0 < j - d <= 3 for d in dups_sorted)]
            neg = window_delta(alt, L, far)
            rows[name] = {"true_mean": float(np.mean(pos)), "false_mean": float(np.mean(neg)),
                          "auc": auc(pos, neg), "n_true": len(pos), "n_false": len(neg),
                          "per_rune_true": float(np.mean(pos) / L), "per_rune_false": float(np.mean(neg) / L)}
            print("L=%2d %-8s: true %+8.2f (%+5.2f/rune)  false %+8.2f (%+5.2f/rune)  AUC %.3f"
                  % (L, name, rows[name]["true_mean"], rows[name]["per_rune_true"],
                     rows[name]["false_mean"], rows[name]["per_rune_false"], rows[name]["auc"]), flush=True)
        table["L%d" % L] = rows
    json.dump(table, open(os.path.join(HERE, "lane_723_separation.json"), "w"), indent=1)
    print("\nwrote lane_723_separation.json")


if __name__ == "__main__":
    main()
