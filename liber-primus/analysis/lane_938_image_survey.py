"""Lane 938 - a survey of every public page image we can reach, by quantisation table.

Lane 937 showed that the onion originals, one archive's page images and its "enhanced" images all carry the same custom luma table, so there is one
render lineage behind them. The question this lane answers is the wider one: over *all* the archives we can query, does any page image carry a table
that is not the 2014 render's? A different table would mean a different encoder, hence possibly a different capture - the only thing that could give a
second view of a glyph.

Three measurements, each cheap:

1. **The table map.** Every JPEG under `scream314/cicada3301:assets/2014/liber-primus-complete/` - 76 files - read at its marker block and bucketed
   by luma table hash.
2. **What the exceptions are.** A table that matches an IJG quality scaling is a re-encode by a standard tool; the reference table does not match
   any of the hundred scalings, which is what makes it a fingerprint.
3. **Whether two archives hold the same file.** Three pages of the second hidden service in the signed message (`ky2khlqdf7qdznac.onion`) are
   hashed and compared with the first onion's copies; and two pairs of same-named pages from different archives are compared pixel by pixel, since
   page numbering is known to differ between archives and must not be assumed.

    python analysis/lane_938_image_survey.py            # table map + hashes + pixel pairs, cached
    python analysis/lane_938_image_survey.py --refresh  # ignore the cache
"""
import hashlib
import io
import json
import os
import struct
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.join(HERE, "external")
OUT = os.path.join(HERE, "lane_938_image_survey.json")
CACHE = os.path.join(EXT, "archive_survey_cache.json")
REFERENCE = "ab45b515fbe9"

IJG_L = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62,
         18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99]
IJG_C = [17, 18, 24, 47, 99, 99, 99, 99, 18, 21, 26, 66, 99, 99, 99, 99, 24, 26, 56, 99, 99, 99, 99, 99, 47, 66, 99, 99, 99, 99, 99, 99] + [99] * 32

REPOS = {
    "scream": "scream314/cicada3301",
    "kris": "krisyotam/cicada3301",
}


def token():
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    return t


def tree(repo):
    url = "https://api.github.com/repos/%s/git/trees/HEAD?recursive=1" % repo
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if token():
        req.add_header("Authorization", "Bearer %s" % token())
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))["tree"]


