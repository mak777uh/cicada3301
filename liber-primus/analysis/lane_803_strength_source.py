"""Can the observable tell a text-driven repair from a key-driven one? Plant all three and see which reproduces the signature.

E22 measured the last residual anomaly: the doublets clump with a memory of one event (ac(1) = +0.380, z = +3.76; nothing beyond lag 1). A
constant-strength repair produces memoryless gaps, so something makes the strength vary, and two very different things could:

  text-driven   the strength follows a property of the plaintext (a filter applied to the text before the print, or a repair whose trigger
                rate depends on the local letter statistics) - which would mean the suppression carries plaintext information, and would be
                the first exploitable coupling this project has found;
  key-driven    the strength follows the key instead (a per-rune or per-position key property) - which leaks nothing about the plaintext.

The two hypotheses are not distinguishable by argument, so they get plants. Each plant is generated at the corpus's own doublet rate - the
base strength is calibrated so the rate matches 0.00667, otherwise a rate difference would masquerade as a clustering difference - and then
the same three statistics are read off: the rate, ac(1) of the gaps, and the deeper lags.

The reading that matters is a difference between plants at the same rate:

  * if text-driven reproduces ac(1) ~ +0.38 and key-driven stays at 0, the corpus's signature is evidence for plaintext coupling;
  * if both reproduce it, the statistic does not discriminate, and the map must say so instead of claiming a coupling;
  * if neither does, the signature has a third cause nobody has proposed, and the search is on.

    python3 analysis/lane_803_strength_source.py
"""
import json
import math
import os
import random

import numpy as np

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
TARGET_RATE = 86 / 12901.0
N_RUNES = 12900
KMAX = 6
HIGH = set("etaoinshr")  # the letters that carry most of the text, as indices after the -97 mapping


def english(n):
    txt = open(KJV, encoding="utf-8", errors="ignore").read()
    return [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"][:n]


def strength(mode, p, k, base, amp):
    if mode == "constant":
        return base
    if mode == "text":
        return base + (amp if chr(p + 97) in HIGH else -amp)
    if mode == "key":
        return base + (amp if k % 4 == 0 else -amp)
    raise ValueError(mode)


def run_plant(plain, key, mode, base, amp, seed):
    rng = random.Random(seed)
    out, j = [], 0
    per = len(key)
    for p in plain:
        k = key[j % per]
        c = (p + k) % N
        s = strength(mode, p, k, base, amp)
        tries = 0
        while out and c == out[-1] and rng.random() < s and tries < 40:
            j += 1
            tries += 1
            k = key[j % per]
            c = (p + k) % N
        out.append(c)
        j += 1
    return out


def stats(ct):
    eq = np.flatnonzero(np.asarray(ct[1:]) == np.asarray(ct[:-1]))
    rate = len(eq) / (len(ct) - 1)
    g = np.diff(eq).astype(np.float64)
    if len(g) < KMAX + 4:
        return {"rate": rate, "gaps": int(len(g)), "ac": [0.0] * KMAX}
    gm = g - g.mean()
    den = float((gm * gm).sum())
    ac = [float((gm[:-h] * gm[h:]).sum()) / den if den > 0 else 0.0 for h in range(1, KMAX + 1)]
    return {"rate": rate, "gaps": int(len(g)), "ac": ac}


def calibrate(plain, key, mode, amp, seed, target=TARGET_RATE, lo=0.2, hi=0.98):
    """The base strength that lands the plant on the corpus's doublet rate, so the plants differ only in *where* the strength varies."""
    for _ in range(14):
        mid = (lo + hi) / 2
        r = stats(run_plant(plain, key, mode, mid, amp, seed))["rate"]
        if r > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    plain = english(N_RUNES)
    krng = random.Random(4242)
    key = [krng.randrange(N) for _ in range(40)]
    amp = 0.12
    out = {"corpus_reference": {"rate": round(TARGET_RATE, 6), "ac1": 0.380, "ac1_z": 3.76},
           "plant": {"runes": N_RUNES, "key_period": len(key), "amplitude": amp}, "modes": {}}
    for mode in ("constant", "text", "key"):
        base = calibrate(plain, key, mode, amp, seed=1)
        reps = [stats(run_plant(plain, key, mode, base, amp, seed=1000 + i)) for i in range(60)]
        rates = np.asarray([r["rate"] for r in reps])
        acs = np.asarray([r["ac"] for r in reps])
        out["modes"][mode] = {
            "calibrated_base": round(base, 4),
            "rate_mean": round(float(rates.mean()), 6), "rate_sd": round(float(rates.std()), 6),
            "ac_mean": [round(float(v), 4) for v in acs.mean(axis=0)],
            "ac_sd": [round(float(v), 4) for v in acs.std(axis=0)],
            "ac1_z_vs_zero": round(float(acs[:, 0].mean() / (acs[:, 0].std() or 1)), 2),
        }
    text_z = out["modes"]["text"]["ac1_z_vs_zero"]
    key_z = out["modes"]["key"]["ac1_z_vs_zero"]
    text_reproduces = abs(out["modes"]["text"]["ac_mean"][0] - 0.380) < 0.10
    key_reproduces = abs(out["modes"]["key"]["ac_mean"][0] - 0.380) < 0.10
    out["verdict"] = {
        "text_ac1": out["modes"]["text"]["ac_mean"][0],
        "key_ac1": out["modes"]["key"]["ac_mean"][0],
        "constant_ac1": out["modes"]["constant"]["ac_mean"][0],
        "discriminates": bool(text_reproduces and not key_reproduces),
        "statement": (
            ("The observable discriminates, at least between these two plants: a text-driven strength at the corpus's own rate reproduces "
             "ac(1) = %+.3f while a key-driven one stays at %+.3f (constant strength gives %+.3f). So the corpus's +0.380 is evidence that the "
             "suppression follows the plaintext rather than the key - the first coupling to the plaintext this project has measured."
             % (out["modes"]["text"]["ac_mean"][0], out["modes"]["key"]["ac_mean"][0], out["modes"]["constant"]["ac_mean"][0]))
            if (text_reproduces and not key_reproduces) else
            ("The observable does not discriminate between these two plants: text-driven gives ac(1) = %+.3f and key-driven %+.3f, against a "
             "corpus value of +0.380. Both are compatible with the corpus, so the signature cannot be read as evidence for plaintext coupling, "
             "and the map must record it as 'a strength that varies, origin unresolved'."
             % (out["modes"]["text"]["ac_mean"][0], out["modes"]["key"]["ac_mean"][0]))
            if (text_reproduces and key_reproduces) else
            ("Neither plant reproduces the signature: text-driven %+.3f, key-driven %+.3f, constant %+.3f, against the corpus's +0.380. The "
             "clustering therefore has a cause neither hypothesis names, and the next plant has to come from a different family."
             % (out["modes"]["text"]["ac_mean"][0], out["modes"]["key"]["ac_mean"][0], out["modes"]["constant"]["ac_mean"][0]))),
        "caveat": ("Both plants are one member of their family, not the family: a different amplitude or a different plaintext property could "
                   "land elsewhere, so a 'does not discriminate' verdict here bounds these two members, not the two hypotheses."),
    }
    open(os.path.join(HERE, "lane_803_strength_source.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
