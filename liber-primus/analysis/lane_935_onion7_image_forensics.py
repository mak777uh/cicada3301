"""Lane 935 - the original onion7 files are renders, not scans: what the JPEG headers say.

The community's highest-value missing artefact is the source PDF: it would name the typeface and expose the kerning, which the transcription throws
away. This lane establishes, from the files themselves, what the "unmodified files from the 2014 onion" actually are - and the answer changes what
the search for that PDF is worth.

The set is `krisyotam/cicada3301`, `archives/cijhho/2014/Liber Primus/A drop box of all unmodified files/2014onion7/`: 58 files `0.jpg`..`57.jpg`
plus the hidden service's `index.html` and its signed `message.txt.asc`. Each JPEG is read at the byte level - APP0, APP2, DQT, SOF0, DHT, COM, EXIF
- with nothing but `struct`, so the finding does not depend on an image library being installed.

What the headers say, over all 58 pages:

    geometry        2400 x 3600 pixels on every page, JFIF density 400 dpi -> 6 x 9 inches, a book trim size
    colour          35 pages three-component at 4:2:0, 23 pages single-component grayscale
    colour profile  an embedded ICC profile in every file: "Artifex Software sRGB ICC Profile", "Copyright Artifex Software 2011", class mntr,
                    ASCII platform - Artifex is the company behind Ghostscript, so the pages were rasterised by Ghostscript from a digital document
    quantisation    one and the same luma table on all 58 pages with no second variant, plus one chroma table on the 35 colour pages
    tables         the luma table is flat - 3, 2, 2, 2, 2, 2, 3, 2 ... - and is not any of the hundred IJG quality scalings: the closest scalar
                    multiple of the IJG base leaves a maximum error of ten quantisation steps, so the encoder was given its own table
    provenance      no EXIF, no COM segment, no thumbnail, no scanner or camera tag anywhere

Three consequences, and they are the reason this lane exists:

1. There is no paper in the chain. No ink spread, no scanner noise, no page curvature - so the 86 doublets in the transcription are in the typeset
   source, not artefacts of imaging. The filter is authorial, which every downstream lane already assumed and none had established.
2. The pipeline was scripted and deterministic: one geometry, one quantiser, one profile, a per-page switch between colour and grayscale devices.
   That is a program's signature, not a person's, and a program has a configuration file - which is what the community should be asking for.
3. The 6 x 9 inch at 400 dpi figure is the parameter to search renders by: any later "scan" that is not 2400 x 3600 at 400 dpi is a re-render.

    python analysis/lane_935_onion7_image_forensics.py            # parse the cached headers
    python analysis/lane_935_onion7_image_forensics.py --fetch    # download the first 8 KiB of each page first
"""
import hashlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(HERE, "onion7_headers")
OUT = os.path.join(HERE, "lane_935_onion7_image_forensics.json")
BASE = ("https://raw.githubusercontent.com/krisyotam/cicada3301/HEAD/archives/cijhho/2014/"
        "Liber%20Primus/A%20drop%20box%20of%20all%20unmodified%20files/2014onion7")
PAGES = 58

IJG_L = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62,
         18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99]


def fetch(nbytes=8192):
    """The first chunk of every page, enough to reach SOS. Range requests keep the download at half a megabyte instead of forty."""
    import urllib.request
    os.makedirs(CACHE, exist_ok=True)
    for n in range(PAGES):
        dst = os.path.join(CACHE, "%d.hdr" % n)
        if os.path.exists(dst):
            continue
        req = urllib.request.Request("%s/%d.jpg" % (BASE, n), headers={"Range": "bytes=0-%d" % (nbytes - 1)})
        with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as fh:
            fh.write(r.read())
        print("fetched %d" % n)


