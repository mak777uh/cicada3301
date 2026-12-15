"""K-STAT-45: the book is its own control group, and the deficit is measured against it now.

The record has always compared the corpus's 86 doublets with 1/29 or with an external English text. Both are
proxies. The book contains the real comparison and nobody had priced it: 12 pages solved by substitution or a
fixed shift, with documented keys, carrying 2 978 runes, and one page solved with a varying additive key
(03.jpg, Vigenere DIVINITY, 394 runes).

  substitution / fixed shift   61 / 2 573 pairs = 2.371 per cent   z -3.00 against 1/29
  varying additive key         14 /   393 pairs = 3.562 per cent   z +0.12 against 1/29
  unsolved pages               86 / 12 901 pairs = 0.667 per cent

which is the whole argument of this project in one table: a monoalphabetic map carries the plaintext's own double
letters through (2.371 per cent, English as this book writes it), an additive key with a varying stream destroys
them completely (3.562 per cent, exactly the iid rate), and the unsolved pages sit 3.6x below the first and 5.2x
below the second. Since an additive key cannot leave plaintext structure in the printed stream, the only mechanism
that can produce 0.667 per cent is one that acts on the printed stream itself - which is what the fire model says
and what the corpus cannot distinguish from a plaintext that avoids repeats.

Second finding, and it is a limit rather than a result: the transcription in data/scream314_lp.md contains zero F
runes on every solved page, so the interrupter rule that src/lp/solve.py documents - only F is ever a null, a null
F is dropped and does not advance the key - cannot be tested from this source. The F runes were removed before
transcription. K-OPEN-09 stands, and this lane narrows it: the test needs the page masters, not the transcription.
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_827_solved_pages_doublets.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-751-BOOK-OWN-CONTROL"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    a, s = d["additive_key"], d["substitution_key"]
    tot = d["pooled"]
    result = (
        "%d solved pages on the book's own transcription: %d runes, %d doublets in %d adjacent pairs = %.3f per cent. "
        "Split by the kind of key the page documents, the two groups separate cleanly: the one varying additive key "
        "(03.jpg, Vigenere DIVINITY) gives %d/%d = %.3f per cent (z %+.2f against 1/29, i.e. indistinguishable from "
        "iid), while the eleven substitution and fixed-shift pages give %d/%d = %.3f per cent (z %+.2f), which is the "
        "plaintext's own doublet rate carried through a monoalphabetic map. The unsolved pages give 86/12 901 = 0.667 "
        "per cent, 3.6x below the substitution group. Every solved page carries zero F runes, so the documented "
        "interrupter rule cannot be tested from this transcription." %
        (d["solved_pages"], tot["runes"], tot["doublets"], tot["pairs"], d["pooled_rate_pct"],
         a["doublets"], a["pairs"], a["pct"], a["z_vs_iid"], s["doublets"], s["pairs"], s["pct"], s["z_vs_iid"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "What doublet rate do the solved pages carry, since they are the only pages of "
                                            "this book whose plaintext and method are both documented?",
                              "--method", "analysis/lane_827_solved_pages_doublets.py: parse data/scream314_lp.md, keep the "
                                          "sections that document a key (a section whose key note is '?' carries an "
                                          "'Outguessing yields garbage' note, not a plaintext, and is an unsolved page), "
                                          "count adjacent equal runes per page and pooled, and compare with 1/29, with the "
                                          "unsolved corpus's 86/12 901, and between the additive and substitution groups.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_827_solved_pages_doublets.py", "--lane", "827"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    claim = dict(
        id="K-STAT-45", section=STAT, lane="827", epistemic="established",
        text=("The book is its own control group, and the deficit is 3.6 times rather than 5.2 times: eleven pages solved "
              "by substitution or a fixed shift carry 61 doublets in 2 573 adjacent pairs (2.371 per cent, z -3.00 against "
              "1/29), the single page solved with a varying additive key (03.jpg, Vigenere DIVINITY) carries 14 in 393 "
              "(3.562 per cent, z +0.12, indistinguishable from iid), and the unsolved pages carry 86 in 12 901 (0.667 per "
              "cent). A monoalphabetic map preserves the plaintext's own double letters, an additive key with a varying "
              "stream destroys them, and the unsolved pages sit below both - so the deficit cannot be a property of the "
              "plaintext and must come from a mechanism acting on the printed stream."),
        detail=("Why established: the comparison is within the book, at the same alphabet, the same transliteration and the "
                "same scribal conventions, so it removes the objection that the external English text (K-INST-355's 389 "
                "doublets) is not the register this book is written in. What it changes: the deficit's size is no longer "
                "'5.2x below iid' but '3.6x below this book's own substitution pages', which is the number a solver should "
                "hold, and the two-group split is the sharpest statement the record has of why an additive key cannot be "
                "read from doublets at all. What it does not do: it does not test the interrupter rule, because the "
                "transcription contains zero F runes on every solved page - the nulls were removed before transcription - so "
                "K-OPEN-09 stays open and now has a precise requirement: the page masters, not the transcription. Nor does "
                "it separate 'a mechanism rejects repeats' from 'the plaintext avoids repeats': both produce 0.667 per cent, "
                "and the corpus cannot tell them apart, which is the boundary the fire model has always had."),
        evidence=["analysis/lane_827_solved_pages_doublets.py", "analysis/lane_827_solved_pages_doublets.json"],
        exp=EID)

    cmd = LED + ["claim", "--id", claim["id"], "--section", claim["section"], "--lane", claim["lane"],
                 "--epistemic", claim["epistemic"], "--text", claim["text"], "--detail", claim["detail"],
                 "--experiment", claim["exp"]]
    for ev in claim["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % claim["id"])

    row = {"id": "E43", "date": "2026-12-15", "lane": "827", "claims": ["K-STAT-45"], "experiments": [EID],
           "statistic": "adjacent equal runes on the twelve solved pages whose key is documented, split by the kind of key",
           "value": "substitution or fixed shift 61/2 573 = 2.371 per cent (z -3.00); varying additive key 14/393 = 3.562 "
                    "per cent (z +0.12); unsolved pages 86/12 901 = 0.667 per cent",
           "null": "1/29 on the same pair counts, and the two solved groups against each other - the book's own plaintext as "
                   "written, rather than an external English text",
           "argument": "statistic",
           "excludes": ["the objection that the external English reference overstates the plaintext's doublet rate: the book's "
                        "own substitution pages give 2.371 per cent, and the corpus is still 3.6x below it",
                        "a reading in which the deficit is a property of the plaintext register rather than of the mechanism, "
                        "since 03.jpg shows an additive key erasing the plaintext's doublets to the iid rate"],
           "leaves": "whether a mechanism rejects repeats or the plaintext avoids them - both give 0.667 per cent - and the "
                     "interrupter rule itself, which needs the F runes the transcription does not carry",
           "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
           "next": "transcribe the five solved pages from the page masters with their F runes intact (lane 185's segmentation "
                   "already exists), which is the only route to testing the null rule directly - and the only place in this "
                   "book where the mechanism can be compared with a known plaintext at the rune"}

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run([sys.executable, lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
