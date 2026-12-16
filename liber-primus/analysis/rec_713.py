"""P27 executed: the 114 forgotten GPU flags were never adjudicated, and now they are - and they are null samples.

`analysis/gpu_block_py27.json` is the residue of a CPython-2.7 MT sweep that was stopped after 117 964 800 seeds: 114 "flags at z > 6.0" plus a best seed
(6 433 361) at score -4.0754, z +7.50, all under the *old* null (-4.6564 +- 0.0774) and the *old* scorer. Nothing downstream ever touched them, because
the sweep was abandoned when the scorer changed and the null moved. That is exactly the class of finding this tree must not carry silently: it looks
like 114 candidates and it is one line of arithmetic away from being dismissed or believed.

`lane_flags_readjudicate.py` was written for this and never run. Run now, with the corrected scorer (both refusal variants representable), the null
re-measured at every length in the same process, and the adjudication rule the tree already uses: a candidate is a hit only if its z **grows** with
length, because that is the property a true key has. Result: the best of the 115 seeds reaches z +5.62 at n = 240 and +0.44 at n = 1200. Every one of
them decays. None is within two sigmas of the 7.75 bar. The old +7.50 was the maximum of a fixed-length statistic standardised against a null computed
for a different instrument, which is the failure mode this project keeps re-learning.

    python3 analysis/rec_713.py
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
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-798-FLAG-READJUDICATION"
ART = ["analysis/lane_flags_readjudicate.py", "analysis/lane_flags_readjudicate.json", "analysis/gpu_block_py27.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_flags_readjudicate.json"), encoding="utf-8"))
    nl, rows = d["null"], d["rows"]
    best = max(rows, key=lambda s: rows[s]["240"])
    grow = max(d["growth_240_to_1200"].items(), key=lambda kv: kv[1])

    once(
        map_ledger.record_experiment, EXP,
        question="Are the 114 flags the stopped CPython-2.7 MT sweep left behind real candidates, or null samples that outlived the instrument that "
                 "produced them?",
        method="the 115 seeds (114 flags plus the run's best) re-scored under the corrected scorer at n = 240, 600 and 1200, with the null "
               "re-measured at every length in the same process (64 random keys each) and the adjudication rule that a candidate must grow with "
               "length; the 7.75 bar at 2**32 is carried as the fixed reference",
        result="Nulls %+.4f/%.4f, %+.4f/%.4f, %+.4f/%.4f at n = 240/600/1200. Best candidate seed %s: z %+.2f at 240, %+.2f at 600, %+.2f at 1200 - it "
               "decays by %.2f sigmas. Largest growth over the whole list is %+.2f (seed %s), nowhere near the +1.0 that would accompany the bar. No "
               "candidate clears 7.75: the list is null samples under the corrected instrument as well."
               % (nl["240"]["mean"], nl["240"]["sd"], nl["600"]["mean"], nl["600"]["sd"], nl["1200"]["mean"], nl["1200"]["sd"],
                  best, rows[best]["240"], rows[best]["600"], rows[best]["1200"],
                  rows[best]["600"] - rows[best]["240"], grow[1], grow[0]),
        verdict="pass",
        artifacts=ART,
        lane="90")

    once(map_ledger.record_claim, "K-STAT-88",
         "The 114 forgotten GPU flags are null samples: re-scored under the corrected instrument their z decays with length (best +5.62 at n = 240 "
         "to +0.44 at n = 1200) and none is near the 7.75 bar - the old +7.50 standardised a fixed-length maximum against a different instrument's null",
         detail="The sweep stopped at 117 964 800 of 2**32 seeds with 114 flags above z 6.0 and a best seed 6 433 361 at -4.0754, z +7.50, against "
                "the null of the day (-4.6564 +- 0.0774) and the scorer of the day, which could not represent both refusal variants. Since then the "
                "scorer changed, the null moved to -4.1488 +- 0.0820, and an exponential-tail measurement fixed the bar at **7.75** for 2**32. "
                "Re-scored now at three lengths with the null measured in the same process: at n = 240 the best of the 115 seeds sits at **z +5.62**, at "
                "n = 600 at **+0.33**, at n = 1200 at **+0.44** - a decay of 5.2 sigmas, which is the signature of a fluctuation and the opposite of the "
                "signature of a key. Across the whole list the largest gain from n = 240 to n = 1200 is **+1.47**, nowhere near enough to lift anything "
                "to the bar, and nothing clears 7.75. So the 114 flags are closed as null samples, and the two numbers that made them look alive - "
                "z +7.50 and '114 of them' - are the same artefact seen twice: a maximum of a fixed-length statistic, standardised against a null "
                "computed for a different instrument.",
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=STAT, lane="90")

    once(map_ledger.record_claim, "K-INST-406",
         "A list of exceedances at one length is not evidence: the 114-flag residue is the concrete case where a fixed-length maximum survived a "
         "change of instrument, and the only test that settled it was re-scoring at three lengths and asking whether z grows",
         detail="The number of candidates was itself misleading: 114 seeds above z 6.0 sounds like a population, but they were counted against a null "
                "whose scale no longer applies, so their count carried no information about the corpus. What carried information was the shape of each "
                "seed's score as the block lengthens. The measurement: best seed %s goes z %+.2f -> %+.2f -> %+.2f for n = 240/600/1200, and the "
                "largest growth in the list is %+.2f. The rule this makes mechanical, for any future sweep: a flag list is a to-do item, not a result, "
                "and it must be re-scored under the current instrument at more than one length before anything is said about it."
                % (best, rows[best]["240"], rows[best]["600"], rows[best]["1200"], grow[1]),
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=INST, lane="90")

    rows_reg = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows_reg}
    if "A8-12" not in have:
        rows_reg.append({
            "id": "A8-12", "audit": "A8", "audit_date": "2026-12-17",
            "source": "tenth pass, P27 executed (the forgotten GPU flag list)",
            "claim": "the 114 flags the stopped py27 run left at z > 6.0 are candidates that outlived their instrument and should be adjudicated",
            "verdict": "**adjudicated: all null samples**",
            "evidence": "K-STAT-88: re-scored under the corrected scorer at n = 240/600/1200 the best seed goes z +5.62 -> +0.33 -> +0.44, the largest "
                        "growth in the list is +1.47, and nothing approaches the 7.75 bar",
            "action": "closed; the list is a to-do item that is now done, and K-INST-406 makes re-scoring a flag list before believing it mechanical",
            "state": "closed"})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows_reg:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E97" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E97", "date": "2026-12-17", "lane": "713",
            "claims": ["K-STAT-88", "K-INST-406"], "experiments": [EXP],
            "statistic": "the 115 seeds of the stopped CPython-2.7 MT sweep re-scored under the corrected scorer at n = 240, 600 and 1200, each with a "
                         "null of 64 random keys measured in the same process, and the growth of z between the shortest and longest block",
            "value": "best seed 6433361-line candidate: z +5.62 (n=240), +0.33 (600), +0.44 (1200); largest growth +1.47; nothing within two sigmas of "
                     "the 7.75 bar at 2**32",
            "null": "64 random keys per length, measured in the same process and at the same length as the candidates, so the standardisation cannot "
                    "drift from the score it is applied to",
            "argument": "statistics",
            "excludes": ["the 114 flags from the stopped py27 run as candidates at all, under the corrected instrument",
                         "the reading of '114 seeds above z 6' as a population of near-hits"],
            "leaves": ["the remaining 4.18 billion seeds of that keyspace, which is P10's territory and needs the device the row is written for"],
            "bears_on": ["K-STAT-86", "K-INST-404"],
            "next": "the keyspace itself is untouched by this; what is closed is the claim that the part of it already swept produced candidates"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(["python3", "analysis/probe.py", "--id", "P27-FLAG-LIST-NULL", "--outcome", "retired",
                    "--note", "run and answered: under the corrected scorer the 115 seeds decay with length (+5.62 -> +0.44) and none clears the 7.75 "
                              "bar, so the adjudication is a negative and the row is done (K-STAT-88)"], check=False)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
