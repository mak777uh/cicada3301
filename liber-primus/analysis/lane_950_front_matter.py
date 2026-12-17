"""Lane 950 - what the 31 non-body pages say, and whether the master's 2 797-rune prefix is among them.

The master transcription is 15 933 runes and the unsolved corpus is its middle:
2 797 runes sit before it and 180 after, and `K-COR-96` established that those
flanking runes are *not* the solved pages' text (30-gram agreement 0.047 and
0.000).  So 2 977 runes of the book have been carried in every ledger record as
"the master" without anyone saying what they are, and the render set contains 31
pages of front matter, figures and chapter openers carrying 1 398 runes that no
lane has read.

Now that lane 948 can read a page glyph by glyph, both questions can be asked at
once: transcribe those pages, and look for their text inside the master's prefix
and suffix.  If the front matter is the prefix, the flanking runes are the book's
own chapter headings and the master is the whole book paginated differently; if
it is not, the flanking runes are something else and the render set does not
contain them.

    python analysis/lane_950_front_matter.py --dir /path/to/jpg
"""

import difflib
import hashlib
import json
import os
import sys
import tempfile
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lane_948_glyph_classifier as cls
import lane_949_spacing_channel as spacing
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_950_front_matter.json")
GOOD_PAGE = 20
WINDOW = 12


MASTER_URL = ("https://raw.githubusercontent.com/rtkd/iddqd/"
              "f2267b0c2f1e1d2662806b90b9c3a2953b3a7023/"
              "liber-primus__transcription--master/liber-primus__transcription--master.txt")


def master_runes():
    """The 15 933-rune master, fetched once and cached; the repository copy is the corpus plus its 180-rune tail."""
    cache = os.path.join(tempfile.gettempdir(), "lp_master_15933.txt")
    if os.path.exists(cache):
        txt = open(cache, encoding="utf-8").read()
    else:
        req = urllib.request.Request(MASTER_URL, headers={"User-Agent": "lane-950"})
        with urllib.request.urlopen(req, timeout=90) as r:
            raw = r.read()
        txt = raw.decode("utf-8", "replace")
        open(cache, "w", encoding="utf-8").write(txt)
    flat = [cc.IDX[c] for c in txt if c in cc.IDX]
    # the canonical pages are the middle; find their offset in the flat master
    runes, _ = cc.load()
    o = np.asarray(runes[:400], dtype=np.int64)
    a = np.asarray(flat, dtype=np.int64)
    best = (None, -1.0)
    for s in range(0, len(a) - len(o) + 1):
        v = float((a[s:s + len(o)] == o).mean())
        if v > best[1]:
            best = (s, v)
    return a, best[0]


