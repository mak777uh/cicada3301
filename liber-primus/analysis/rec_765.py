"""The corpus's external provenance: one independent transcription, no independent image.

Lane 937 measured both halves. The transcription half is a positive and it is the strongest statement about the corpus this tree can make: our
12 956 runes appear **verbatim and contiguous** inside Wulfic's independently published 15 933-rune master, at offset 2 797, with every one of the
12 917 distinct 40-grams present in both and exactly one matching block above 40 runes. The image half is a negative and it closes a route people
keep proposing: every published page image - the 2014 onion originals, Wulfic's per-page images, and the six "enhanced" images - carries the same
custom quantisation table (`3, 2, 2, 2, 2, 2, 3, 2 ...`, off the IJG grid) and, where it carries one at all, the same Artifex (Ghostscript) sRGB
profile. One pipeline, so there is no second view of any glyph to compare against.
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
EXP = "EXP-857-EXTERNAL-LINEAGE"
C_TX = "K-COR-93"
C_IM = "K-EXT-51"
ART = ["analysis/lane_937_external_lineage.py", "analysis/lane_937_external_lineage.json",
       "analysis/external/wulfic_master.txt", "analysis/external/wulfic_p16.hdr", "analysis/external/wulfic_enhanced.hdr"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_937_external_lineage.json"), encoding="utf-8"))
    t, im = d["transcription"], d["images"]

    once(
        map_ledger.record_experiment, EXP,
        question="Does any other public archive hold a view of this corpus that is independent of ours - a second transcription, or a second image "
                 "of the same page?",
        method="the 15 933-rune master transcription published in Wulfic/Cicada3301-Liber_Primus is downloaded and reduced to its rune stream, then "
               "compared with our canonical 12 956-rune stream by substring containment, by hashing every 40-gram, and by sequence alignment; in "
               "parallel the JPEG marker blocks of that archive's page image and of its 'enhanced' image are parsed and their DQT and ICC content "
               "compared with all 58 onion7 originals",
        result="The corpus is contained verbatim at offset %d: %d of %d distinct 40-grams found, one matching block of %d runes and none other above "
               "40. Every image source lists the same single luma table (%s) and the same chroma table where it has one (%s); the onion files carry "
               "the Artifex sRGB profile on all 58, the enhanced image carries it too, and the page image carries none."
               % (t["offset"], t["grams_found_in_theirs"], t["grams_ours"], t["largest_block"],
                  im["distinct_luma_tables"][0], im["distinct_chroma_tables"][0]),
        verdict="pass", artifacts=ART, lane="937")

    once(map_ledger.record_claim, C_TX,
         "The corpus is confirmed by an independent transcription: our 12 956 runes appear verbatim and contiguous inside a 15 933-rune "
         "transcription published by another archive, at offset %d, with all %d distinct 40-grams shared and a single matching block of %d runes - "
         "so the corpus is not one reader's artefact" % (t["offset"], t["grams_ours"], t["largest_block"]),
         detail="**What was compared.** Our canonical stream (12 956 runes, `analysis/corpus_canonical.py`) against "
                "`Wulfic/Cicada3301-Liber_Primus:data/canonical/liber_primus_master.txt`, reduced to its rune stream (15 933 runes; it also carries "
                "the solved pages, hence the excess). **The result.** `ours in theirs` is true at offset %d; 12 917 of 12 917 distinct 40-grams "
                "agree (100.00 per cent); a `difflib` sequence alignment finds exactly one block of 12 956 runes and no other block of 40 or more. "
                "**What it buys.** Every corpus-level statistic in this tree - the 86 doublets, the filter strength 0.81288, the uniform monogram, the "
                "flat lag spectrum - is a statement about a text two separate publications agree on rune for rune, so a transcription slip cannot be "
                "the explanation for any of them. **The caveat, stated because it cannot be excluded from the files.** Both transcriptions may descend "
                "from one upstream master; agreement then reflects that master rather than two independent readings, and nothing in the two files "
                "distinguishes the cases." % t["offset"],
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="937")

    once(map_ledger.record_claim, C_IM,
         "No published image is independent of the 2014 render: the onion7 originals, the per-page images and the 'enhanced' images of another "
         "archive all carry the same custom luma quantisation table (%s) and the same Artifex sRGB profile where a profile is present, so there is "
         "no second view of any glyph and image work cannot verify a doublet or repair a transcription" % im["distinct_luma_tables"][0],
         detail="**What was measured.** The JPEG marker block of each source: geometry, JFIF density, DQT by sha256, ICC by presence and profile "
                "description. **The tables.** One luma table across every source (%s), one chroma table (%s) - the same flat table lane 935 showed "
                "is not on the IJG quality grid, so it is a table someone configured, not a scanner's or a photo editor's output. **The profiles.** "
                "The 58 onion originals carry 'Artifex Software sRGB ICC Profile', copyright Artifex 2011, on all 58; the 'enhanced' image carries "
                "the same profile; the archive's page image carries none, which is what a re-save with the profile stripped looks like. **The "
                "consequence.** A different capture would have to have been given the same hand-written table, which no scanner or camera does. So "
                "the community's 'alternate scans' are derivatives of one render, and two things people keep proposing are impossible rather than "
                "untried: comparing glyphs across archives to settle whether a doublet is drawn once or twice, and re-deriving the transcription "
                "from 'better' images. **What would change this.** A file with different DQT hashes and a capture profile - a scan of a printed copy, "
                "a different renderer's output, or the source document itself." % (im["distinct_luma_tables"][0], im["distinct_chroma_tables"][0]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="937")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in rows:
        if e["id"] == "E136":
            for c in (C_TX, C_IM):
                if c not in e["claims"]:
                    e["claims"].append(c)
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["statistic"] = ("provenance of the corpus: the JPEG markers of every published page image, and the agreement between our rune stream "
                              "and an independently published transcription")
            e["value"] = (e["value"] + "; and the corpus is confirmed verbatim inside a 15 933-rune transcription published elsewhere (offset 2 797, "
                          "100.00 per cent 40-gram agreement), while every published image - page images and 'enhanced' images alike - carries the "
                          "same custom luma table, so no image is independent of the 2014 render")
            e["excludes"] = sorted(set(e["excludes"] + [
                "image comparison as a way to check a glyph, a doublet or a transcription: there is only one render lineage",
                "a transcription slip as the explanation of the 86 doublets or of the 0.81288 filter strength"]))
            e["leaves"] = ["the source document itself, which would name the typeface and expose the kerning",
                           "a file with different quantisation tables and a capture profile - a scan of a printed copy, or another renderer",
                           "whether both transcriptions descend from one upstream master, which the files cannot distinguish"]
            e["next"] = ("look for a page image whose DQT differs from %s, and for the source document; treat 'alternate scans' as derivatives until "
                         "that hash changes" % im["distinct_luma_tables"][0])
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for e in rows:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    print("E136 updated; transcription offset %d, luma table %s" % (t["offset"], im["distinct_luma_tables"][0]))


if __name__ == "__main__":
    main()
