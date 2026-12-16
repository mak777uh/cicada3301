"""Their own decoder on the real matrix and on a null: does the instrument read English from noise too?

The claim's package contains `matrix.txt` (the 27x27 grid), a C++ decoder and a README that says what the programme is: "The decoder starts the full **opening search**
(`free`) by default"; "the C++ search checks whether a decrypted block can be covered entirely by **words** before ranking it"; readings are "ranked by frequency
score"; there are `--opening`, `--max-depth`, `--blocks`, `--all-lengths`. That is a search over routes and openings scored by an English model - the method of a
Bible-code hunt, not a key recovered from the text - and `lane_893` already priced how many word fits such a space contains.

So the question stops being "is the arithmetic right" (it is) and becomes "does this instrument have power": run their decoder on the real matrix and on a null matrix
built by permuting the same corpus - identical unigram statistics, no structure - at the same depth, and compare what each one reads and how well it scores. A search
that finds word-covering readings in shuffled runes is not evidence about the book.

This file writes the null matrix and runs both through the claim's own binary; the numbers it reports are the fraction of blocks covered by words and the best score at
each depth.

    python3 analysis/lane_896_c27_null_matrix.py [--depth N]
"""
import io
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

CLAIM = os.path.join(HERE, "c27_claim", "decoder")
LABELS = {"S/Z": 15, "H": 8, "E": 18, "O": 3, "G": 6, "M": 19, "IA/IO": 27, "F": 0, "Y": 26, "NG": 21,
          "C/K": 5, "TH": 2, "J": 11, "AE": 25, "OE": 22, "N": 9, "W": 7, "B": 17, "U/V": 1, "P": 13,
          "I": 10, "X": 14, "D": 23, "T": 16, "L": 20, "R": 4, "A": 24, "EO": 12, "U": 1, "V": 1, "C": 5, "K": 5, "S": 15, "Z": 15, "IA": 27, "IO": 27}


def read_matrix(path, corpus):
    """the grid's tokens, with the token->index map learned from the corpus itself: matrix.txt is the corpus's first 729 runes"""
    rows = [ln.split() for ln in io.open(path, encoding="utf-8").read().strip().splitlines() if ln.strip()]
    if len(rows) != 27 or any(len(r) != 27 for r in rows):
        raise SystemExit("matrix is not 27x27: %s" % [len(r) for r in rows])
    flat = [tok for r in rows for tok in r]
    learned, conflicts = {}, []
    for pos, tok in enumerate(flat):
        i = int(corpus[pos])
        if tok in learned and learned[tok] != i:
            conflicts.append((tok, learned[tok], i))
        learned[tok] = i
    if conflicts:
        raise SystemExit("the grid does not agree with the corpus, so labels cannot be learned: %s" % conflicts[:4])
    return [[learned[tok] for tok in r] for r in rows], learned


def write_matrix(path, idx):
    """labels chosen the way the claim's own file writes them, so the decoder sees an identical vocabulary"""
    inv = {}
    for lab, i in LABELS.items():
        inv.setdefault(i, lab)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        for r in idx:
            fh.write(" ".join(inv[i] for i in r) + "\n")


def run(matrix, depth, extra=()):
    cmd = ["bash", "./decode_cpp", matrix, "--opening", "scan", "--max-depth", str(depth)] + list(extra)
    out = subprocess.run(cmd, cwd=CLAIM, capture_output=True, text=True, timeout=1200)
    return out.stdout + out.stderr


def parse_readings(txt):
    best = None
    blocks = []
    for line in txt.splitlines():
        m = re.match(r"#(\d+)\s+score=(-?[\d.]+)\s+blocks=(\d+)\s+runes=(\d+)", line)
        if m:
            blocks.append({"rank": int(m.group(1)), "score": float(m.group(2)),
                           "blocks": int(m.group(3)), "runes": int(m.group(4))})
            if best is None or m.group(2) and float(m.group(2)) > best:
                best = float(m.group(2))
    return blocks, best


def main():
    depth = 1
    if "--depth" in sys.argv:
        depth = int(sys.argv[sys.argv.index("--depth") + 1])
    runes, _pg = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    real_path = os.path.join(CLAIM, "matrix.txt")
    idx, learned = read_matrix(real_path, a)
    grid = np.asarray(idx, dtype=np.int64).ravel()
    out = {"real_matches_corpus": bool(np.array_equal(grid, a[:729])), "depth": depth}
    print("matrix.txt equals the canonical corpus's first 729 runes: %s" % out["real_matches_corpus"], flush=True)

    rng = np.random.default_rng(896)
    null_idx = rng.permutation(a)[:729].reshape(27, 27)
    null_path = os.path.join(CLAIM, "matrix_null.txt")
    global LABELS
    LABELS = dict(learned)
    write_matrix(null_path, null_idx.tolist())

    for name, path in (("real", real_path), ("null", null_path)):
        txt = run(path, depth)
        reads, best = parse_readings(txt)
        out[name] = {"readings": len(reads), "best_score": best, "top": reads[:5],
                     "tail": [l for l in txt.splitlines() if l.startswith("Admissible") or "Terminal" in l][:3]}
        print("%-5s: %d readings, best score %s, top %s" % (name, len(reads), best, reads[:3]), flush=True)

    rb = out["real"]["best_score"]
    nb = out["null"]["best_score"]
    out["verdict"] = ("the instrument has no power at this depth: the shuffled matrix produces %d readings with best score %s against the real matrix's %d at %s - a "
                      "search that reads words out of permuted runes is measuring its own dictionary, not the book"
                      % (out["null"]["readings"], nb, out["real"]["readings"], rb)
                      if out["null"]["readings"] > 0.5 * max(out["real"]["readings"], 1) else
                      "at depth %d the real matrix yields %d readings against the shuffled matrix's %d (best scores %s and %s), so the instrument does discriminate at "
                      "this depth and the claim deserves the deeper run" % (depth, out["real"]["readings"], out["null"]["readings"], rb, nb))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_896_c27_null_matrix.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_896_c27_null_matrix.json")


if __name__ == "__main__":
    main()