def main(argv):
    d = None
    for k, a in enumerate(argv):
        if a == "--dir":
            d = argv[k + 1]
    if d is None:
        print(__doc__)
        return 2

    files = sorted((f for f in os.listdir(d) if f.lower().endswith(".jpg")),
                   key=lambda f: int(os.path.splitext(f)[0]))
    cw = cls.corpus_pages_words()
    clen = [sum(len(w) for w in pg) for pg in cw]

    raw = {}
    for f in files:
        pno = int(os.path.splitext(f)[0])
        if pno >= len(clen):
            continue
        w = spacing.page_glyphs(os.path.join(d, f))
        raw[pno] = w

    training = []
    for pno, w in raw.items():
        if not (100 <= sum(len(x) for x in w) and abs(sum(len(x) for x in w) - clen[pno]) <= GOOD_PAGE):
            continue
        cwl = [len(x) for x in cw[pno]]
        rl = [len(x) for x in w]
        for ci, ri in cls.align_words(cwl, rl):
            if cwl[ci] != rl[ri]:
                continue
            for rune, gl in zip(cw[pno][ci], w[ri]):
                training.append((rune, gl, pno))

    acc = {r: [] for r in range(cc.N)}
    for rune, gl, _ in training:
        acc[rune].append(cls.norm(gl["bm"]))
    prot = {r: (np.mean(np.stack(v), axis=0) >= 0.4).astype(np.float32)
            for r, v in acc.items() if len(v) >= 8}

    def classify(bm):
        a = cls.norm(bm)
        best, arg = -1.0, None
        for r, p in prot.items():
            inter = float(np.sum(a * p))
            union = float(np.sum(a) + np.sum(p) - inter)
            v = inter / union if union else 0.0
            if v > best:
                best, arg = v, r
        return arg, best

    master, off = master_runes()
    prefix = master[:off]
    suffix = master[off + cc.CANON_RUNES:]
    print("master %d runes; corpus at offset %d; prefix %d, suffix %d" % (
        len(master), off, len(prefix), len(suffix)))

    rows = []
    for pno in sorted(raw):
        w = raw[pno]
        n = sum(len(x) for x in w)
        if n >= 100:
            continue
        scored = [[classify(gl["bm"]) for gl in word] for word in w]
        words = [[i for i, _v in word] for word in scored]
        conf = [v for word in scored for _i, v in word]
        ids = [i for word in words for i in word if i is not None]
        text = "".join(cc.RUNES[i] for i in ids)
        entry = {"page": pno, "runes": len(ids), "words": len(words),
                 "confidence": round(float(np.mean(conf)), 3) if conf else None,
                 "first_words": ["".join(cc.RUNES[i] for i in word) for word in words[:6]]}
        # where does this page's text live, if anywhere?
        best = (0.0, None, None)
        for name, region in (("prefix", prefix), ("corpus", master[off:off + cc.CANON_RUNES]),
                             ("suffix", suffix), ("master_other", None)):
            if region is None:
                continue
            seq = [cc.RUNES[i] for i in region]
            probe = text[:60] if len(text) >= 60 else text
            if len(probe) < 20:
                continue
            sm = difflib.SequenceMatcher(None, probe, "".join(seq), autojunk=False)
            m = sm.find_longest_match(0, len(probe), 0, len(seq))
            frac = m.size / max(1, len(probe))
            if frac > best[0]:
                best = (frac, name, int(m.b))
        entry["best_match"] = {"fraction_of_page_found": round(best[0], 3),
                               "region": best[1], "position": best[2]}
        rows.append(entry)

    texty = [r for r in rows if (r["confidence"] or 0) >= 0.80]
    print("  pages whose glyphs read as runes at IoU 0.80 or better: %d of %d" % (len(texty), len(rows)))
    for r in rows:
        print("    page %2d %4d runes confidence %.3f" % (r["page"], r["runes"], r["confidence"] or 0))
    rows_text = texty
    found = [r for r in rows_text if r["best_match"]["fraction_of_page_found"] >= 0.8]
    partial = [r for r in rows_text if 0.3 <= r["best_match"]["fraction_of_page_found"] < 0.8]
    print("non-body pages read: %d, total runes %d" % (len(rows), sum(r["runes"] for r in rows)))
    print("  pages found in the master at 80 per cent or better: %d" % len(found))
    for r in found[:14]:
        print("    page %2d  %3d runes  %s at %s" % (r["page"], r["runes"],
                                                     r["best_match"]["region"], r["best_match"]["position"]))
    print("  pages found partially (30-80 per cent): %d" % len(partial))
    for r in partial[:8]:
        print("    page %2d  %3d runes  %s %.2f" % (r["page"], r["runes"], r["best_match"]["region"],
                                                    r["best_match"]["fraction_of_page_found"]))
    print("  sample text: %s" % [(r["page"], r["first_words"][:3]) for r in rows[:6]])

    res = {"lane": "950", "master_runes": len(master), "corpus_offset": int(off),
           "prefix": len(prefix), "suffix": len(suffix), "pages": rows,
           "found_80": len(found), "found_partial": len(partial),
           "pages_reading_as_runes": len(texty)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
