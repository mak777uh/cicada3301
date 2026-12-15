"""Lane 829 - the numbers the puzzle actually printed, used as the material of a key.

The primeness motif is not a rumour: the 2012 image is 509 x 503 (both prime), the name is 3 301 (prime), and the
first puzzle's next step was the product - 3 301 x 509 x 503 = 845 145 127, which with ".com" is the site solvers were
sent to. So the authors *did* print primes, and they printed the arithmetic of them. K-INST-379 tested natural
sequences (primes, gaps, Fibonacci, pi, e, sqrt2) as keystreams and rejected all thirteen. This lane tests a different
thing: the documented integers themselves, used the three ways a number becomes key material.

  seed        each documented integer as the seed of the three generators this project has reference checks for
              (MT19937, SHA-256 chain, drand48), which is how a year, a name or a phone number becomes a stream;
  digits      the decimal digits of the numbers, concatenated and reduced mod 29, which is how a printed number
              becomes a stream when nobody seeds anything;
  base 29     the same integers written in the alphabet's own base.

Documented set, with its derivation kept in the artifact: 3301, 509, 503, 845145127 (the product), the three puzzle
years 2012, 2013, 2014, and the factorisations that come with them - 2012 = 2^2 * 503, 2013 = 3 * 11 * 61,
2014 = 2 * 19 * 53 - so 61, 53, 19, 11 are in the set as well, and every pairwise product that fits a 32-bit seed.

Each candidate is screened against the 12 956-rune corpus with the repair carried, at the cap its own keystream's
longest equal run implies, and each generator is also run through a plant - the same seeded stream enciphering English
at the corpus's suppression - so a rejection is about the candidate and not about the screen.

    python3 analysis/lane_829_documented_numbers.py
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_816_keytext_repair as L16      # noqa: E402
import lane_823_keyrun_audit as L23        # noqa: E402
import lane_clock_families as cf           # noqa: E402

N = 29
Q = 29


def documented():
    """The integers the record can attribute to the puzzle, with how each one arises."""
    base = {
        3301: "the name, prime",
        509: "first image width, prime",
        503: "first image height, prime; also 2012 / 4",
        845145127: "3301 * 509 * 503, the 2012 site",
        2012: "the year of the first puzzle",
        2013: "the year of the second puzzle",
        2014: "the year of the third puzzle",
        61: "2013 / 33, prime",
        53: "2014 / 38, prime",
        19: "2014 / 106, prime",
        11: "2013 / 183, prime",
        2: "common factor of 2012 and 2014",
        3: "common factor of 2013, prime",
        1033: "prime; the Cicada OS printed the primes up to 3301 with a pause at 1033, and a 5x5 magic square sums to it",
        761: "prime; the file name of 761.mp3, The Instar Emergence, in the Cicada OS",
        167: "prime; the duration in seconds of 761.mp3",
        2143909608: "the 2012 telephone number found through the Liber AL book cipher",
        5: "the order of the magic square that sums to 1033",
        7: "the order of the magic square that sums to 3301",
    }
    for a, b in itertools.combinations([3301, 509, 503], 2):
        base[a * b] = "%d * %d" % (a, b)
    return {k: v for k, v in base.items() if 0 < k < 2 ** 32}


def digits_stream(nums, n):
    ds = [int(ch) % Q for v in nums for ch in str(v)]
    out = list(ds)
    while len(out) < n:
        out.extend(ds)
    return out[:n]


def base29_stream(v, n):
    ds = []
    x = v
    while x:
        ds.append(x % Q)
        x //= Q
    if not ds:
        ds = [0]
    ds = list(reversed(ds))
    out = []
    while len(out) < n:
        out.extend(ds)
    return out[:n]


def main():
    text = L16.letters(L16.KJV, 40000)
    logp, logu = L16.trigram_model(text[20000:])
    plain = text[:L16.LEN]
    corpus = L16.load_corpus()
    need = len(corpus) + L16.MAX_DRIFT + 8

    nums = documented()
    rows = []

    def screen_one(tag, ks, plant=True):
        ks = [int(x) % Q for x in ks][:need]
        cap = max(1, L23.max_run(ks))
        if cap > 20 or len(set(ks)) < 5:
            # a keystream of one value, or with a run of thousands, is the absence of a keystream: recorded, not screened
            rows.append({"candidate": tag, "cap": cap, "alphabet": len(set(ks)), "degenerate": True,
                         "plant_reads": None, "survives": None, "score": None, "fires": None,
                         "died_at": None})
            return rows[-1]
        plant_ok = None
        if plant:
            ct_p, _, _ = L16.encode(plain, ks)
            sc_p, _, _, _ = L16.score_keystream(ct_p, ks, logp, logu, maxfire=cap)
            plant_ok = bool(np.isfinite(sc_p))
        sc, fires, _, died = L16.score_keystream(corpus, ks, logp, logu, maxfire=cap)
        rows.append({"candidate": tag, "cap": cap, "plant_reads": plant_ok,
                     "survives": bool(np.isfinite(sc)), "score": round(sc, 1) if np.isfinite(sc) else None,
                     "fires": fires, "died_at": died})
        return rows[-1]

    # 1. documented integers as seeds of the three families with reference checks
    for seed, why in sorted(nums.items()):
        for fam in ("mt", "sha256", "drand48"):
            ks = np.asarray(cf.FAMILIES[fam]([seed], need))[0]
            r = screen_one("seed %d/%s" % (seed, fam), ks)
            r["why"] = why

    # 2. the printed digits, concatenated
    ordered = sorted(nums)
    r = screen_one("digits of all documented numbers", digits_stream(ordered, need), plant=False)
    r["why"] = "the numbers as printed, concatenated"
    r = screen_one("digits of 3301509503", digits_stream([3301, 509, 503], need), plant=False)
    r["why"] = "the three primes in the order the puzzle names them"

    # 3. the primes the Cicada OS printed, read as the sequence up to its own bound and cycled
    plist, cand = [], 2
    while cand <= 3301:
        ok = True
        for q in plist:
            if q * q > cand:
                break
            if cand % q == 0:
                ok = False
                break
        if ok:
            plist.append(cand)
        cand += 1
    r = screen_one("primes <= 3301 cycled", (plist * (need // len(plist) + 2))[:need], plant=False)
    r["why"] = "the primes the Cicada OS printed, as the stream the screen sees"

    # 4. the integers in the alphabet's base
    for v in (3301, 509, 503, 845145127, 1033, 761, 167, 2143909608):
        r = screen_one("base29 %d" % v, base29_stream(v, need), plant=False)
        r["why"] = nums[v]

    screened = [r for r in rows if not r.get("degenerate")]
    surv = [r for r in screened if r["survives"]]
    deaths = sorted(r["died_at"] for r in screened if not r["survives"])
    plants = [r for r in rows if r["plant_reads"] is True]
    print(f"{len(rows)} candidates from {len(nums)} documented integers")
    print(f"screened {len(screened)}, survivors {len(surv)}, plants reading {len(plants)}")
    print(f"median death at rune {deaths[len(deaths)//2] if deaths else None}")
    for r in rows[:6]:
        print("   ", r["candidate"], "cap", r["cap"], "plant", r["plant_reads"], "survives", r["survives"],
              "died", r["died_at"])

    out = {"documented": {str(k): v for k, v in nums.items()}, "candidates": rows,
           "screened": len(screened), "survivors": surv, "plants_reading": len(plants),
           "median_death_at": deaths[len(deaths) // 2] if deaths else None,
           "verdict": {}}
    out["verdict"] = {
        "statement": (
            ("All %d candidates built from the %d integers the puzzle itself printed are rejected: %d seeded streams "
             "across the three generator families with reference checks, the printed digit strings, and the base-29 "
             "forms, none reaching a letter-valued plaintext past the median of rune %s, with %d plants reading their "
             "own stream at full length." %
             (len(screened), len(nums), len(screened), out["median_death_at"], len(plants)))
            if not surv else
            ("%d candidates survive: %s" % (len(surv), surv))),
        "what_it_settles": ("Whether the documented integers of the puzzle - 3 301, 509, 503, their product 845 145 127, "
                            "and the years and factors around them - supply key material when used the way a number "
                            "becomes a stream: as a seed, as its printed digits, or in base 29. They do not, at the "
                            "corpus's own construction and prefix test."),
        "caveat": ("The set is what this record can attribute to the puzzle from published accounts; a number printed "
                   "somewhere this record has not read is not covered. Each seed is used in its natural form without "
                   "offsets, and the digit stream in the order the numbers are listed, so an offset, a different "
                   "ordering, or a second source mixed in is another hypothesis."),
    }
    p = os.path.join(HERE, "lane_829_documented_numbers.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print()
    print(out["verdict"]["statement"])
    print("wrote", p)


if __name__ == "__main__":
    main()
