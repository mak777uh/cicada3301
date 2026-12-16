"""Seventh paste: the creative session. Registered as audit A7, point by point, because nothing may be dropped.

The document reports about fourteen fresh angles, two false signals it caught itself, one live thread (the doublet clustering as a discriminator of
the filter's semantics) and a "view from above" that the secret is outside the text. Most of its ground is already measured here, and the useful part
is what it does *not* duplicate: no source PDF exists in this tree, so its first priority is a genuine open item rather than a repeat.

    python3 analysis/rec_707.py
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")

ROWS = [
    ("A7-01", "acrostics: word-initial (3316), line-initial (594), page-initial (55) read at IoC 29 = 1.003 / 1.090 / 1.015, i.e. uniform",
     "confirmed; and it does not add a channel, because the weakest of those counts is already in the tree",
     "K-STAT-78 counts doublets at exactly those three openings (25 of 3179, 4 of 594, 0 of 54); lane_876 repeats the block's marginal structure. "
     "An acrostic would have to be a second plaintext in the same positions, which is a different claim and is not what was tested",
     "recorded as covered; no lane", "closed"),
    ("A7-02", "skip-reading every k-th rune for k up to 64 gives a maximum IoC 29 of 1.093: uniform",
     "confirmed, with a caveat that matters for future work",
     "the maximum of 64 correlated statistics needs a max-null rather than the iid band, and the audit's own §2(b) makes exactly that argument for a "
     "different statistic; on this tree's nulls the value sits inside the band (K-STAT-73's family sweeps report the same shape)",
     "recorded; if it is ever re-read, calibrate on the maximum", "closed"),
    ("A7-03", "prime, Fibonacci and square positions read at 0.983 / 0.916 / 1.008",
     "confirmed", "no channel; three subsets of a corpus whose whole-stream IoC is 0.99987 cannot exceed it by construction without a plant",
     "recorded", "closed"),
    ("A7-04", "the 86 doublet positions read as a message (gaps mod 29, mod 26, runes before/after/inside) look like noise",
     "confirmed, and this is the sharper version of the point",
     "K-STAT-62 and K-STAT-81: the positions carry no stationary structure but the *spacing* does (ac(1) +0.3778, z 3.88, concentrated in the first "
     "half). So the message reading is dead while the timing reading is live - which is the audit's own §3",
     "recorded; the timing is P24's subject", "closed"),
    ("A7-05", "numerology: sum of gematria primes 668 182 (mod 3301 = 1380, mod 1033 = 864), page lengths mod 29/26, per-page sums - no lore number "
     "and no readable text",
     "confirmed", "K-EXT-24 and K-STAT-74 already price the parable's numbers and 90 derivations from them; this adds the aggregate sum and reaches the "
     "same place", "recorded", "closed"),
    ("A7-06", "key reuse between page pairs: 1485 pairs x 2 signs, maximum IoC 1.292 against a null maximum of 1.272",
     "confirmed as a negative, and the null is the right one", "`K-STAT-19` says no two pages share a keystream by a different statistic; this is the "
     "pairwise form with a max-null, and it agrees", "recorded", "closed"),
    ("A7-07", "per-page Vigenere break, frequency ML over periods 1-20: best z 2.38, IoC 1.33, decode nonsense - and the first run's z of 'huge' on "
     "page 50 was an overfit on 66-rune pages, retracted by its own author",
     "confirmed, and the retraction is the valuable part", "K-STAT-53 and K-STAT-77 carry the same lesson from this side: a best-of-grid statistic "
     "needs a length-matched null, and short pages are where the overfit lives. The audit's length-matched rerun reproduces this tree's position",
     "recorded; the retraction is kept rather than tidied away", "closed"),
    ("A7-08", "indicator autocorrelation at lag 1440 reading z 6.71: the Gaussian band is wrong for a sparse indicator (86 events), and a 300-draw "
     "simulation gives null max mean 5.34, p95 6.66, so p 0.04 - withdrawn",
     "confirmed; this is the second self-caught false signal and the same failure this tree made in F4",
     "K-STAT-70 and the audit A5-11 retraction describe the identical trap from the other direction (max of signed z on a sparse statistic). The number "
     "5 of 2000 lags is a Poisson coincidence count, not a Gaussian tail",
     "recorded as a documented trap, not a finding", "closed"),
    ("A7-09", "the live thread: gap clustering ac(1) +0.380, p 0.0017, hot zone 5500-6300, cold zone 3300-3800, no ramp and no period, and 86 positions "
     "are enough to discriminate the filter's *semantics* (single-step / recursive / skip_by_two / rewrite) by their draw-consumption signature",
     "confirmed as the live thread, and already partly measured here", "K-STAT-62 (ac(1) +0.3800, z 3.69), K-STAT-81 (0.3778 with a null of "
     "-0.0127 +- 0.1006, z 3.88; first half 0.5069 against second-half 0.1933; 0.1748 with the 3 140-3 852 stretch collapsed), and K-STAT-34 (no "
     "change point in the *rate*). Its proposed discriminator is registered as P24-SEGMENT-PREREG, and P24's probe is the profile likelihood over "
     "positions against 200 nulls",
     "no new lane: P24 is the same instrument, and the measured facts it must explain are in the two claims above", "closed"),
    ("A7-10", "the frame: the secret is outside the text, keystream information is hidden, and the highest-prior external route is the source "
     "PDF/PostScript, whose /BaseFont and kerning name the toolchain and through it the PRNG family",
     "correct, and checkable here: **no source PDF exists in this tree**",
     "a search of the whole repository finds four PDFs and none of them is the book (round10's pad-provenance documents and a complaint filing). So the "
     "route is external, not a lane - and it is now priced as P26 rather than described",
     "P26-SOURCE-PDF-OSINT added, with the metadata fields to extract named", "closed"),
]


def main():
    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    added = 0
    for rid, claim, verdict, ev, act, state in ROWS:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A7", "audit_date": "2026-12-17",
                     "source": "seventh audit, creative session ('from above')", "claim": claim, "verdict": verdict,
                     "evidence": ev, "action": act, "state": state})
        added += 1
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("register rows added:", added, "total:", len(rows))

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    pids = {r["id"] for r in prows}
    if "P26-SOURCE-PDF-OSINT" not in pids:
        prows.append({
            "id": "P26-SOURCE-PDF-OSINT",
            "title": "Obtain the book's source PDF/PostScript and read its metadata: producer, creator, base fonts, kerning",
            "buys": "Every internal channel in this tree is flat, and the seventh audit is right that a file's metadata is a channel the ciphertext does "
                    "not have. A PDF from 2014 names its producer (`/Producer`, `/Creator`), its fonts (`/BaseFont`, subset tags) and its layout, and the "
                    "layout names the tool that made it - a LaTeX/dvips build, a Word export, an Illustrator save, a hand-run PostScript program. From "
                    "there the encoder's language and library follow, and with them the PRNG families worth sweeping. This tree holds **no** PDF of the "
                    "book (four unrelated documents only), so the first half of this item is acquisition, not analysis.",
            "yields_reading": "no",
            "weight": 3,
            "hours": 2.0,
            "hours_basis": "architecture search and download from the archived sites, then one metadata pass; the analysis is minutes once the file is in hand",
            "optimization": [
                "check whether a copy already exists inside any fetched corpus archive before searching the web again",
                "record the file's own SHA-256 and size, so a later reader knows which of several circulating copies was read",
                "run the metadata pass on the images too: TIFF/JPEG EXIF and the PDF's image XObjects carry producer strings as well",
            ],
            "evidence": ["analysis/audit-register.jsonl", "docs/EXTERNAL-AUDIT-BRIEF.md"],
            "probe": "search the archived cicada3301.org and the community mirrors for `liber_primus.pdf` (and any `.ps`), record size and SHA-256, "
                     "and grep the raw bytes for `/Producer`, `/Creator`, `/BaseFont`, `/CreationDate`. 40 minutes. If the producer string is a LaTeX "
                     "or dvips one, the encoder was likely a script and the sweep families narrow accordingly.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("plan rows:", len(prows))

    for lane in ("analysis/audit_register.py", "analysis/build_plan.py", "analysis/build_indexes.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
