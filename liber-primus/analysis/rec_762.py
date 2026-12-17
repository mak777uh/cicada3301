"""The original onion files are renders, not scans - the first external finding that changes what to search for.

Recorded from `lane_935`. The artefact the community says it lacks is the source PDF; what this establishes is what the files we do have actually
are, and the answer narrows the search instead of widening it: one geometry on all 58 pages, one custom quantiser, one Artifex sRGB profile, no
EXIF, no comment segment. That is a Ghostscript render of a digital document at 400 dpi on 6 x 9 inches - a script, not a scanner.

Two things follow that the map had been assuming without support. The 86 doublets are in the typeset source, so the filter is authorial rather than
an imaging artefact. And the pipeline's parameters are known exactly, so a render that does not match them is a re-render by a third party, which
is how to tell a primary file from a derivative one.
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
EXP = "EXP-854-ONION7-FORENSICS"
CLAIM = "K-EXT-50"
ART = ["analysis/lane_935_onion7_image_forensics.py", "analysis/lane_935_onion7_image_forensics.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_935_onion7_image_forensics.json"), encoding="utf-8"))
    geo = d["geometry"][0]
    obs = d["dqt_luma_page0"]

    once(
        map_ledger.record_experiment, EXP,
        question="What are the 'unmodified files' served by the 2014 hidden service - scans of a printed book, or renders of a digital document?",
        method="the first 8 KiB of each of the 58 page files is downloaded by HTTP range request and parsed at the byte level with struct - APP0 "
               "JFIF density, APP2 ICC profile and its tag table, DQT, SOF0 component sampling, COM and EXIF - and the luma quantisation table "
               "is compared with every one of the hundred IJG quality scalings",
        result="All 58 pages are %d x %d at %d dpi, which is 6 x 9 inches exactly; every file carries the same embedded ICC profile, 'Artifex "
               "Software sRGB ICC Profile', 'Copyright Artifex Software 2011' - Artifex being the company behind Ghostscript; the luma "
               "quantisation table %s is identical on all 58 pages and is not any IJG quality scaling, the closest scalar multiple of the IJG "
               "base leaving ten steps of error; 35 pages are three-component at 4:2:0 and 23 are single-component grayscale; no EXIF and no "
               "comment segment appears anywhere. The set is 0..57 in the hidden service's own page order, as its index.html lists them."
               % (geo[0], geo[1], d["dpi"][0][0], obs[:8]),
        verdict="pass", artifacts=ART, lane="935")

    once(map_ledger.record_claim, CLAIM,
         "The 2014 onion's page files are Ghostscript renders of a digital document at 400 dpi on 6 x 9 inches - one geometry, one custom "
         "quantisation table and one Artifex sRGB profile across all 58 pages, with no EXIF and no comment segment - so the 86 doublets are in "
         "the typeset source and the pipeline was a program, not a scanner",
         detail="**What was read.** The 58 files `0.jpg`..`57.jpg` from `krisyotam/cicada3301`, `archives/cijhho/2014/Liber Primus/A drop box of "
                "all unmodified files/2014onion7/`, parsed at the byte level: APP0, APP2, DQT, SOF0, DHT, COM, EXIF. Nothing but `struct`, so the "
                "finding does not depend on an image library. **The geometry.** 2400 x 3600 pixels on every page at a JFIF density of 400 dpi, "
                "which is 6.00 by 9.00 inches - a standard book trim. **The profile.** Every file embeds an ICC profile whose description tag is "
                "'Artifex Software sRGB ICC Profile' and whose copyright tag is 'Copyright Artifex Software 2011', class `mntr`, RGB to XYZ. "
                "Artifex is the company behind Ghostscript, and that profile is the one Ghostscript's own JPEG and PNG devices attach, so the "
                "raster came out of Ghostscript from a digital document - a scanned page carries a scanner's profile or none. **The quantiser.** "
                "The luma table is flat - %s - and it is the same table on all 58 pages, with a single variant; the chroma table likewise appears "
                "only on the 35 colour pages. It is not any of the hundred IJG quality scalings: fitting a scalar multiple of the IJG base leaves "
                "a maximum error of ten quantisation steps, so the encoder was handed its own table rather than a quality setting. **The per-page "
                "switch.** 35 pages are three-component at 4:2:0 and 23 are single-component grayscale, in runs (16 to 21, 24 to 25, 28 to 31, 41 "
                "to 48, 50 to 52) - a producer that chose the gray device for pages without colour, which is a script's decision. **The negative "
                "controls.** No EXIF, no COM, no thumbnail, no camera or scanner tag in any of the 58 files. **Consequences.** There is no paper "
                "in the chain, so the 86 doublets in the transcription cannot be imaging artefacts and the filter is authorial - the map had "
                "assumed that and no lane had established it; the pipeline was deterministic and configured, so the source document existed and "
                "its settings are now known well enough to tell a primary render from a later re-render; and the 400 dpi 6 x 9 figure is the test "
                "a candidate 'original' file has to pass. **What this does not give.** The typeface and the kerning, which is what the source PDF "
                "would expose: the files are raster, so glyph advances are quantised to a pixel, and a kerning channel below one pixel at 400 dpi "
                "is not readable from them." % (obs[:8],),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="935")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if not any(r["id"] == "E136" for r in rows):
        rows.append({
            "id": "E136",
            "date": "2026-12-17",
            "lane": "935",
            "claims": [CLAIM],
            "experiments": [EXP],
            "statistic": "JPEG markers of the 58 original onion page files: geometry, JFIF density, embedded ICC profile, quantisation tables, "
                         "component sampling, EXIF and comment segments",
            "value": "2400 x 3600 at 400 dpi on all 58 pages (6 x 9 inches); one identical custom luma table on all 58 and one chroma table on the "
                     "35 colour pages; 'Artifex Software sRGB ICC Profile' in every file; 35 colour at 4:2:0 and 23 grayscale; no EXIF, no COM",
            "null": "the IJG quality grid - all hundred scalings of the standard tables - plus the markers a scanner or camera would leave (EXIF, "
                    "a capture profile, a COM segment)",
            "argument": "forensics",
            "excludes": ["the pages being scans of a printed book, and therefore any argument from ink, paper, curvature or scanner noise",
                         "a per-file, hand-made export: one geometry, one quantiser and one profile across 58 files is a configured pipeline"],
            "leaves": ["the source document itself, which would name the typeface and expose the kerning",
                       "a kerning channel read from the raster, which is bounded below one pixel at 400 dpi and therefore invisible"],
            "next": "search for a primary file that passes the 400 dpi 6 x 9 test and carries the same custom table, and ask the archive holders for "
                    "the render configuration rather than the pages",
        })
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("E136 added; %d rows" % len(rows))
    print("geometry %s dpi %s icc %s" % (d["geometry"], d["dpi"], d["icc"][0][0]))
    print("done")


if __name__ == "__main__":
    main()