def head(url, n=8192):
    req = urllib.request.Request(url, headers={"Range": "bytes=0-%d" % (n - 1)})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def whole(url):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def scaled(base, q):
    q = max(1, min(100, q))
    s = 5000 // q if q < 50 else 200 - 2 * q
    return [max(1, min(255, (b * s + 50) // 100)) for b in base]


def tables(b):
    """{table id: values} and the marker fingerprints of one JPEG header block."""
    i, out, icc, geom = 2, {}, None, None
    while i < len(b) - 4 and b[i] == 0xFF:
        m = b[i + 1]
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", b[i + 2:i + 4])[0]
        if i + 2 + length > len(b):
            break
        pl = b[i + 4:i + 2 + length]
        if m == 0xDB:
            out[str(pl[0])] = list(pl[1:65])
        elif m == 0xE2:
            icc = hashlib.sha256(pl).hexdigest()[:12]
        elif m == 0xC0:
            h, w = struct.unpack(">HH", pl[1:5])
            geom = [w, h]
        elif m == 0xDA:
            break
        i += 2 + length
    return out, icc, geom


def luma_hash(tabs):
    if "0" not in tabs:
        return None
    return hashlib.sha256(bytes(tabs["0"])).hexdigest()[:12]


def ijg_match(tab, base):
    return [q for q in range(1, 101) if scaled(base, q) == tab]


def main():
    refresh = "--refresh" in sys.argv
    if os.path.exists(CACHE) and not refresh:
        cache = json.load(io.open(CACHE, encoding="utf-8"))
    else:
        cache = {}

    # 1. the table map over the complete set
    if "map" not in cache:
        t = tree(REPOS["scream"])
        files = [x["path"] for x in t if x["type"] == "blob"
                 and x["path"].startswith("assets/2014/liber-primus-complete/")
                 and x["path"].lower().endswith((".jpg", ".jpeg"))]
        rows = []
        for p in sorted(files):
            url = "https://raw.githubusercontent.com/%s/HEAD/%s" % (REPOS["scream"], urllib.request.quote(p))
            try:
                tabs, icc, geom = tables(head(url))
            except Exception as exc:  # noqa: BLE001
                rows.append({"path": p, "error": str(exc)})
                continue
            rows.append({"path": p, "name": os.path.basename(p), "luma": luma_hash(tabs), "geom": geom, "icc": bool(icc),
                         "luma_values": tabs.get("0"), "chroma_values": tabs.get("1")})
        cache["map"] = rows
        print("table map: %d files" % len(rows))

    # 2. what the exceptions are: IJG match for each distinct table
    distinct = {}
    for r in cache["map"]:
        if r.get("luma"):
            distinct.setdefault(r["luma"], {"files": [], "values": r.get("luma_values")})
            distinct[r["luma"]]["files"].append(r["name"])
    for h, d in distinct.items():
        d["ijg_quality_match"] = ijg_match(d["values"], IJG_L) if d["values"] else []
    cache["tables"] = distinct

    # 3. second hidden service vs first: byte identity, and same-named pages across archives
    if "identity" not in cache:
        first = ("https://raw.githubusercontent.com/krisyotam/cicada3301/HEAD/archives/cijhho/2014/Liber%20Primus/"
                 "A%20drop%20box%20of%20all%20unmodified%20files/2014onion7/{n}.jpg")
        second = "https://raw.githubusercontent.com/scream314/cicada3301/HEAD/assets/2014/stage11/ky2khlqdf7qdznac.onion/{n}.jpg"
        ident = []
        for n in (0, 1, 2):
            a = hashlib.sha256(whole(first.replace("{n}", str(n)))).hexdigest()[:16]
            b = hashlib.sha256(whole(second.replace("{n}", str(n)))).hexdigest()[:16]
            ident.append({"page": n, "onion7": a, "second_onion": b, "identical": a == b})
        cache["identity"] = ident
        print("identity: %s" % ident)

    if "pixels" not in cache:
        from PIL import Image
        import numpy as np

        def load(url):
            return np.asarray(Image.open(io.BytesIO(whole(url))).convert("L"), dtype=np.float32)

        pairs = []
        a = load("https://raw.githubusercontent.com/krisyotam/cicada3301/HEAD/archives/cijhho/2014/Liber%20Primus/"
                 "A%20drop%20box%20of%20all%20unmodified%20files/2014onion7/0.jpg")
        b = load("https://raw.githubusercontent.com/scream314/cicada3301/HEAD/assets/2014/liber-primus-complete/00.jpg")
        a3 = load("https://raw.githubusercontent.com/krisyotam/cicada3301/HEAD/archives/cijhho/2014/Liber%20Primus/"
                  "A%20drop%20box%20of%20all%20unmodified%20files/2014onion7/3.jpg")
        b3 = load("https://raw.githubusercontent.com/scream314/cicada3301/HEAD/assets/2014/liber-primus-complete/03.jpg")
        for name, x, y in (("0 vs 00", a, b), ("3 vs 03", a3, b3)):
            ia, ib = x < 128, y < 128
            pairs.append({"pair": name, "shape": list(x.shape),
                          "correlation": round(float(np.corrcoef(x.ravel(), y.ravel())[0, 1]), 6),
                          "ink_iou": round(float((ia & ib).sum() / max(int((ia | ib).sum()), 1)), 5),
                          "ink_fraction_first": round(float(ia.mean()), 4), "ink_fraction_second": round(float(ib.mean()), 4)})
        cache["pixels"] = pairs
        print("pixels: %s" % pairs)

    json.dump(cache, io.open(CACHE, "w", encoding="utf-8"), indent=1)
    res = {"reference_luma": REFERENCE,
           "table_map": {h: {"files": d["files"], "count": len(d["files"]), "ijg_quality_match": d["ijg_quality_match"],
                             "luma_head": (d["values"] or [])[:8]} for h, d in cache["tables"].items()},
           "identity": cache["identity"], "pixels": cache["pixels"],
           "complete_set_size": len(cache["map"])}
    json.dump(res, open(OUT, "w"), indent=1)

    print("== reference table %s: %s" % (REFERENCE, res["table_map"].get(REFERENCE, {}).get("count")))
    for h, d in sorted(res["table_map"].items(), key=lambda kv: -kv[1]["count"]):
        print("   %s  %2d files  IJG %s  head %s  %s"
              % (h, d["count"], d["ijg_quality_match"] or "none", d["luma_head"], d["files"][:6]))
    print("identity:", res["identity"])
    print("pixels:", res["pixels"])


if __name__ == "__main__":
    main()
