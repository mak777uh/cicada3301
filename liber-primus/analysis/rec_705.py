"""Provenance of the F budget: two corpora in one tree, and the gate that caught the collision.

`K-STAT-82` replaces `K-STAT-46` with the pin's numbers (F = 458 of 12 956). This recorder adds the *reason* the old ones differed, because the
reason is a defect of the tree rather than an arithmetic slip: `lane_828` loads the internal master lineage - **13 875 runes, 60 pages** - while
its own docstring says 12 956, and `K-STAT-46` quoted its output as "this transcription". Both numbers are correct for their own object and
neither was labelled with which object it measured, so the collision was invisible until an external reader counted on the pin.

Also repointed: the elephant row `E44` that cites `K-STAT-46`, so the map says which of its numbers the supersession changes.

    python3 analysis/rec_705.py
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
COR = "1. Corpus and transcription"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    shipped = json.load(io.open(os.path.join(HERE, "lane_828_f_rune_budget.json"), encoding="utf-8"))
    pin = json.load(io.open(os.path.join(HERE, "lane_876_anend_convention.json"), encoding="utf-8"))

    once(map_ledger.record_claim, "K-COR-91",
         "Two corpora live in this tree and their counts were not labelled: the pin is 12 956 runes on 55 pages, while lane_828's loader returns "
         "13 875 on 60, and its docstring says 12 956",
         detail="The audit's F count and this tree's differed because they counted different objects, not because either miscounted. `lane_828`'s "
                "artifact records `corpus_runes: %d, pages: %d, F_observed: %d, expected: %s` while the module's own docstring says 'measured here, "
                "on the 12 956-rune corpus' - so the mismatch was invisible from the claim text, and `K-STAT-46` repeated the artifact's numbers as "
                "if they described the pin. On the pin the same quantity is F = %d of %d (expectation %.2f). Both figures are internally correct; "
                "what was missing is the corpus label. Consequence for the tree, and it generalises past this one claim: every count that rests on "
                "a loader must carry the loader's own numbers, and `lane_876` now prints them first for that reason. What it does not affect: the "
                "conclusions on either side - the printed-null carrier is excluded on the pin with at most 52 of 359 suppressions, and on the master "
                "lineage with at most 43."
                % (shipped["corpus_runes"], shipped["pages"], shipped["F_observed"], shipped["expected_per_rune"],
                   pin["F"]["count"], pin["n"], pin["F"]["variants"]["expected uniform 12956/29"]),
         epistemic="established",
         evidence=["analysis/lane_828_f_rune_budget.json", "analysis/lane_876_anend_convention.json"],
         section=COR, lane="876")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for r in erows:
        if r["id"] == "E44":
            r["value"] = ("F = 493 against 478.4 +- 21.5 (z +0.68) **on the 13 875-rune, 60-page master lineage this lane loads**; insertion "
                          "needs 837 (z -16.03); room left for printed nulls at most 43 of 359 suppressions. On the 12 956-rune pin the same "
                          "quantity is 458 against 446.76 (K-STAT-82), so the bound is 52.")
            r["null"] = ("1/29 on the lane's own corpus length (13 875), the unigram chi-square, and the per-page F count; the pin's 12 956 gives "
                         "446.76 and is recorded separately in K-STAT-82")
            r["next"] = ("the same budget applied to silence: if the suppression is a dropped symbol, the corpus is shorter than its plaintext by "
                         "~359 runes, and the only observable that could show it is the page-length distribution against the solved pages' own "
                         "lengths at the alphabet's information rate. Note the provenance: this row's numbers are the master lineage's, superseded "
                         "on the pin by K-STAT-82 / K-COR-91")
            r["notes"] = "repointed after K-STAT-82 superseded K-STAT-46: the numbers are kept, their corpus is now named"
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
