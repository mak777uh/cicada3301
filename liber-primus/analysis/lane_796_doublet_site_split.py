"""Where a repeat can actually happen: inside a word, or across the space between two words.

The corpus's doublet count is quoted as 86 in 12 901 adjacencies, and every mechanism this project has excluded or admitted was judged on
that one number. But a written stream has two kinds of adjacency, and they are not the same event: a pair inside a word, and the pair that
spans a word break. Under any uniform-key cipher both carry probability 1/29, so the split changes nothing - unless the deficit is not
uniform across the two, in which case the number 86 has been averaging two different things and a mechanism has to explain the pattern
rather than the mean.

That is what this lane measures, and it costs nothing: count both kinds of site separately, compare each with 1/29 on its own pair count,
and report the two z scores side by side. If they agree, the deficit is a property of the stream and every argument above it stands. If
they disagree, the deficit is a property of the *word*, and the surviving set of mechanisms is smaller and different.
"""
import json
import math
import os

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_pages():
    """The 55 unsolved pages as word lists, stopping exactly at 12 956 runes: the loader the ledger's counts use."""
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        L = sum(len(w) for w in words)
        if tot + L > UNSOLVED_RUNES:
            break
        pages.append(words)
        tot += L
    return pages, tot


def count(pages):
    """Hits and pairs per kind of site. A site inside a word is an i>0 pair of that word; a site at a word break is the pair between
    the last rune of one word and the first of the next. Page breaks are excluded from both, as the ledger's 12 901 does."""
    hits = {"within_word": 0, "word_break": 0}
    pairs = {"within_word": 0, "word_break": 0}
    per_page = []
    for words in pages:
        flat = []
        page_hits = {"within_word": 0, "word_break": 0}
        for w in words:
            for i, ch in enumerate(w):
                if flat:
                    kind = "within_word" if i > 0 else "word_break"
                    pairs[kind] += 1
                    if ch == flat[-1]:
                        hits[kind] += 1
                        page_hits[kind] += 1
                flat.append(ch)
        per_page.append(page_hits)
    return hits, pairs, per_page


def main():
    pages, tot = load_pages()
    hits, pairs, per_page = count(pages)
    out = {"pages": len(pages), "runes": tot, "words": sum(len(p) for p in pages), "page_breaks": len(pages) - 1}
    stats = {}
    for kind in ("within_word", "word_break"):
        p, h = pairs[kind], hits[kind]
        exp = p / N
        var = p * (1.0 / N) * (1 - 1.0 / N)
        stats[kind] = {"pairs": p, "hits": h, "rate": round(h / p, 6), "uniform_rate": round(1.0 / N, 6),
                       "expected_hits": round(exp, 1), "z": round((h - exp) / math.sqrt(var), 2),
                       "deficit_factor": round((exp / h), 2) if h else None}
    allp = pairs["within_word"] + pairs["word_break"]
    allh = hits["within_word"] + hits["word_break"]
    out["sites"] = stats
    out["total"] = {"hits": allh, "pairs": allp, "rate": round(allh / allp, 6),
                    "z_vs_uniform": round((allh - allp / N) / math.sqrt(allp * (1 / N) * (1 - 1 / N)), 2)}
    dz = abs(stats["within_word"]["z"] - stats["word_break"]["z"])
    # The two z scores share the same 1/29 baseline, so their difference is not a test. The test is a two-proportion comparison,
    # which is what decides whether the split has to be explained at all.
    h1, n1 = hits["within_word"], pairs["within_word"]
    h2, n2 = hits["word_break"], pairs["word_break"]
    p1, p2 = h1 / n1, h2 / n2
    pp = (h1 + h2) / (n1 + n2)
    se = math.sqrt(pp * (1 - pp) * (1.0 / n1 + 1.0 / n2)) if pp not in (0.0, 1.0) else 0.0
    z_split = (p1 - p2) / se if se else 0.0
    out["verdict"] = {
        "naive_z_gap_is_not_a_test": round(dz, 2),
        "two_proportion_z": round(z_split, 2),
        "statement": ("the deficit is a property of the stream: both kinds of site are suppressed alike, and the two proportions do not "
                      "differ beyond noise" if abs(z_split) < 2.0 else
                      "the deficit is NOT uniform across the two kinds of site, so a mechanism has to see word structure"),
    }
    open(os.path.join(HERE, "lane_796_doublet_site_split.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
