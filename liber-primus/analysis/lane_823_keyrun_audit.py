"""Lane 823 - how many fires at a position can a keytext need?  A run audit, before trusting a cap.

The keytext screens (lane 816, lane 817) allow two fires at a position, and lane 822 showed that a cap can make a
screen unable to represent its own plant: a uniform keystream puts three fires at a position in about one plant in
two, because multiplicity k needs k consecutive equal key symbols and 29^-2 is not small over 12 956 positions.

So the cap that was enough for a random 29-ary keystream is a question for a *text* keystream, and it is answered by
one number per candidate: the longest run of equal consecutive symbols. A text whose longest run is 2 cannot need
three fires anywhere, so the cap-2 screens are complete for it; a text with a run of 3 can, and any candidate derived
from it - reversed, offset, folded - inherits the run, because those transformations preserve equality of
neighbours (reversal and folding are injective, an offset is a translation).

    python3 analysis/lane_823_keyrun_audit.py
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEYDIR = os.path.join(ROOT, "data", "keys")


def letters(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    return [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"]


def max_run(seq):
    best = cur = 1 if seq else 0
    for a, b in zip(seq, seq[1:]):
        cur = cur + 1 if a == b else 1
        best = max(best, cur)
    return best


def main():
    files = sorted(glob.glob(os.path.join(KEYDIR, "**", "*.txt"), recursive=True))
    rows = []
    for path in files:
        ks = letters(path)
        if not ks:
            continue
        rows.append({"file": os.path.relpath(path, ROOT), "runes": len(ks), "max_run": max_run(ks)})
    hist = {}
    for r in rows:
        hist[r["max_run"]] = hist.get(r["max_run"], 0) + 1
    long_enough = [r for r in rows if r["runes"] >= 12956]
    hist_le = {}
    for r in long_enough:
        hist_le[r["max_run"]] = hist_le.get(r["max_run"], 0) + 1
    worst = sorted(rows, key=lambda r: -r["max_run"])[:5]

    print(f"{len(rows)} keytexts read; longest equal run {max(r['max_run'] for r in rows)}")
    print("max-run histogram, all texts:", dict(sorted(hist.items())))
    print(f"{len(long_enough)} of them are at least 12 956 runes; histogram:", dict(sorted(hist_le.items())))
    print("longest runs:", [(r["file"].split("/")[-1], r["max_run"]) for r in worst])
    three = [r for r in rows if r["max_run"] >= 3]
    print(f"texts that can need three fires at a position: {len(three)}")
    print(f"texts that are long enough to be a keystream for the whole corpus: "
          f"{sum(1 for r in long_enough if r['max_run'] >= 3)} of {len(long_enough)}")

    out = {"texts": len(rows), "max_run_histogram": dict(sorted(hist.items())),
           "long_enough": len(long_enough), "long_enough_histogram": dict(sorted(hist_le.items())),
           "run_ge_3": len(three), "run_ge_3_long_enough": sum(1 for r in long_enough if r["max_run"] >= 3),
           "worst": worst, "files": rows}
    p = os.path.join(HERE, "lane_823_keyrun_audit.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print("wrote", p)


if __name__ == "__main__":
    main()
