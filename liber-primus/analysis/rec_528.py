"""File the coverage table, and correct the scope of my own glibc claim, which the table itself exposed."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-552-GENERATOR-COVERAGE-TABLE", lane="549",
         question="Six generator families are closed across six claims and two artifacts. The tenth intake's useful "
                  "recommendation is that a scattered closure is how a family gets re-swept. Can the closures be put in "
                  "one table generated from the live grid rather than written by hand?",
         method="Read analysis/lane_520_families.json's own scan dictionary - 648 cells, each carrying its family, "
                "variant, page, seed, plant score, plant recovery and gap - and emit docs/GENERATOR-COVERAGE.md with a row "
                "per family-variant pair: cell count, distinct seeds, pages, gap minimum and median, weakest plant in the "
                "row, owning claim, and the bound that row does not cover.",
         result="648 cells over 12 family-variant pairs and 54 pages. Closest any cell comes to its own plant: 1.9905 nats "
                "(java/redraw, page 65); median 2.3429. Weakest plant anywhere 0.9587. Six families verified against "
                "external authorities before counting. The table also exposed an error in one of this map's own claims: "
                "the grid's seeds are page-derived, not the 0-5 a lane_543-style sweep uses - 101 distinct over 108 glibc "
                "cells, and seed 1 never appears - so K-INST-206's statement that the grid is 594 distinct cells is wrong "
                "about the grid and is superseded by K-INST-212.",
         verdict="pass", artifact="docs/GENERATOR-COVERAGE.md"),
    dict(id="EXP-553-GLIBC-SCOPE-CORRECTION", lane="549",
         question="K-INST-206 asserted that 'every glibc grid labelled seeds 0-5 enumerates five distinct keys, and the "
                  "648-cell generator grid is 594 distinct cells'. Does the grid actually enumerate seeds 0-5?",
         method="Count the distinct seed values in the live grid's glibc cells, and the cells at seed 0 and seed 1.",
         result="108 glibc cells, 101 distinct seeds, all of them page-derived (page 16 -> seed 4, page 17 -> 971, page 18 "
                "-> 47, ...). Seed 1 does not occur at all and seed 0 occurs in one cell, so no pair of grid cells "
                "collapses: the grid is 648 distinct keys as counted, and the collision does not touch it. What it does "
                "touch is any lane that enumerates small integers explicitly - the joint-cursor read's seeds 0-2, where "
                "the six cells are five keys - which is where the defect was actually observed.",
         verdict="pass", artifact="analysis/lane_520_families.json"),
]

CLAIMS = [
    dict(id="K-INST-211", section="5. External keys and the string-seed class", lane="549", epistemic="established",
         text="The six generator closures are one generated table, not six records: 648 cells over 12 family-variant pairs "
              "and 54 pages, closest cell 1.9905 nats from its own plant (java/redraw, page 65), median 2.3429, weakest "
              "plant 0.9587, with every family verified against an external authority before its cells were counted. "
              "docs/GENERATOR-COVERAGE.md is built from the live grid by analysis/lane_549_coverage_table.py, so a "
              "reader cannot reopen a cell without seeing that it is closed and what its bound is.",
         detail="Generated rather than written, because the hand-kept version of this information is what drifted before: "
                "the map has had a stale solver-facing document and a stale summary in the same fortnight. The table also "
                "carries the bounds inline - glibc's five-keys-not-six, mt19937's single twist, py27's seeding vintage, "
                "drand48's 32-bit mask, ANSI's verified recurrence - and a final section naming the two axes it does not "
                "cover: the corpus seed catalogue (6 408 cells over 89 evidenced seeds) and the joint-cursor body read.",
         evidence=["docs/GENERATOR-COVERAGE.md", "analysis/lane_549_coverage_table.py",
                   "analysis/lane_520_families.json", "analysis/lane_520b_familycheck.json"],
         exp="EXP-552-GENERATOR-COVERAGE-TABLE"),
    dict(id="K-INST-212", section="5. External keys and the string-seed class", lane="549", epistemic="established",
         text="Corrected scope of the glibc seed collapse: srandom(0) is srandom(1), but the 648-cell generator grid is not "
              "affected by it, because the grid's seeds are page-derived - 101 distinct values over 108 glibc cells, with "
              "seed 1 absent and seed 0 present once - so the grid is 648 distinct keys, not 594. The collapse is real for "
              "lanes that enumerate small integers explicitly: the joint-cursor read's seeds 0-2 give five distinct keys "
              "out of six cells.",
         detail="This corrects a claim of mine filed one turn earlier, and the correction came from the coverage table "
                "that this same turn generated - which is the argument for generating such tables rather than writing "
                "them. The underlying fact is unchanged and still verified against libc through ctypes: srandom(0) and "
                "srandom(1) produce bit-identical streams. What was wrong was the reach I gave it. Kept as a supersede "
                "rather than an edit, so the shape of the mistake stays visible: a true measurement, applied to a grid "
                "whose seed field had never been read.",
         evidence=["analysis/lane_520_families.json", "docs/GENERATOR-COVERAGE.md"],
         exp="EXP-553-GLIBC-SCOPE-CORRECTION", supersedes="K-INST-206"),
]


def main():
    have = ids()
    for e in EXPERIMENTS:
        if e["id"] in have:
            print("present", e["id"])
            continue
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", str(e["lane"])], check=True)
        print("recorded", e["id"])
    for c in CLAIMS:
        if c["id"] in have:
            print("present", c["id"])
            continue
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", str(c["lane"]),
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        if c.get("supersedes"):
            cmd += ["--supersedes", c["supersedes"]]
        subprocess.run(cmd, check=True)
        print("recorded", c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
