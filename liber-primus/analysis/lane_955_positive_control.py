"""Lane 955 - the positive control: a gate that proves these instruments can read something.

Two external audits made the same point in different words: the ledger is full of
negatives and has no evidence that the instrument can read anything at all, so a
negative result could be a property of the instrument rather than of the corpus.
The book supplies the control in its own front matter - runes 0-200 of the master
decode under the 29-rune mirror to the warning formula and read at -3.073 where
English reads -2.965 (K-EXT-58).

This script turns that into a gate with three assertions, so that a broken scorer,
a swapped alphabet, a corrupted transcription or a mis-set corpus offset fails
loudly instead of quietly weakening every negative in the tree:

    1. the mirror decode reads          >= -3.30   (currently -3.073)
    2. the same runes read straight      <= -3.80   (currently -3.973)
    3. the corpus reads                  <= -3.90   (currently -4.004)

It exits 0 only when all three hold, and prints the three numbers on one line.

    python analysis/lane_955_positive_control.py
"""

import os
import sys
import tempfile
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc
import lane_934_word_anchored_decode as L

MASTER_URL = ("https://raw.githubusercontent.com/rtkd/iddqd/"
              "f2267b0c2f1e1d2662806b90b9c3a2953b3a7023/"
              "liber-primus__transcription--master/liber-primus__transcription--master.txt")
MIRROR_MIN = -3.30
STRAIGHT_MAX = -3.80
CORPUS_MAX = -3.90


def master():
    cache = os.path.join(tempfile.gettempdir(), "lp_master_15933.txt")
    if os.path.exists(cache):
        txt = open(cache, encoding="utf-8").read()
    else:
        req = urllib.request.Request(MASTER_URL, headers={"User-Agent": "lane-955"})
        with urllib.request.urlopen(req, timeout=90) as r:
            txt = r.read().decode("utf-8", "replace")
        open(cache, "w", encoding="utf-8").write(txt)
    return np.array([cc.IDX[c] for c in txt if c in cc.IDX], dtype=np.int64)


def main():
    m = master()
    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    probe = corpus[:400]
    off = max(range(0, len(m) - len(probe) + 1),
              key=lambda s: float((m[s:s + len(probe)] == probe).mean()))
    head = m[:off][:200]
    q = L.unigram()
    mirror = L.score((28 - head) % 29, q)
    straight = L.score(head, q)
    cscore = L.score(corpus, q)
    ok = (mirror >= MIRROR_MIN) and (straight <= STRAIGHT_MAX) and (cscore <= CORPUS_MAX)
    print("positive control: mirror %+.3f (>= %.2f), straight %+.3f (<= %.2f), corpus %+.3f (<= %.2f)"
          % (mirror, MIRROR_MIN, straight, STRAIGHT_MAX, cscore, CORPUS_MAX))
    if not ok:
        print("FAIL: the instrument no longer separates the known-plaintext page from noise, so no negative in the ledger can be trusted until this is fixed")
        return 1
    print("PASS: the same instrument reads a real plaintext page and calls the corpus noise")
    return 0


if __name__ == "__main__":
    sys.exit(main())
