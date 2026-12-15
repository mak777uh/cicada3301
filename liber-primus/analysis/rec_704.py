"""The sixth paste: its section 6 checked, and one of our own numbers corrected by it.

The document is the same audit already registered as A5 in sections 1-5; what is new is section 6, the "AN END convention" session. Its core is
already in this ledger from earlier rounds - `K-COR-19`, `K-COR-34`, `K-COR-36`, `K-COR-38` describe the totient keystream and the printed F
exactly as the audit does - so this recorder does three things: it confirms what the audit got right, it supersedes a claim of ours that the audit's
arithmetic exposes as wrong, and it closes the numeric-stream width the audit claims (`K-COR-35` only reached d = 0..3).

  * **F frequency.** The audit's 458 against 446.8 +- 20.8 reproduces exactly from the pin (`lane_876`). Our `K-STAT-46` carries 493 against
    478.4 +- 21.5, which does not reproduce from the pin at all - the implied length is 13 874 runes and the pin is 12 956 - so `K-STAT-82`
    replaces it with the measured numbers. The conclusion survives and gets slightly stronger: the room for a *printed* F carrying suppressions
    falls from 58 to at most 52, i.e. 14 per cent of the 359.
  * **The tail.** AN END carries 2 doublets in 84 positions (2.38 per cent) and PARABLE 1 in 94 (1.06), against 0.664 per cent on the 55 unsolved
    pages and 3.45 on iid. `K-COR-90` records the contrast with its null: the anti-repeat repair is a property of the 2015 unsolved section, not
    of the encoder.
  * **The numeric streams.** `K-STAT-83` runs totient, primes, prime gaps and the cumulative totient through 2 signs, atbash and 31 offsets -
    496 combinations - with the repaired decoder and a 40-draw best-of-grid null. Best corpus -4.7613, null -4.823 with a maximum of -4.7113,
    p 0.10, read ceiling -2.8912.

    python3 analysis/rec_704.py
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
MAP = os.path.join(HERE, "elephant.jsonl")
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
COR = "1. Corpus and transcription"
STAT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-793-ANEND-CONVENTION"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s = json.load(io.open(os.path.join(HERE, "lane_876_anend_convention.json"), encoding="utf-8"))
    F = s["F"]
    tail = s["tail"]
    st = s["streams"]
    pl = s["plant"]

    once(
        map_ledger.record_experiment, EXP,
        question="Does the audit's section 6 reproduce - the F count, the tail's doublet counts, and the wide numeric-stream sweep it claims?",
        method="the pinned corpus recounted for F several ways; the tail slots counted separately (AN END 85 runes, PARABLE 95); and totient, "
               "primes, prime gaps and cumulative totient through both signs, atbash and offsets 0..120 on the unsolved block, scored on the "
               "first 400 runes with lane_859's rune-space model, against a 40-draw best-of-grid null and a planted true-key ceiling",
        result="F: %d of %d (%.4f) against a uniform %s, z +%.2f; the audit's 458 reproduces, our own 493 does not. Tail: AN END %d doublets "
               "of %d (%.4f), PARABLE %d of %d (%.4f), corpus %.5f, iid %.5f. Numeric streams: %d combinations, best %s, null best-of-grid "
               "mean %s and maximum %s, p %s; plant true key %s, plant ciphertext %s."
               % (F["count"], s["n"], F["share"], F["variants"]["expected uniform 12956/29"],
                  (F["count"] - F["variants"]["expected uniform 12956/29"]) / 20.6,
                  tail["slots"][0]["doublets"], tail["slots"][0]["len"] - 1, tail["slots"][0]["share"],
                  tail["slots"][1]["doublets"], tail["slots"][1]["len"] - 1, tail["slots"][1]["share"],
                  tail["corpus_doublet_share"], tail["iid_expectation"],
                  st["grid"], st["top"][0]["score"], st["null_best_of_grid_mean"], st["null_best_of_grid_max"], st["p_upper"],
                  pl["score_true_key"], pl["score_ciphertext"]),
        verdict="pass",
        artifacts=["analysis/lane_876_anend_convention.py", "analysis/lane_876_anend_convention.json"],
        lane="876")

    once(map_ledger.record_claim, "K-STAT-82",
         "The block carries 458 F runes against a uniform 446.76: the audit's count is right, our own 493 was not reproducible from the pin, and "
         "the room for a printed null stays at 14 per cent of the suppressions",
         detail="The audit worked with '458 against 446.8 +- 20.8' and this tree's `K-STAT-46` with '493 against 478.4 +- 21.5'. The pin decides: "
                "`lane_876` counts 458 F of 12 956 (3.535 %), uniform expectation 446.76, sd 20.6, z +0.55 - the audit's numbers to the digit. Our "
                "493 cannot be reproduced on the pin at all, and its expectation of 478.4 implies a corpus of 13 874 runes, which the pin is not; "
                "that claim was written from a longer transcription and its arithmetic was never re-checked against the pin. **The conclusion is "
                "untouched and slightly stronger.** The printed-interrupter model needs one extra F per suppressed repeat - 837 of them - and at "
                "two sigma above 458 the corpus allows at most 52, which is 14 per cent of the 359 suppressions rather than the 16 per cent the old "
                "number allowed. So the documented null is still excluded as the carrier of the deficit at better than z -16, and the invisible "
                "classes (a symbol dropped rather than printed) remain what the deficit can be hiding in. What this episode is worth: a claim whose "
                "conclusion survived while its two numbers were wrong is exactly the failure mode the tree's own rules are supposed to catch, and it "
                "took an external reader with a different corpus to catch this one.",
         epistemic="established",
         evidence=["analysis/lane_876_anend_convention.py", "analysis/lane_876_anend_convention.json"],
         experiment=EXP, section=STAT, lane="876", supersedes="K-STAT-46")

    once(map_ledger.record_claim, "K-COR-90",
         "The anti-repeat repair belongs to the 2015 unsolved section only: AN END carries 2.38 per cent doublets and PARABLE 1.06, against 0.664 "
         "on the 55 unsolved pages",
         detail="The audit's sharpest structural observation, measured here on the transcription itself. The two solved tail slots hold 2 doublets in "
                "84 positions (2.38 %) on AN END and 1 in 94 (1.06 %) on PARABLE, while the 12 956 runes carry 86 in 12 955 = 0.664 % against an "
                "iid expectation of 3.45 %. So the encoder that produced pages 1-55 suppressed repeats and the one that produced the tail did not - "
                "`K-COR-36` says as much for AN END from the encipherment side, and this puts the two shares side by side with the unsolved block's. "
                "Consequence for the file: the deficit is a property of the *section*, not of the project's tooling or of the accounting, and it "
                "rules out reading the tail as a calibration sample for the filter. What it does not say: why the section changed, or whether the "
                "same encoder was used with a different setting - the tail is 180 runes and two doublets, which is a share, not a mechanism.",
         epistemic="established",
         evidence=["analysis/lane_876_anend_convention.py", "analysis/lane_876_anend_convention.json"],
         experiment=EXP, section=COR, lane="876")

    once(map_ledger.record_claim, "K-STAT-83",
         "The totient/primes/phi/gaps family is closed on the unsolved block at every offset 0-120, both signs and atbash, with the best of 496 "
         "combinations inside its own best-of-grid null",
         detail="`K-COR-35` tested the AN END generator's own variants only to d = 0..3; the audit reports a wider sweep and this lane earns the width. "
                "Four fields - the totients of the primes, the primes themselves, the prime gaps, and the cumulative totient - through c - k and "
                "c + k, plain and atbash, at offsets 0, 4, ..., 120 as one continuous stream through the block: 496 combinations. Best corpus "
                "-4.7613 (gaps, sign +, offset 88), and 40 random keystreams through the identical grid reach -4.823 on average with a **maximum of "
                "-4.7113**, i.e. the null's best is better than the corpus's best, p 0.10. The read ceiling is -2.8912, the planted true key scored "
                "on the solved plaintext, so the gap to anything readable is 1.9 nats per rune. The family is therefore closed at this width, and "
                "the numbers are on the record so the next reader does not re-derive the grid.",
         epistemic="bounded",
         evidence=["analysis/lane_876_anend_convention.py", "analysis/lane_876_anend_convention.json",
                   "analysis/lane_859_repaired_read.py"],
         experiment=EXP, section=STAT, lane="876")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A5-17", "the AN END page is c = p + (q_i - 1) mod 29 over consecutive primes, with a plaintext F written literally and consuming no prime",
         "confirmed, and already in this ledger before the audit", "K-COR-19, K-COR-34, K-COR-38 describe the same construct from the encipherment side; "
         "lane_876 reproduces the corpus counts that go with it", "no change; the audit's reproduction is independent corroboration", "closed"),
        ("A5-18", "the anti-repeat filter is a property of the 2015 unsolved section only: AN END 2 doublets in 84 positions, PARABLE 1 in 94",
         "confirmed to the digit", "lane_876: 2/84 = 2.38 % and 1/94 = 1.06 % against 0.664 % on the 55 unsolved pages and 3.45 % iid; recorded as "
         "K-COR-90", "the contrast is now a claim with its null, and it rules out the tail as a calibration sample", "closed"),
        ("A5-19", "the totient/primes/phi/gaps/cumulative family is negative on pages 0-55 at offsets 0-120, both signs, plain and atbash, including a "
         "continuous cross-page stream",
         "confirmed, and wider than our own claim reached", "K-STAT-83: 496 combinations, best -4.7613 against a 40-draw best-of-grid null of -4.823 "
         "(maximum -4.7113), p 0.10, read ceiling -2.8912; `K-COR-35` had only d = 0..3", "the width is now measured here rather than taken on "
         "trust", "closed"),
        ("A5-20", "F is 458 against 446.8 +- 20.8 and the room for printed nulls is at most about 50 runes",
         "confirmed, and it corrects our own claim", "lane_876 counts 458 of 12 956, expectation 446.76, z +0.55 - the audit's numbers exactly. Our "
         "K-STAT-46 carried 493/478.4, implying a 13 874-rune corpus, which the pin is not", "K-STAT-82 supersedes K-STAT-46; the bound tightens to "
         "52, i.e. 14 % of 359", "closed"),
        ("A5-21", "field state: seed 35563892 is noise, Py2.7-MT pair/keyskip2 covered with 0 finds, keyskip1 parked at 44.14 %, bash $RANDOM / Perl "
         "5.14 / TeX LCG byte-exact engines built but with zero coverage",
         "accepted as external state; only the seed adjudication is checkable here", "K-EX-49 records the same seed as a noise crosser by an "
         "independent route, which is one point of agreement; the coverage numbers are theirs and are not re-run in this tree",
         "recorded as external; the zero-coverage generators are priced in P25", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A5", "audit_date": "2026-12-17",
                     "source": "sixth paste of the same audit, section 6 (AN END convention session)", "claim": claim,
                     "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in erows}
    if "E90" not in ids:
        erows.append({
            "id": "E90", "date": "2026-12-17", "lane": "876",
            "claims": ["K-STAT-82", "K-COR-90", "K-STAT-83"], "experiments": [EXP],
            "statistic": "the F count on the pin, several ways; per-slot doublet counts in the 180-rune tail; and the totient / primes / gaps / "
                         "cumulative-totient family through both signs, atbash and 31 offsets on the unsolved block, with a best-of-grid null and a "
                         "planted true-key ceiling",
            "value": "F 458 of 12 956 (3.535 %) against 446.76 uniform, z +0.55; AN END 2 doublets of 84 (2.38 %), PARABLE 1 of 94 (1.06 %), "
                     "corpus 0.664 %, iid 3.45 %; numeric grid 496 combinations, best -4.7613 against null best-of-grid -4.823 (max -4.7113), "
                     "p 0.10, read ceiling -2.8912",
            "null": "the uniform marginal for F, the iid doublet rate 1/29 for the tail, and 40 random keystreams through the identical numeric grid",
            "argument": "statistics",
            "excludes": ["the documented printed null F as the carrier of the doublet deficit (at most 52 of 359 suppressions)",
                         "the totient / primes / gaps / cumulative family at offsets 0-120 in either sign",
                         "reading the solved tail as a calibration sample for the repair, since the repair is absent there"],
            "leaves": ["why the 2015 section changed pipeline, which two doublets in 180 runes cannot answer",
                       "a symbol dropped rather than printed, which never enters the marginal"],
            "bears_on": ["K-STAT-46", "K-COR-19", "K-COR-34", "K-COR-36", "K-COR-35", "K-COR-38"],
            "next": "the arithmetic of every claim written before the pin should be re-derived on the pin: this one was wrong for a month while its "
                    "conclusion held"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    pids = {r["id"] for r in prows}
    if "P25-CHEAP-GENERATOR-RESIDUE" not in pids:
        prows.append({
            "id": "P25-CHEAP-GENERATOR-RESIDUE",
            "title": "Clear the generators whose whole seed space is 2^15 or a few million: bash $RANDOM, TeX's LCG, Perl 5.14, and the small "
                     "string-seeded residues",
            "buys": "The audit reports byte-exact engines for bash $RANDOM, Perl 5.14 and the TeX LCG with **zero coverage** in its own tree, and this "
                    "tree's generator family (`K-STAT-73`, 72 variants across 18 families) did not include them either. bash $RANDOM is 32 768 seeds "
                    "- a minute of work at the sieve - and the audit's own note says so. That is the cheapest remaining closed-form space in the "
                    "file: whole, small, and named.",
            "yields_reading": "maybe",
            "weight": 2,
            "hours": 3.0,
            "hours_basis": "three seed spaces of 2^15 to 2^32 with the existing sieve; only the Perl port needs an engine written in C-like style",
            "optimization": [
                "run the sieve first and the full read only on survivors, as K-STAT-72 requires",
                "reuse lane_861's family harness so each generator carries plant, null and read length automatically",
                "for Perl 5.14 use its documented drand48, not a reimplementation of rand()",
            ],
            "evidence": ["analysis/lane_861_new_families.py", "analysis/lane_876_anend_convention.json",
                         "analysis/audit-register.jsonl"],
            "probe": "sweep bash $RANDOM's 32 768 seeds through the alphabet-correct sieve and report the best of them against a same-size null. "
                     "If the best is inside the null the space is closed for the price of a compile. 25 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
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
