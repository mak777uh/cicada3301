"""Lane 937 - what the community's other archives actually add: one transcription, one render lineage.

Lane 935 established that the 2014 onion's page files are Ghostscript renders rather than scans. The obvious next question is whether any *other*
archive holds something independent of them, because that is what would let a reader check the glyphs, the doublets or the transcription itself
against a second source. The answer, measured here, is one of each kind: one genuinely independent transcription, and no independent image.

**A. The transcription is confirmed by an independent one.** `Wulfic/Cicada3301-Liber_Primus` publishes `data/canonical/liber_primus_master.txt`,
a 15 933-rune transcription of the whole book using the same delimiter convention - and our 12 956-rune corpus appears inside it **verbatim, as one
contiguous block**, at offset 2 797. Every one of the 12 917 distinct 40-grams of our corpus is present in theirs, and a sequence alignment finds a
single matching block of length 12 956 and no other block above 40 runes. So the corpus is not a transcription artefact of one person's reading:
either two readings agree rune for rune, or both descend from one upstream master. That second possibility cannot be excluded from the files alone
and is stated in the claim rather than hidden.

**B. There is no independent image.** Wulfic's page images and the six "enhanced" images carry the **same custom quantisation tables** as the onion
set - luma `3, 2, 2, 2, 2, 2, 3, 2 ...`, a table that is not on the IJG quality grid at all - so they come out of the same encoder configuration.
A different pipeline would have to have been given the same hand-written table, which is not what a scanner or a photo editor produces. The
consequence is blunt: image comparison cannot verify a glyph, cannot resolve whether a doublet is one glyph or two, and cannot be improved by better
imaging, because every published page image descends from one render.

    python analysis/lane_937_external_lineage.py
"""
import hashlib
import io
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = os.path.join(HERE, "external")
ONION7 = os.path.join(HERE, "onion7_headers")
OUT = os.path.join(HERE, "lane_937_external_lineage.json")
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

BLOCK = 40


def stream_from(path):
    txt = io.open(path, encoding="utf-8").read()
    return "".join(ch for ch in txt if ch in RUNES)


def grams(s, k=BLOCK):
    return {s[i:i + k] for i in range(len(s) - k + 1)}


def transcription_check():
    mine = "".join(RUNES[i] for i in cc.load()[0])
    theirs = stream_from(os.path.join(EXT, "wulfic_master.txt"))
    import difflib
    sm = difflib.SequenceMatcher(None, mine, theirs, autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size > 0]
    big = [b for b in blocks if b.size >= BLOCK]
    gm, gt = grams(mine), grams(theirs)
    return {
        "ours_runes": len(mine), "theirs_runes": len(theirs),
        "contained_verbatim": mine in theirs,
        "offset": theirs.find(mine),
        "distinct_blocks_40_or_longer": len(big),
        "largest_block": max((b.size for b in big), default=0),
        "block_starts": [[b.a, b.b, b.size] for b in big][:5],
        "grams_ours": len(gm), "grams_found_in_theirs": len(gm & gt),
        "gram_agreement": len(gm & gt) / len(gm) if gm else 0.0,
        "sha256_ours": hashlib.sha256(mine.encode("utf-8")).hexdigest()[:16],
        "sha256_theirs": hashlib.sha256(theirs.encode("utf-8")).hexdigest()[:16],
    }


def image_fingerprint(path):
    """DQT hashes, ICC presence and geometry of one JPEG header block."""
    b = open(path, "rb").read()
    i, out = 2, {"dqt": {}, "icc": None, "geom": None}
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
            out["dqt"][str(pl[0])] = hashlib.sha256(pl[1:65]).hexdigest()[:12]
        elif m == 0xE2:
            out["icc"] = hashlib.sha256(pl).hexdigest()[:12]
        elif m == 0xC0:
            h, w = struct.unpack(">HH", pl[1:5])
            out["geom"] = [w, h, pl[5]]
        elif m == 0xDA:
            break
        i += 2 + length
    return out


def image_check():
    sources = {}
    onion = [os.path.join(ONION7, "%d.hdr" % n) for n in range(58)]
    rows = [image_fingerprint(p) for p in onion if os.path.exists(p)]
    sources["onion7_original"] = {
        "files": len(rows),
        "dqt_variants": sorted({json.dumps(r["dqt"], sort_keys=True) for r in rows}),
        "icc_present": sum(1 for r in rows if r["icc"]),
        "geom": sorted({tuple(r["geom"]) if r["geom"] else None for r in rows}),
    }
    for name, fn in (("wulfic_page_16", "wulfic_p16.hdr"), ("wulfic_enhanced_2", "wulfic_enhanced.hdr")):
        p = os.path.join(EXT, fn)
        if os.path.exists(p):
            r = image_fingerprint(p)
            sources[name] = {"files": 1, "dqt_variants": [json.dumps(r["dqt"], sort_keys=True)],
                             "icc_present": 1 if r["icc"] else 0, "geom": [tuple(r["geom"]) if r["geom"] else None]}
    # the luma table is shared when every source lists the same hash for table 0
    luma = set()
    chroma = set()
    for name, s in sources.items():
        for v in s["dqt_variants"]:
            d = json.loads(v)
            if "0" in d:
                luma.add(d["0"])
            if "1" in d:
                chroma.add(d["1"])
    return {"sources": sources, "distinct_luma_tables": sorted(luma), "distinct_chroma_tables": sorted(chroma),
            "one_pipeline": len(luma) == 1}


def main():
    res = {"transcription": transcription_check(), "images": image_check()}
    json.dump(res, open(OUT, "w"), indent=1)
    t, im = res["transcription"], res["images"]
    print("transcription: ours %d runes, theirs %d; contained verbatim %s at offset %d" %
          (t["ours_runes"], t["theirs_runes"], t["contained_verbatim"], t["offset"]))
    print("  blocks >= %d: %d, largest %d; 40-gram agreement %d/%d = %.4f" %
          (BLOCK, t["distinct_blocks_40_or_longer"], t["largest_block"], t["grams_found_in_theirs"], t["grams_ours"], t["gram_agreement"]))
    print("images: luma tables %s, chroma %s, one pipeline %s" %
          (im["distinct_luma_tables"], im["distinct_chroma_tables"], im["one_pipeline"]))
    for k, v in im["sources"].items():
        print("  %-20s files %d icc %d geom %s" % (k, v["files"], v["icc_present"], v["geom"]))


if __name__ == "__main__":
    main()
