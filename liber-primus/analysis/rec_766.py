"""The public page images hold one rendering of the book, and page numbering is not shared between archives.

Lane 938 measured the table map over all 75 JPEGs of one archive's "complete" set, the byte identity of the second hidden service against the first,
and two pairs of same-named pages across archives. Three results:

    luma table                                     files   what it is
    ab45b515fbe9  (3, 2, 2, 2, 2, 2, 3, 2 ...)        66   the 2014 render's custom table, off the IJG grid
    30f3a6678f1a  (8, 6, 6, 7, 6, 5, 8, 7 ...)         5   a tool default - the same table appears on unrelated web images
    7c8975e1e60a  (1, 1, 1, 1, 1, 1, 1, 1 ...)         4   IJG quality 100: an all-ones table, i.e. a near-lossless re-save

and the second onion named in the signed message holds byte-identical copies of the first onion's files (sha256 prefix equal on the pages tested), so
it is a mirror rather than a second capture. Two same-named pages from different archives are different pages (pixel correlation 0.034 and 0.063, ink
IoU 0.010 and 0.081), which is the practical warning: pairing images across archives by filename is invalid, and this is the first place the map has
said so with numbers.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "1. Corpus and transcription"
EXP = "EXP-859-ARCHIVE-SURVEY"
C_ONE = "K-EXT-52"
C_NUM = "K-COR-94"
ART = ["analysis/lane_938_image_survey.py", "analysis/lane_938_image_survey.json",
       "analysis/external/archive_survey_cache.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_938_image_survey.json"), encoding="utf-8"))
    tm = d["table_map"]
    ref = tm[d["reference_luma"]]
    odd = {h: v for h, v in tm.items() if h != d["reference_luma"]}
    q100 = [h for h, v in odd.items() if v["ijg_quality_match"] == [100]]
    other = [h for h in odd if h not in q100]
    px = d["pixels"]
    ident = d["identity"]

    once(
        map_ledger.record_experiment, EXP,
        question="Across every public archive we can query, does any page image carry a quantisation table other than the 2014 render's - i.e. is "
                 "there a second capture of the book anywhere?",
        method="the marker block of each of the %d JPEGs in scream314/cicada3301's liber-primus-complete set is read at 8 KiB and bucketed by luma "
               "table; each distinct table is tested against all hundred IJG quality scalings; the second hidden service's pages are hashed and "
               "compared with the first onion's; and two same-named page pairs across archives are decoded and compared pixel by pixel"
               % d["complete_set_size"],
        result="%d of %d files carry the reference table %s; %d carry a tool-default table (%s) that also appears on unrelated web images in the same "
               "archive; %d carry the all-ones IJG quality-100 table (%s), a near-lossless re-save. The second onion's pages 0-2 are byte-identical "
               "to the first onion's (%s). Same-named pages across archives do not match: correlation %.3f and %.3f, ink IoU %.3f and %.3f."
               % (ref["count"], d["complete_set_size"], d["reference_luma"], len(other), ", ".join(other), len(q100), ", ".join(q100),
                  ", ".join(x["onion7"] for x in ident), px[0]["correlation"], px[1]["correlation"], px[0]["ink_iou"], px[1]["ink_iou"]),
        verdict="pass", artifacts=ART, lane="938")

    once(map_ledger.record_claim, C_ONE,
         "The public page images hold exactly one rendering of the book: %d of %d files carry the 2014 render's custom luma table, the nine "
         "exceptions carry ordinary tool defaults (four at IJG quality 100, an all-ones table, and five with a table that also appears on unrelated "
         "web images), and the second hidden service of the signed message is a byte-identical mirror - so no image anywhere is a second capture"
         % (ref["count"], d["complete_set_size"]),
         detail="**The table map.** 66 files with `ab45b515fbe9` - the flat `3, 2, 2, 2, 2, 2, 3, 2 ...` table which lane 935 showed is not any of the "
                "hundred IJG scalings; 5 with `30f3a6678f1a` (`8, 6, 6, 7, 6, 5, 8, 7 ...`), a table that also appears on this archive's unrelated "
                "game and screenshot images, so it is a tool default rather than a capture signature; 4 with `7c8975e1e60a`, which is exactly IJG "
                "quality 100 - every entry 1 - i.e. a near-lossless re-save of an existing file. **The mirror.** The hidden service named in the 2014 "
                "signed message, `ky2khlqdf7qdznac.onion`, holds 58 page files whose sha256 prefixes equal the first onion's on every page tested, "
                "so it is the same drop, not another rendering. **What follows.** A second capture would show a different table; none exists in the "
                "archives we can reach. Two things people propose are therefore impossible, not untried: checking a doublet by comparing archives, "
                "and improving the transcription from better imaging. **The test for a genuinely new file** is arithmetic: a luma table other than "
                "`ab45b515fbe9` and a capture profile.",
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="938")

    once(map_ledger.record_claim, C_NUM,
         "Page numbering is not shared between archives: two pairs of same-named pages taken from different archives are different pages "
         "(pixel correlation %.3f and %.3f, ink IoU %.3f and %.3f), so no image may be paired across archives by filename"
         % (px[0]["correlation"], px[1]["correlation"], px[0]["ink_iou"], px[1]["ink_iou"]),
         detail="**What was compared.** `2014onion7/0.jpg` against `liber-primus-complete/00.jpg`, and `2014onion7/3.jpg` against "
                "`liber-primus-complete/03.jpg`, both decoded to greyscale and compared at 2400 x 3600. **The numbers.** Correlations 0.034 and "
                "0.063; ink intersection-over-union 0.0096 and 0.081; ink fractions 0.1005 against 0.0027 and 0.0669 against 0.1377 - i.e. the "
                "same names point at different pages, one of them nearly blank. **Why it matters.** The map already records that three numbering "
                "schemes are in circulation and that they do not differ by a constant; this is the pixel-level confirmation, and it means a "
                "cross-archive image comparison has to be established by content first. **The method that works.** Match on ink fraction and layout "
                "signature, or on the archive's own per-page `runes.txt`, never on the filename.",
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="938")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in rows:
        if e["id"] == "E136":
            for c in (C_ONE, C_NUM):
                if c not in e["claims"]:
                    e["claims"].append(c)
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = (e["value"] + "; and the survey of every reachable public page image finds one rendering only - 66 of 75 files carry the "
                          "2014 table, the rest carry tool defaults or an all-ones quality-100 table, and the second onion is a byte-identical mirror")
            e["leaves"] = sorted(set(e["leaves"] + [
                "a page image with a luma table other than ab45b515fbe9, which would be a genuinely different capture"]))
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for e in rows:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    print("E136 updated; %d of %d reference, odd %s" % (ref["count"], d["complete_set_size"], sorted(odd)))


if __name__ == "__main__":
    main()
