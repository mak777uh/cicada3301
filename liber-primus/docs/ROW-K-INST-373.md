# K-INST-373

Generated from `analysis/map-ledger.jsonl` line 1144 by `analysis/row_lookup.py`. Do not edit by hand - the page is a rendering of the record, and the record is the authority.

| field | value |
|---|---|
| kind | `claim` |
| epistemic status | **superseded** |
| section | 8. Instruments, bars and calibration (so a later reader can trust or refute a negative) |
| lane | `818` |
| created_at | 2026-12-15 |
| updated_at | 2026-12-15 |

## The claim

The artwork census package (zip SHA-256 ed5c2d2d...3237cf) was audited against its own shipped JSON: 36 section-break marks with 457 dots, the 10-dot [3,4,3] form on exactly pages 36, 38, 49 and 56, and a 58-page ghost ranking led by pages 32, 22, 55, 26, 24, 25 and 53 all reproduce exactly. Two claims do not: the 13-dot [4,5,4] form occurs 28 times rather than 33, with three further forms unlisted (13-dot [4,9] on pages 7 and 23, 4-dot [1,2,1] on page 7, 23-dot [4,5,5,5,4] on page 57), and the flower counts of 5 filled right and 3 filled plus 2 ghosts left are absent from the shipped raw detection, which has no ghost field and reports 4 left and 6 to 8 right per page.

## Why it holds, and what it does not cover

Why bounded. The audit covers the package's arithmetic and nothing about its detection, because the 58 page images are not shipped: the claim that build-dot-census rebuilds dot-census.json byte-identical is therefore unverified here and is recorded as unverified rather than assumed. What it settles for our use: the dot census and the ghost layer can be cited with a hash and a reproduction path, the flower asymmetry cannot be cited as a measurement until the exhibits are tied to a detector output, and page 7 needs an answer about whether its two same-y entries are one mark split or two marks. Credit: Juno & Eugene, whose work this audits; the discrepancy is reported to them rather than corrected silently.

## Evidence, with the hash each artifact had when this row was written

| artifact | sha256 | how it is attached |
|---|---|---|
| `analysis/lane_818_artwork_census_audit.py` | `1b804f3235c1444da8f3d18255717f9c047f45cc1f2865ac664043b52e74d90f` | artifact named by the lane |
| `analysis/lane_818_artwork_census_audit.json` | `fff0a2e1dd84cc9e0097305cb1e3f27b9d2c377aa62e4896e8d8f229f57b4067` | artifact named by the lane |

## What this row is tied to

| relation | row |
|---|---|
| produced_by | `EXP-739-ARTWORK-AUDIT` |
| superseded_by | `K-INST-375` |


## Rows joined to this one

### EXP-739-ARTWORK-AUDIT

Generated from `analysis/map-ledger.jsonl` line 1143 by `analysis/row_lookup.py`. Do not edit by hand - the page is a rendering of the record, and the record is the authority.

| field | value |
|---|---|
| kind | `experiment` |
| epistemic status | **n/a (experiment)** |
| lane | `818` |
| created_at | 2026-12-15 |

## The experiment

**Question.** Does the shipped artwork census regenerate its own prose numbers from its own JSON, and does the archive match the hash posted?

**Method.** Downloaded the attachment, hashed it, then recomputed every checkable claim from data/redmark-census.json, data/flower-detect-raw.json and data/light-hunt-census.json: mark count, dot total, form census by (n, pattern), the 10-dot form's pages, the per-page flower detection signatures, and the per-page ghost ranking. The byte-identical rebuild claim needs the 58 page images, which the package does not contain, so it was not attempted rather than attempted and fudged.

**Result.** SHA-256 matches (ed5c2d2d...3237cf). 36 marks, 457 dots, 10-dot [3,4,3] on exactly pages 36/38/49/56 and a 58-page ghost ranking led by 32, 22, 55, 26, 24, 25, 53 all reproduce. The 13-dot [4,5,4] count is 28, not 33, and three further forms appear on pages 7, 23 and 57 that the prose does not list. The flower counts (5 right, 3 filled plus 2 ghosts left) do not appear in the shipped JSON, which has no ghost field and reports 4 left and 6-8 right detections per page.

**Verdict.** `pass`

## Evidence, with the hash each artifact had when this row was written

| artifact | sha256 | how it is attached |
|---|---|---|
| `analysis/lane_818_artwork_census_audit.py` | `1b804f3235c1444da8f3d18255717f9c047f45cc1f2865ac664043b52e74d90f` |  |
### K-INST-375

Generated from `analysis/map-ledger.jsonl` line 1146 by `analysis/row_lookup.py`. Do not edit by hand - the page is a rendering of the record, and the record is the authority.

| field | value |
|---|---|
| kind | `claim` |
| epistemic status | **established** |
| section | 8. Instruments, bars and calibration (so a later reader can trust or refute a negative) |
| lane | `820` |
| created_at | 2026-12-15 |

## The claim

The artwork census (zip SHA-256 ed5c2d2d...3237cf) closes claim by claim against its own data and its authors' corrections: 36 marks and 457 dots reproduce; 30 marks are the standard 13-dot [4,5,4] form, the two [4,9] labels for pages 7 and 23 being transcription slips whose coordinates cluster as [4,5,4]; 4 ten-dot [3,4,3] marks sit on pages 36/38/49/56; page 7 carries three marks (13+4+13, all counted); one 23-dot [4,5,5,5,4] mark sits on page 57; and the flower ghosts exist in dot-census.json under flower_dots.left.ghost with two slots and the signature 2 ghost / 3 left filled / 5 right filled identical on all sixteen pages of 40-55.

## Why it holds, and what it does not cover

This supersedes K-INST-373 in two directions at once, which is why it is a supersede rather than an edit. Their correction: the identical-form count is 30, not 33, and the [4,9] labels are erratum in redmark-census.json rather than detections - the census needs an erratum, the census itself does not need redoing. My correction: the flower claim does reproduce, from dot-census.json, and my earlier 'does not reproduce' verdict came from opening flower-detect-raw.json, which is filled-only; the 28 I reported was a count of labels in the census file, not of marks. What remains outside the audit: the detection itself, since the 58 page images are not shipped, so the byte-identical rebuild is still unverified; and the ghost centres are eyeballed within about six pixels, so existence and invariance are measured while positions are approximate. Credit: Juno & Eugene, whose work this audits and whose answers made the row cleaner rather than more expensive.

## Evidence, with the hash each artifact had when this row was written

| artifact | sha256 | how it is attached |
|---|---|---|
| `analysis/lane_820_census_corrections.py` | `493beca769f5189e1604a5730879c193757b1828c50f7b48f8e760eaed366c14` | artifact named by the lane |
| `analysis/lane_820_census_corrections.json` | `6759292eb020c9ccf7e70e5874e9f09c84d5449519a1c01f3e9751d1f57f796d` | artifact named by the lane |
| `analysis/lane_818_artwork_census_audit.json` | `fff0a2e1dd84cc9e0097305cb1e3f27b9d2c377aa62e4896e8d8f229f57b4067` | artifact named by the lane |

## What this row is tied to

| relation | row |
|---|---|
| supersedes | `K-INST-373` |
| produced_by | `EXP-741-CENSUS-CORRECTIONS` |