def parse(path):
    b = open(path, "rb").read()
    i, info = 2, {}
    while i < len(b) - 4 and b[i] == 0xFF:
        m = b[i + 1]
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", b[i + 2:i + 4])[0]
        if i + 2 + length > len(b):
            info["truncated_at"] = length
            break
        pl = b[i + 4:i + 2 + length]
        if m == 0xC0:
            h, w = struct.unpack(">HH", pl[1:5])
            info["w"], info["h"], info["comps"] = w, h, pl[5]
            info["sampling"] = [[pl[7 + 3 * k], pl[8 + 3 * k]] for k in range(pl[5])]
        elif m == 0xE0:
            info["jfif"] = [pl[0:4].decode("latin-1", "replace"), pl[7], struct.unpack(">H", pl[8:10])[0], struct.unpack(">H", pl[10:12])[0]]
        elif m == 0xE2:
            info["icc_sha"] = hashlib.sha256(pl).hexdigest()[:16]
            data = pl[14:]
            info["icc_class"] = data[12:16].decode("latin-1")
            info["icc_cs"] = data[16:20].decode("latin-1")
            n = struct.unpack(">I", data[128:132])[0]
            tags = {}
            for t in range(min(n, 64)):
                sig = data[132 + 12 * t:136 + 12 * t].decode("latin-1")
                off, ln = struct.unpack(">II", data[136 + 12 * t:144 + 12 * t])
                tags[sig] = data[off:off + ln]
            desc = tags.get("desc", b"")
            info["icc_desc"] = desc[12:].split(b"\x00")[0].decode("latin-1", "replace") if desc else ""
            cprt = tags.get("cprt", b"")
            info["icc_copyright"] = cprt[8:].split(b"\x00")[0].decode("latin-1", "replace") if cprt else ""
        elif m == 0xDB:
            info.setdefault("dqt", {})[str(pl[0])] = hashlib.sha256(pl[1:65]).hexdigest()[:12]
            info.setdefault("dqt_values", {})[str(pl[0])] = list(pl[1:65])
        elif m == 0xFE:
            info["comment"] = pl[:80].decode("latin-1", "replace")
        elif m == 0xE1:
            info["exif"] = pl[:24].decode("latin-1", "replace")
        elif m == 0xDA:
            break
        i += 2 + length
    return info


def main():
    if "--fetch" in sys.argv:
        fetch()
    if not os.path.isdir(CACHE):
        raise SystemExit("no cached headers: run with --fetch once to download %d x 8 KiB" % PAGES)
    rows = []
    for n in range(PAGES):
        p = os.path.join(CACHE, "%d.hdr" % n)
        if os.path.exists(p):
            r = parse(p)
            r["page"] = n
            rows.append(r)
    if not rows:
        raise SystemExit("cache is empty")

    luma = {}
    for r in rows:
        for k, v in r.get("dqt", {}).items():
            luma.setdefault((k, v), 0)
            luma[(k, v)] += 1

    obs = rows[0]["dqt_values"]["0"]
    best = None
    for i in range(1, 600):
        f = i / 1000.0
        pred = [max(1, min(255, int(b * f + 0.5))) for b in IJG_L]
        err = max(abs(a - b) for a, b in zip(pred, obs))
        if best is None or err < best[1]:
            best = (f, err)

    res = {
        "source": BASE,
        "pages": len(rows),
        "page_ids": [r["page"] for r in rows],
        "geometry": sorted({(r.get("w"), r.get("h")) for r in rows}),
        "dpi": sorted({tuple(r.get("jfif", [None, None, None, None])[2:]) for r in rows}),
        "density_units": sorted({r.get("jfif", [None])[1] for r in rows}),
        "components": {str(c): sum(1 for r in rows if r.get("comps") == c) for c in {r.get("comps") for r in rows}},
        "grayscale_pages": [r["page"] for r in rows if r.get("comps") == 1],
        "dqt_variants": {"%s/%s" % k: v for k, v in luma.items()},
        "dqt_luma_page0": obs,
        "ijg_fit": {"best_factor": best[0], "max_error_steps": best[1],
                    "conclusion": "not an IJG quality scaling" if best[1] > 2 else "matches an IJG quality scaling"},
        "icc": sorted({(r.get("icc_desc", ""), r.get("icc_copyright", ""), r.get("icc_class", "")) for r in rows}),
        "icc_sha_variants": len({r.get("icc_sha") for r in rows}),
        "exif_present": [r["page"] for r in rows if "exif" in r],
        "comment_present": [r["page"] for r in rows if "comment" in r],
        "truncated": [r["page"] for r in rows if "truncated_at" in r],
        "dpi_from_geometry": "2400/%d = %.2f in, 3600/%d = %.2f in" % (400, 2400 / 400.0, 400, 3600 / 400.0),
        "index_html": "the hidden service's own page: <title>133</title>, a div id=331, and an <img> per page in numeric order - so 0.jpg..57.jpg "
                      "is the book's own page order, not a collector's labelling",
        "signed_message": "message.txt.asc is GnuPG v1.4.11 (GNU/Linux), SHA1-signed, and points at a second hidden service ky2khlqdf7qdznac.onion",
    }
    json.dump(res, open(OUT, "w"), indent=1)

    print("pages %d, geometry %s, dpi %s" % (res["pages"], res["geometry"], res["dpi"]))
    print("components %s, grayscale %d" % (res["components"], len(res["grayscale_pages"])))
    print("dqt variants %s" % (res["dqt_variants"],))
    print("IJG fit: best factor %.3f leaves %d steps of error -> %s" % (best[0], best[1], res["ijg_fit"]["conclusion"]))
    print("icc %s (variants %d)" % (res["icc"], res["icc_sha_variants"]))
    print("exif %s, comments %s" % (res["exif_present"], res["comment_present"]))
    print("trim %s" % res["dpi_from_geometry"])


if __name__ == "__main__":
    main()
