"""The reference sheet, read at the source: what it got right, what it got wrong, and the two items worth buying.

The paste was treated as a lead sheet and every entry that mattered was opened instead of trusted. Fourteen sources are real; four statements in the
paste do not survive contact with theirs - njloof's alignment count is off by five, RiskAverseTech's decode count is not what the repository says, T7 is
already published upstream with our exact number, and the transcription "white spot" is filled by our own `lane_278`/`lane_838b`. One of its hopes is
already closed by FlareZ123 #463.

The machine-readable verdicts live in `analysis/reference-audit.json`, the prose in `docs/REFERENCE-AUDIT.md`. This recorder puts the rows in the
register, prices the two items that are worth buying, and marks the artwork lane as blocked on input rather than open.

    python3 analysis/rec_715.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "6. External audits, their claims, and what each one settles"
DOC = "docs/REFERENCE-AUDIT.md"


def main():
    d = json.load(io.open(os.path.join(HERE, "reference-audit.json"), encoding="utf-8"))
    links = d["links"]

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A9-01", "the T7 doublet-gap autocorrelation is this project's discovery and upstream has no equivalent",
         "**wrong** - it is a replication",
         "upstream issue #19 publishes r = +0.380, p about 0.001, independently replicated, with the gaps concentrated at stream positions 2739-4388; "
         "our 0.3795 and our desert addresses agree with it. The mechanism, not the number, is the open part",
         "the ledger must attribute the number to #19 wherever it is stated, so a later reader does not read our replication as a find", "closed"),
        ("A9-02", "njloof's cross-page running-pad sweeps cover eight campaigns and about 391 million alignments",
         "**wrong by a factor of five**", "the repository and its upstream report (issue #13) state four campaigns, about 74.5M alignments, three clean "
         "negatives and one public self-correction",
         "their algebra (differences, sums, multiplicative scalings, stride, drop-decimation) still overlaps our affine band; the coverage diff is priced "
         "as P33 instead of being assumed", "closed"),
        ("A9-03", "RiskAverseTech closed 46 of 75 lanes over 1.24 billion decodes",
         "**not what the source says**", "the repository states eight controlled negatives on a depth-two IoC test over the 56 unsolved pages, plus a "
         "model-panel loop gated on the ciphertext's own statistics",
         "their page-panel loop is the instrument for the homogeneity question; read the repo, not the summary", "closed"),
        ("A9-04", "nobody has compared the transcriptions character by character",
         "**wrong for this tree**", "lane_278 diffs relikd against the master page by page and lane_838b settles it: one text with a fifteen-page prefix "
         "offset that made an earlier comparison look like chance agreement. njloof's page-55 observation is the same defect from the other side",
         "the page-55 absence is a concrete lead for the 12956/13039/15933 convention problem and is priced there, not here", "closed"),
        ("A9-05", "the 2014 steganography toolchain is a live route to an LP2 payload",
         "**already closed upstream**", "FlareZ123 #463 reports no generic transfer of the 2014 OutGuess/OpenPuff toolchain to the LP2 images; the "
         "positive-carrier signatures of the known 2014 carriers do not appear",
         "we still hold no page images at all, so the artwork lane (#33's measurements, #518's DCT audit) is blocked on input rather than open", "open"),
        ("A9-06", "page 56 uses the plaintext-side F escape that boxentriq's totient tool documents, not our ciphertext-null convention",
         "**open, and not settled by my attempt**", "lane_884: the escape rule reaches 36 of 85 prints, the tree's legality-constrained model "
         "re-implemented from scratch reaches 37, and an unconstrained search reaches 85 by spending 50 free choices - which is why the constraint "
         "exists. The established alignment lives in lane_262/lane_263 (one mismatched rune under one rune-order convention), so the comparison must be "
         "rebuilt from there",
         "recorded as an open instrument question: every totient-class exclusion downstream rests on this page", "open"),
        ("A9-07", "the word-preservation thesis is a hypothesis with no test",
         "**it has a test, and we have not run it**", "open-liber-primus: the book preserves word boundaries through encryption, so a valid decryption "
         "must place dictionary words in the fixed slots. The ciphertext's 3316 slots are physical, so a candidate key can be scored by the dictionary "
         "rate of the words it produces",
         "priced as P32; it is the strongest community constraint this tree has never implemented", "open"),
        ("A9-08", "the September-2026 external 28-symbol chain-cipher fingerprint is a new invariant",
         "**it is our step-flatness statistic**", "Leo-Y-Zhang's fingerprint (via FlareZ123 #1541) describes a flat aperiodic 28-symbol step keystream "
         "with no public key source satisfying it; our ledger holds chi-square 41.4 on 27 df over the 28 nonzero steps, z 0.44, and zero key hits",
         "external agreement on a number we already hold; record it as corroboration in the step-flatness claim", "closed"),
        ("A9-09", "an SMT seed-recovery tool makes the keyspace sweeps obsolete",
         "**no, it inverts the wrong direction**", "RNGeesus recovers an MT19937 seed from three consecutive outputs. LP2 supplies no generator output "
         "until something decodes, so the keyskip sweep stays a sweep",
         "no action; the note exists so the idea is not re-proposed as a shortcut", "closed"),
        ("A9-10", "the paste's per-link numbers can be taken into the ledger as citations",
         "**no**", "at least two laboratory counts are inflated by factors of two to five, one discovery is our replication of upstream, one white spot "
         "is filled by our own lanes, and one hope is closed upstream",
         "the rule this makes mechanical: a number from a secondary summary is a lead until it is read at the source; analysis/reference-audit.json "
         "carries the per-link verdicts so the next reader starts from the read version", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A9", "audit_date": "2026-12-17",
                     "source": "eleventh pass, the reference sheet read at the source",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in prows}
    if "P32-WORD-SLOTS" not in ids:
        prows.append({
            "id": "P32-WORD-SLOTS",
            "title": "Score candidates by the words they produce: the book's 3316 word slots are physical, so a decryption has to fill them with "
                     "dictionary words",
            "buys": "open-liber-primus states the thesis this tree has never implemented: the Liber Primus preserves its word boundaries through "
                    "encryption, so a solver may not choose where words fall, and a valid plaintext must put dictionary words into the slots the "
                    "ciphertext already has. Under every codebook in this ledger the plaintext's word-length sequence is *forced*: the ciphertext's "
                    "word slots are between 1 and 15 runes long and there are 3316 of them, so a candidate key can be scored by the fraction of the "
                    "words it produces that are dictionary words in Gematria transliteration. That is a discriminator of a different kind from the "
                    "monogram or bigram scores: it is nearly free of language model, it fails hard on the wrong key, and it would have caught a "
                    "solution that reads as letters but not as words - the exact failure the thesis is aimed at.",
            "yields_reading": "maybe",
            "weight": 3,
            "hours": 3.0,
            "hours_basis": "build the rune dictionary from data/words_english.txt through the corpus's own transliteration, measure the discriminative "
                           "power on plants (enciphered English through the repair codebook) and on the null, then attach it as a second score to the "
                           "decoders that already exist",
            "optimization": [
                "the dictionary must be built in rune space with the same digraph handling the corpus uses, or the rate is measured against the wrong "
                "alphabet - half the earlier word work died on this",
                "calibrate on plants at three lengths, because a word-legality rate on a 20-rune block is a coin flip",
                "do not use it to raise a negative: a key that produces few dictionary words is evidence only where the plant shows the metric separates",
            ],
            "evidence": ["analysis/lane_882_word_sum_keys.py", "analysis/corpus_canonical.py", "analysis/reference-audit.json"],
            "probe": "measure the dictionary rate of the words a *random* key produces against a planted English key on 600 runes; if the two overlap, "
                     "the metric is dead before any lane is written. 30 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    if "P33-EXTERNAL-COVERAGE-DIFF" not in ids:
        prows.append({
            "id": "P33-EXTERNAL-COVERAGE-DIFF",
            "title": "Diff our coverage against njloof's algebra, RiskAverseTech's eight negatives and gahitchi's periodic-97 sweep",
            "buys": "Three laboratories have swept overlapping ground with pre-registered, calibrated methods, and this tree has never compared the lists. "
                    "The paste that prompted this pass advertised white spots that are not white (the transcription diff, the steganography route) and "
                    "counts that are wrong (74.5M alignments presented as 391M, eight negatives presented as 46 of 75 lanes), which is exactly what a "
                    "coverage diff would have caught. What it protects against is symmetric: duplicating a sweep that already exists, and claiming a "
                    "band is uncovered when a neighbour has closed it. Concretely, njloof's 26 multiplicative scalings must be intersected with our 812 "
                    "affine pi keys, RiskAverseTech's eight negatives with our K-COR and K-STAT negatives, and gahitchi's periods to 97 with the lag "
                    "sweep that covers 2..6000.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 3.0,
            "hours_basis": "read three repositories' published lists, transcribe each into a machine-readable coverage table, and compute the union, the "
                           "intersection and the differences against our ledger; no new computation",
            "optimization": [
                "their lists are text and tables, not code, so the transcription is the work and it should be checked by one of us reading the diff",
                "record disagreements as questions, not as their errors: a lab that reports a different number may be measuring a different object",
                "the output is a table in docs/, generated from a JSON so it cannot drift from the ledger",
            ],
            "evidence": ["analysis/reference-audit.json", "docs/REFERENCE-AUDIT.md", "analysis/audit-register.jsonl"],
            "probe": "transcribe njloof's 26 multiplicative scalings and check how many are already inside our affine family; if all 26 are, the diff is "
                     "one page of paperwork and the item shrinks. 40 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    if "P34-ARTWORK-LAYOUT-NULL" not in ids:
        prows.append({
            "id": "P34-ARTWORK-LAYOUT-NULL",
            "title": "Test whether T7 and lag-5 are typesetting artefacts, using issue #33's three artwork measurements",
            "buys": "`T7` (doublet-gap autocorrelation 0.3795) and the lag-5 echo are the only two structures this project holds that survive their own nulls, "
                    "and both live in the *text as printed*: their gaps and lags are counted in runes and words, which means a layout that resets, breaks "
                    "or justifies lines could produce them. Issue #33 supplies three measurements of the artwork layer that the literature does not "
                    "have - 33 of 36 marks identical on the cicada page, 13 dots in columns 4/5/4 - and issue #518 proposes a DCT and marker audit of the "
                    "original JPEGs. The question worth asking is narrow and falsifiable: do the doublet gaps and the lag-5 echo align with line and "
                    "page boundaries more often than a layout-neutral simulation predicts?",
            "yields_reading": "no",
            "weight": 2,
            "hours": 5.0,
            "hours_basis": "needs the page images, which this tree does not hold; then the measurement is a boundary-alignment test against a shuffled "
                           "layout null, of the same shape as lane_880",
            "optimization": [
                "blocked on input: obtain the original 58 JPEGs before spending any of these hours",
                "the null must shuffle line breaks while holding word lengths, or it measures the wrong thing",
                "if it lands, it demotes both structures at once; that is the reason to run it rather than to avoid it",
            ],
            "evidence": ["analysis/lane_880_lag5_echo.py", "analysis/reference-audit.json", "docs/REFERENCE-AUDIT.md"],
            "probe": "blocked: this tree holds no LP2 page images, so there is nothing to measure yet. The probe becomes available the moment the JPEGs "
                     "are in `data/`.",
            "probe_status": "not_applicable",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E98" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E98", "date": "2026-12-17", "lane": "reference-pass",
            "claims": [], "experiments": [],
            "statistic": "a reading pass over fourteen external sources with each one opened at its own page, plus one re-implementation attempt of the "
                         "two F conventions on page 56",
            "value": "of the paste's claims: four wrong on their face (njloof's 391M is 74.5M, RiskAverseTech's 46-of-75 is eight negatives, T7 is "
                     "upstream #19's r=+0.380 and not ours, the transcription diff exists here as lane_278/lane_838b), one hope already closed upstream "
                     "(#463 on the 2014 steganography toolchain), one fingerprint that is our own step-flatness number seen from outside (#1541), one "
                     "thesis with a real test we never ran (word preservation), and one convention question left open (plaintext F escape: 36/85 versus "
                     "the rebuilt model's 37/85, against 85/85 for an unconstrained search)",
            "null": "not applicable: this row records provenance and pricing, not a measurement. The one measurement attempted, lane_884, reports its own "
                    "controls (an unconstrained alignment reaching the whole page on 50 free choices)",
            "argument": "provenance",
            "excludes": ["the reading of T7 as this project's discovery",
                         "the three inflated or misattributed counts in the paste",
                         "the 2014 steganography toolchain as a live route to an LP2 payload"],
            "leaves": ["whether page 56 uses the plaintext-side F escape, which must be rebuilt from lane_263's alignment",
                       "the word-slot screen (P32), which is the strongest stated community constraint we never implemented",
                       "the artwork layout null (P34), blocked on the page images"],
            "bears_on": ["K-STAT-83", "K-COR-35", "K-COR-36", "K-STAT-88"],
            "next": "P32 is the one to buy: it needs no images, no external submission, and it tests an assumption every screen in the ledger shares"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
