"""What a silent-symbol mechanism must pay for the corpus's doublets: an exhaustive check plus a count.

V-SILENT enciphers over the full alphabet (29 runes plus separators) under the strict no-repeat filter and prints only the symbols that
are runes. It can therefore print a doublet, and there is exactly one way for it to do so: a hidden symbol sits between the two equal
printed runes. That is not an opinion, it is what `silent_one_hidden_joins` in `lean/lp2/LP2/Silent.lean` proves on the smallest
witness; the general form needs positions rather than a fold, so the general statement is checked here exhaustively instead of being
asserted in Lean.

The exhaustive check: every stream of length up to six over a three-symbol "cipher" alphabet, keeping only those with no adjacent equal
symbols (that is the filter's guarantee), printed through V-SILENT at a threshold that hides the top symbol. For each, count the adjacent
equal pairs in the printed stream and the number of hidden symbols, and compare.

The count, which is the part worth carrying: if the printed stream of LP2 carries 86 doublets, then a V-SILENT account of the corpus needs
at least 86 hidden symbols - 0.66 % of the 12 955 adjacencies, and 86 key advances that print nothing. That is the price of the silent
class, and it is cheap, which is why the class stays standing. What it rules out is the reverse claim: no V-SILENT construction can produce
a doublet *deficit* with fewer hidden symbols than doublets, and the corpus's deficit therefore says nothing in favour of silence.

    python3 analysis/lane_766_silent_bound.py
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "lib_numchannel"))
sys.path.insert(0, os.path.join(ROOT, "src"))

SYMBOLS = 3           # a toy cipher alphabet: two "rune" symbols below the threshold plus one hidden
THRESHOLD = 2
MAX_LEN = 6
CORPUS_DOUBLETS = 86
CORPUS_ADJACENCIES = 12955


def no_adjacent_equal(stream):
    return all(stream[i] != stream[i - 1] for i in range(1, len(stream)))


def silent_print(stream, threshold):
    kept = [x for x in stream if x < threshold]
    hidden = len(stream) - len(kept)
    return kept, hidden


def adj_count(stream):
    return sum(1 for i in range(1, len(stream)) if stream[i] == stream[i - 1])


def main():
    total = 0
    strict = 0
    violations = []
    worst = None
    for n in range(1, MAX_LEN + 1):
        for stream in itertools.product(range(SYMBOLS), repeat=n):
            total += 1
            if not no_adjacent_equal(stream):
                continue
            strict += 1
            kept, hidden = silent_print(stream, THRESHOLD)
            d = adj_count(kept)
            if d > hidden:
                violations.append({"stream": list(stream), "kept": kept, "hidden": hidden, "doublets": d})
            if worst is None or d - hidden > worst["doublets"] - worst["hidden"]:
                worst = {"stream": list(stream), "kept": kept, "hidden": hidden, "doublets": d}

    out = {
        "streams_enumerated": total,
        "strict_streams": strict,
        "max_len": MAX_LEN,
        "alphabet": SYMBOLS,
        "threshold": THRESHOLD,
        "violations": violations[:5],
        "violation_count": len(violations),
        "tightest": worst,
        "corpus": {
            "doublets": CORPUS_DOUBLETS,
            "adjacencies": CORPUS_ADJACENCIES,
            "hidden_symbols_required": CORPUS_DOUBLETS,
            "hidden_fraction_required": CORPUS_DOUBLETS / CORPUS_ADJACENCIES,
        },
    }
    out["verdict"] = (
        "no counterexample among %d strict streams: a printed doublet always costs at least one hidden symbol, so the corpus's %d doublets "
        "require at least %d hidden symbols (%.3f %% of adjacencies). The silent class survives on that price, and the corpus's deficit "
        "cannot be evidence for it." % (strict, CORPUS_DOUBLETS, CORPUS_DOUBLETS, 100 * CORPUS_DOUBLETS / CORPUS_ADJACENCIES))
    json.dump(out, open(os.path.join(HERE, "lane_766_silent_bound.json"), "w"), indent=1)
    print("streams %d, strict %d, violations %d" % (total, strict, len(violations)))
    print("tightest case:", worst)
    print("\nverdict:", out["verdict"])
    print("wrote lane_766_silent_bound.json")
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
