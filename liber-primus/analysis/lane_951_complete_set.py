"""Lane 951 - the complete set is 75 pages, 17 of them were never read, and they are the master's prefix.

Every lane so far read the 58 pages of `2014onion7`.  The same archive also
carries `liber primus images full` with **75** files, `00.jpg` to `74.jpg`, and
the identity `full/17.jpg == onion7/0.jpg` (same byte size, and the file sizes
agree page for page) says the 58 pages are pages 17-74 of that set.  So 17 pages,
`00.jpg` to `16.jpg`, have never been read by this project - and `K-EXT-52`
examined their JPEG headers without ever looking at what is printed on them.

This lane reads them with the instrument of lanes 947-950 and reports what they
carry.  The answer changes what the master's 2 797-rune prefix is:

    page 05   191 glyphs, mean best IoU 0.636   -> English written in runes
              "SOME WISDOM THE PRIMES ARE SACRED THE TOTIENT FUNCTION IS
               SACRED ALL THINGS SHOULD BE ENCRYPTED KNOW THIS"
              found in the master at offset 699, 81 of 81 read runes, 100 per cent
    page 14   190 glyphs, mean best IoU 0.802   -> not English; found at 2446, 99 per cent
    page 15    98 glyphs, mean best IoU 0.831   -> repeated matter; found at 2615
    page 16   124 glyphs, mean best IoU 0.470   -> English written in runes; found at 2772, 96 per cent

All four sit *inside* the 2 797-rune prefix that `K-COR-96` reported as "not
solved-page text" and left unidentified.  So the prefix is the book's front
matter, it is carried by pages that were never read, and it contains both
plaintext and enciphered pages - a 2 797-rune stretch of the book that this
project has never treated as text at all.

    python analysis/lane_951_complete_set.py --dir /path/to/full --onion7 /path/to/onion7
"""

import difflib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lane_948_glyph_classifier as cls
import lane_949_spacing_channel as sp
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_951_complete_set.json")
GOOD_PAGE = 20
READABLE = 0.75      # per-glyph IoU at which a glyph is trusted enough to be quoted


def build_prototypes(onion7):
    cw = cls.corpus_pages_words()
    clen = [sum(len(w) for w in p) for p in cw]
    raw = {}
    for f in sorted(os.listdir(onion7)):
        if not f.lower().endswith(".jpg"):
            continue
        pno = int(os.path.splitext(f)[0])
        if pno >= len(clen):
            continue
        raw[pno] = sp.page_glyphs(os.path.join(onion7, f))
    training = []
    for pno, w in raw.items():
        n = sum(len(x) for x in w)
        if not (100 <= n and abs(n - clen[pno]) <= GOOD_PAGE):
            continue
        cwl = [len(x) for x in cw[pno]]
        rl = [len(x) for x in w]
        for ci, ri in cls.align_words(cwl, rl):
            if cwl[ci] != rl[ri]:
                continue
            for rune, gl in zip(cw[pno][ci], w[ri]):
                training.append((rune, gl))
    acc = {r: [] for r in range(cc.N)}
    for rune, gl in training:
        acc[rune].append(cls.norm(gl["bm"]))
    return {r: (np.mean(np.stack(v), axis=0) >= 0.4).astype(np.float32)
            for r, v in acc.items() if len(v) >= 8}


def main(argv):
    d = o7 = None
    for k, a in enumerate(argv):
        if a == "--dir":
            d = argv[k + 1]
        if a == "--onion7":
            o7 = argv[k + 1]
    if d is None or o7 is None:
        print(__doc__)
        return 2

    prot = build_prototypes(o7)
    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    master_txt = open(os.path.join(os.environ.get("TEMP", "/tmp"), "lp_master_15933.txt"),
                      encoding="utf-8").read()
    master = np.array([cc.IDX[c] for c in master_txt if c in cc.IDX], dtype=np.int64)
    o = corpus[:400]
    off = max(range(0, len(master) - len(o) + 1), key=lambda s: float((master[s:s + len(o)] == o).mean()))
    master_str = "".join(cc.RUNES[i] for i in master)

    rows = []
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith(".jpg"):
            continue
        words = sp.page_glyphs(os.path.join(d, f))
        ids, conf = [], []
        for word in words:
            for gl in word:
                a = cls.norm(gl["bm"])
                best, arg = -1.0, None
                for r, p in prot.items():
                    inter = float(np.sum(a * p))
                    union = float(np.sum(a) + np.sum(p) - inter)
                    v = inter / union if union else 0.0
                    if v > best:
                        best, arg = v, r
                ids.append(arg)
                conf.append(best)
        conf = np.asarray(conf) if conf else np.zeros(1)
        read = [cc.RUNES[i] for i, v in zip(ids, conf) if v >= READABLE]
        text = "".join(read)
        entry = {"image": f, "glyphs": len(ids), "words": len(words),
                 "mean_confidence": round(float(conf.mean()), 3),
                 "glyphs_readable": int((conf >= READABLE).sum()),
                 "sample": text[:80]}
        if len(text) >= 25:
            sm = difflib.SequenceMatcher(None, text, master_str, autojunk=False)
            m = sm.find_longest_match(0, len(text), 0, len(master_str))
            entry["master"] = {"matched": int(m.size), "of": len(text),
                               "offset": int(m.b), "fraction": round(m.size / len(text), 3),
                               "region": ("prefix" if m.b < off else
                                          "corpus" if m.b < off + len(corpus) else "suffix")}
        else:
            entry["master"] = None
        rows.append(entry)

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"lane": "951", "corpus_offset": int(off), "master_runes": int(len(master)),
                   "pages": rows}, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    print("complete set: %d pages; master %d runes with the corpus at %d, so the prefix is %d" % (
        len(rows), len(master), off, off))
    hit = [r for r in rows if r["master"] and r["master"]["fraction"] >= 0.5]
    print("pages that read as text at IoU %.2f: %d" % (READABLE, sum(1 for r in rows if r["glyphs_readable"] >= 25)))
    for r in hit:
        print("  %-7s %4d glyphs, conf %.3f, %3d read: %3d of %3d runes in the master at %5d (%s)" % (
            r["image"], r["glyphs"], r["mean_confidence"], r["glyphs_readable"],
            r["master"]["matched"], r["master"]["of"], r["master"]["offset"], r["master"]["region"]))
        print("          %s" % r["sample"])
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
