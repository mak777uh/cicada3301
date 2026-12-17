"""Lane 973 - the drop is not one encoder path, and the split does not follow content.

Lane 972 measured that the chroma components are empty on some pages and not on
others, and left it as a lead rather than a conclusion. This lane asks the two
questions that decide what the split is: which quantisation table each file carries,
and whether the split follows page type.

    python analysis/lane_973_provenance_split.py
"""
import sys, json, collections, hashlib
sys.path.insert(0, "analysis")
import numpy as np
import jpeglib
import lane_971_dct_coefficients as L

lay = json.load(open("analysis/lane_967_layout_channel.json", encoding="utf-8"))
lines = {r["page"].replace(chr(92), "/"): r["lines"] for r in lay["pages"]}
rows = []
for key, path in L.page_files():
    d = jpeglib.read_dct(path)
    qt = hashlib.sha256(np.asarray(d.qt).tobytes()).hexdigest()[:8]
    nz = (lambda c: 0 if c is None else int((c[:, :, 1:] != 0).sum()))
    k = key.replace(chr(92), "/")
    rows.append((k, qt, nz(d.Cb) + nz(d.Cr), lines.get(k, 0)))
agg = collections.defaultdict(list)
for k, q, c, ln in rows:
    agg[q].append((k, ln, c))
print("table class -> pages, median lines, chroma-empty share")
for q, p in sorted(agg.items(), key=lambda t: -len(t[1])):
    ls = sorted(x[1] for x in p)
    med = ls[len(ls) // 2]
    empt = sum(1 for _, _, c in p if c == 0)
    print("  %s: %2d pages, median lines %4d, max %4d, chroma-empty %d/%d"
          % (q, len(p), med, max(ls), empt, len(p)))
print()
print("text pages (>=6 lines) by class:", dict(collections.Counter(q for k, q, c, ln in rows if ln >= 6)))
print("non-text pages by class:      ", dict(collections.Counter(q for k, q, c, ln in rows if ln < 6)))
