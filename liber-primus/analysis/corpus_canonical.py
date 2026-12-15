"""The corpus, as one function with an assertion: 12 956 runes, 86 doublets, or it refuses to load.

The audit's first finding was that five different texts were called "the corpus" by different lanes, and that the loaders used by the
key screens were reading solved plaintext. The remedy that makes the class of error impossible rather than unlikely is a loader that
checks what it loaded: this one raises unless it gets the canonical length and doublet count, so a contaminated stream cannot be
screened silently, and it names the page list it uses instead of a set of page numbers to subtract.

The canonical text is `data/krisyotam_runes.txt` read page by page and truncated at 12 956 runes - which is exactly `rtkd_master`
pages 16 to 72, verified rune for rune in `lane_838b`. The truncation is **page-aligned**: 12 956 is the sum of the first 55 page
lengths of the file to the rune (`K-COR-89`, `lane_865`), so no page is cut in half. An earlier version of this docstring said the last
page was cut, which would have made a per-page statistic treat 66 runes as partial; a fifth external audit noticed it.

    from corpus_canonical import load
    runes, pages = load()          # raises if the transcription is not the one the ledger describes
"""
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
IDX = {r: i for i, r in enumerate(RUNES)}
N = 29
CANON_RUNES = 12956
CANON_DOUBLETS = 86


def pages():
    """The canonical pages as lists of rune indices, stopping before a page would pass the canonical length."""
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    out, total = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in IDX:
                cur.append(IDX[ch])
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
        flat = [x for w in words for x in w]
        if total + len(flat) > CANON_RUNES:
            break
        out.append(flat)
        total += len(flat)
    return out


def load(strict=True):
    """(runes, pages). Raises unless the text is the one the ledger's counts are stated for."""
    pg = pages()
    runes = [x for p in pg for x in p]
    if strict:
        a = np.asarray(runes, dtype=np.int64)
        doublets = int((a[1:] == a[:-1]).sum())
        if len(runes) != CANON_RUNES or doublets != CANON_DOUBLETS:
            raise SystemExit(
                "corpus is not canonical: %d runes and %d doublets, expected %d and %d. If the transcription changed, every "
                "count in the ledger has to be restated before anything is measured on it."
                % (len(runes), doublets, CANON_RUNES, CANON_DOUBLETS))
    return runes, pg


def selftest():
    runes, pg = load()
    print("canonical: %d runes in %d pages, %d doublets" % (len(runes), len(pg), CANON_DOUBLETS))


if __name__ == "__main__":
    selftest()
