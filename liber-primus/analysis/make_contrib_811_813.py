"""Build the contribution copies of lanes 811 and 813, wired to the public tree's own paths.

The originals live in this tree with our internal layout: `lane_811` imports `lane_277_master_gpos`, which reads `data/sources/rtkd_master.txt` and
reconstructs a **13 875-rune** block, while the pinned canonical block is 12 956 runes. Anyone re-running in the public tree would get a different
object and could not reproduce the numbers. These copies take the corpus and the English model as paths with the public tree's defaults, print the
SHA-256 of the indices they loaded, and check it against the pin.
"""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "contrib_811_813")
os.makedirs(OUT, exist_ok=True)

LOADER = '''def load_corpus(path, expect_sha="023312066df471005264b9cbe7997cb77d2a9a6a2dc9b3316d22674023af1585"):
    """The pinned unsolved block: runes in Gematria order, `%` between pages, cut at LEN.

    The public tree carries the same file at `liber-primus/data/krisyotam_runes.txt`. The SHA-256 of the comma-joined indices is printed and compared
    with the pin, so a reader can tell immediately whether they loaded the object these numbers describe.
    """
    import hashlib
    raw = open(path, encoding="utf-8").read()
    out = []
    for ch in raw:
        if len(out) >= LEN:
            break
        if ch in IDX:
            out.append(IDX[ch])
    sha = hashlib.sha256(",".join(str(x) for x in out).encode()).hexdigest()
    print("corpus %s: %d runes, sha256(comma-joined indices) = %s%s"
          % (path, len(out), sha, "" if sha == expect_sha else "  [DOES NOT MATCH THE PIN %s]" % expect_sha))
    return out
'''

src = io.open(os.path.join(HERE, "lane_811_repaired_periods.py"), encoding="utf-8").read()

# 1. English model: a path with the public tree's default, not our internal data dir
src = src.replace(
    'KJV = os.path.join(ROOT, "data", "kjv.txt")',
    'ENGLISH_CANDIDATES = [\n'
    '    os.path.join(ROOT, "analysis", "bookcipher", "books", "kjv.txt"),   # the public tree\n'
    '    os.path.join(ROOT, "data", "kjv.txt"),                              # this tree\n'
    ']\n'
    'KJV = next((p for p in ENGLISH_CANDIDATES if os.path.exists(p)), ENGLISH_CANDIDATES[0])')

# 2. the corpus loader: a path argument and a pin check, instead of our master-lineage parser
src = re.sub(r"def load_corpus\(\):.*?return out\n", LOADER, src, flags=re.S)
src = src.replace("    corpus = load_corpus()", "    corpus = load_corpus(a.corpus)")
src = src.replace(
    '    ap.add_argument("--max-period", type=int, default=4)',
    '    ap.add_argument("--corpus", default=os.path.join(ROOT, "data", "krisyotam_runes.txt"),\n'
    '                    help="rune transcription with %% between pages; the public tree carries it at liber-primus/data/krisyotam_runes.txt")\n'
    '    ap.add_argument("--max-period", type=int, default=5)')

io.open(os.path.join(OUT, "lane_811_repaired_periods.py"), "w", encoding="utf-8", newline="\n").write(src)

src13 = io.open(os.path.join(HERE, "lane_813_ioc_blind.py"), encoding="utf-8").read()
src13 = src13.replace(
    'KJV = os.path.join(ROOT, "data", "kjv.txt")',
    'ENGLISH_CANDIDATES = [\n'
    '    os.path.join(ROOT, "analysis", "bookcipher", "books", "kjv.txt"),   # the public tree\n'
    '    os.path.join(ROOT, "data", "kjv.txt"),                              # this tree\n'
    ']\n'
    'KJV = next((p for p in ENGLISH_CANDIDATES if os.path.exists(p)), ENGLISH_CANDIDATES[0])')
src13 = src13.replace('"lane_813_ioc_blind.json"', '"lane_813_ioc_blind.json"')
io.open(os.path.join(OUT, "lane_813_ioc_blind.py"), "w", encoding="utf-8", newline="\n").write(src13)

print("wrote", OUT)
