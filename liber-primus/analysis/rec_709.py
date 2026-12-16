"""The journal recount: what was measured and never recorded, and the gate that stops it happening again.

887 JSON artifacts, 660 referenced, **227 orphans in 171 families**. Recovered, they hold coverage rather than findings - about 1.38 billion seeds
screened across generator families, zero hits - with one exception that is worth its own row: a GPU block sweep to 117 964 800 seeds carries a list of
**114 flagged seeds at z 6.0-7.5**, none of which appears anywhere in the ledger. That list was produced and then forgotten.

The gate is the durable part: `check_artifact_claims.py` fails preflight when a result-shaped artifact or any artifact written after today is
unreferenced, with `orphan-exempt.json` holding the 228 pre-gate files and a stated reason for each.

    python3 analysis/rec_709.py
"""
import io
import json
import math
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-794-ORPHAN-RECOVERY"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    orph = json.load(io.open(os.path.join(HERE, "lane_878_orphan_audit.json"), encoding="utf-8"))
    rec = json.load(io.open(os.path.join(HERE, "lane_879_orphan_recovery.json"), encoding="utf-8"))
    gpu = json.load(io.open(os.path.join(HERE, "gpu_block_py27.json"), encoding="utf-8"))
    exempt = json.load(io.open(os.path.join(HERE, "orphan-exempt.json"), encoding="utf-8"))

    screened = sum(r["screened_max"] or 0 for r in rec["rows"])
    flags = gpu.get("flags", [])
    scanned = gpu.get("next", 0)
    exp_max = math.sqrt(2 * math.log(max(scanned, 2)))
    exp_above6 = scanned * 0.5 * math.erfc(6 / math.sqrt(2))

    once(
        map_ledger.record_experiment, EXP,
        question="Which measured artifacts in this tree never became a claim, a map row or an experiment, and what do they contain?",
        method="every analysis/*.json tested against the text of the ledger, the elephant map, the plan, the audit register, the documents and the "
               "recorders; the orphans grouped into families by filename and their quantitative fields read out; a shape heuristic flagging artifacts "
               "whose own keys look like a result; and a preflight gate that fails on any new unreferenced artifact",
        result="%d JSON artifacts, %d referenced, **%d orphans in %d families**, about %.2g seeds of screened coverage between them and **%d files "
               "whose own shape looks like a result**. Aggregate hits across all orphan families: %d. The one item that is not coverage is a GPU block "
               "sweep to %d seeds carrying **%d flagged seeds at z 6.0-7.5**, none of them mentioned anywhere in the ledger."
               % (orph["json_artifacts"], orph["referenced"], orph["orphans"], rec["families"], screened,
                  len(orph["suspicious"]), rec["hits_anywhere"], scanned, len(flags)),
        verdict="pass",
        artifacts=["analysis/lane_878_orphan_audit.py", "analysis/lane_878_orphan_audit.json",
                   "analysis/lane_879_orphan_recovery.py", "analysis/lane_879_orphan_recovery.json",
                   "analysis/check_artifact_claims.py", "analysis/orphan-exempt.json"],
        lane="878")

    once(map_ledger.record_claim, "K-INST-401",
         "The orphan tail of this tree is coverage, not findings: 227 unrecorded artifacts hold about 1.38 billion screened seeds across 171 families "
         "and not one hit, and a preflight gate now makes the omission impossible to repeat",
         detail="The recount the owner asked for, and the answer is reassuring in one direction and not the other. **Coverage:** of %d JSON artifacts, "
                "%d are referenced by a claim, a map row, an experiment, a plan row or a document; the %d others group into %d families, and the largest "
                "carry real sweeps - py27s2_s to 7.2e8 seeds, the gldel and py27del families to 1.4e8 each, glibc to 1.3e8, the PHP eras to 6.3e7 - with "
                "best scores between -4.86 and -4.56 against nulls of about -4.87. Aggregated, they account for roughly %.2g screened seeds and **zero "
                "hits**, so no forgotten find is hidden in them. **What is not reassuring:** they were never recorded, so nobody could have known that. "
                "**The gate.** `check_artifact_claims.py` now runs in preflight and fails when an artifact is unreferenced and either (a) written after "
                "`orphan-exempt.json`, or (b) shaped like a result - keys such as `verdict`, `hit`, `plaintext`, `decode`, `survivor`, `reading`. The "
                "%d pre-gate files are exempted with a reason each, which is a debt rather than a fix, and `K-INST-402` says what the debt hides."
                % (orph["json_artifacts"], orph["referenced"], orph["orphans"], rec["families"], screened, len(exempt["exempt"])),
         epistemic="established",
         evidence=["analysis/lane_878_orphan_audit.json", "analysis/lane_879_orphan_recovery.json",
                   "analysis/check_artifact_claims.py", "analysis/orphan-exempt.json"],
         experiment=EXP, section=INST, lane="878")

    once(map_ledger.record_claim, "K-INST-402",
         "One orphan is not coverage: a GPU sweep to 118 million seeds left 114 flagged candidates at z 6.0-7.5 with no adjudication, and its z cannot "
         "be on a standard-normal scale because a Gaussian max would put 0.1 seeds above 6.0, not 114",
         detail="`gpu_block_py27.json` scanned %d of its space, recorded a best score of %.4f at seed %d, and wrote out %d flags whose z runs from %.1f "
                "to %.1f. None of those seeds appears anywhere in the ledger - checked string by string - so the list was produced and forgotten. Two "
                "things follow, and only one of them is a worry. **The z is mis-scaled, and that is the mundane explanation.** For %d draws a standard "
                "normal maximum sits at sqrt(2 ln N) = **%.2f**, and the expected number of draws above 6.0 is %.1f; observing %d means the z was "
                "standardised against the spread of *single* draws (%s) whose tail is heavier than Gaussian, which inflates every tail value. So the "
                "list is almost certainly a family of best-of-N artifacts, and the same lesson as `K-STAT-70` and audit A5-11. **The worry is "
                "procedural:** a candidate list with no null of the max is unfalsifiable in both directions, and this one sat on disk. The proper test "
                "is cheap for 114 candidates - score them against an empirical maximum null from a matched number of seeds, or fit the upper tail of a "
                "200 000-seed sample and extrapolate - and it is priced as P27."
                % (scanned, gpu.get("best_score", float("nan")), gpu.get("best_seed", -1), len(flags),
                   min(f["z"] for f in flags) if flags else float("nan"), max(f["z"] for f in flags) if flags else float("nan"),
                   scanned, exp_max, exp_above6, len(flags), gpu.get("null_sd")),
         epistemic="bounded",
         evidence=["analysis/gpu_block_py27.json", "analysis/lane_879_orphan_recovery.json"],
         experiment=EXP, section=INST, lane="879")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in erows}
    if "E93" not in ids:
        erows.append({
            "id": "E93", "date": "2026-12-17", "lane": "878",
            "claims": ["K-INST-401", "K-INST-402"], "experiments": [EXP],
            "statistic": "a census of every analysis/*.json artifact against the ledger, map, plan, register, documents and recorders; grouping of the "
                         "unreferenced ones into families with their screened counts and best scores; and a preflight gate on new unreferenced artifacts",
            "value": "887 artifacts, 660 referenced, 227 orphans in 171 families, ~1.38e9 screened seeds between them, 0 hits; the exception is "
                     "gpu_block_py27 with 114 flagged seeds at z 6.0-7.5 over 117 964 800 draws, where sqrt(2 ln N) = 6.10 predicts 0.1 seeds above "
                     "6.0 rather than 114, so its z is standardised against single-draw spread and the list is a family of best-of-N artifacts",
            "null": "not applicable to the census; for the flag list, the Gaussian max expectation sqrt(2 ln N) and the count N*P(z>6) are given as the "
                    "diagnostic, with the correct empirical max-null deferred to P27",
            "argument": "instrument",
            "excludes": ["the worry that forgotten measurements are hiding a reading: the orphan tail aggregates to zero hits over ~1.38e9 seeds",
                         "reading the 114 flagged GPU seeds as candidates until a null of the max is applied"],
            "leaves": ["the adjudication of those 114 seeds, which is a scoring job rather than a sweep (P27)",
                       "the 228 exempted pre-gate artifacts, whose families should be folded into claims or rows rather than left as debt"],
            "bears_on": ["K-STAT-70", "K-INST-331", "E85", "P27"],
            "next": "the gate is live in preflight; the next run of any lane now has to say where its number went"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    pids = {r["id"] for r in prows}
    if "P27-FLAG-LIST-NULL" not in pids:
        prows.append({
            "id": "P27-FLAG-LIST-NULL",
            "title": "Adjudicate the 114 forgotten GPU flags against a null of the maximum, and re-standardise the sweep's z",
            "buys": "A candidate list with no null of the max cannot exclude anything: it is neither a positive nor a negative, and this one has sat "
                    "unrecorded since it was written. The right test is cheap because the candidates are 114 keys and not a space: score them, then build "
                    "the distribution of the *maximum* over a matched number of draws - either empirically from a 200 000-seed sample with an upper-tail "
                    "fit extrapolated to 118 million, or exactly by re-running the same number of null seeds - and ask where 7.5 sits. Whatever the "
                    "answer, the z scale of every GPU sweep in this tree gets corrected once, which is worth more than the list.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 2.0,
            "hours_basis": "114 keys scored is minutes; the tail fit needs a 200 000-seed sample from the same generator, which is the hour",
            "optimization": [
                "reuse the generator and scorer that wrote gpu_block_py27.json rather than reimplementing py27 MT",
                "standardise against the empirical max-null of the same seed count, not against single-draw spread",
                "record the corrected z of the best seed, so the family's status stops depending on the old scale",
            ],
            "evidence": ["analysis/gpu_block_py27.json", "analysis/lane_879_orphan_recovery.json"],
            "probe": "score the top 10 flags and 10 000 random seeds of the same generator, compare the observed maximum against the maximum of the "
                     "10 000, and report the ratio. If the flag is not above the sample's own max, the list dies in 20 minutes.",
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
