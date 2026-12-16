"""The two submissions that were waiting on a decision are sent: C19 on #45 with the checker output, C5b on #30 with its measured negative.

Both were external actions and both were authorised before this file was written. What it records is provenance only - no new measurement - because the thing a
ledger cannot otherwise say is that a claim has left the tree. `K-EXT-33` names what was posted and where, and the two rows that said "not yet submitted" now say
what they are waiting for instead: a sealed seed from the maintainer for C19, and nothing for C5b, which was already crossed by someone else and is offered as a
data point about a statistic family.

    python3 analysis/rec_722.py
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
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
C19_URL = "https://github.com/Dukotah/cicada3301/issues/45#issuecomment-7777638169"
C5B_URL = "https://github.com/Dukotah/cicada3301/issues/30#issuecomment-7777645068"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    once(map_ledger.record_claim, "K-EXT-33",
         "both tier submissions are sent: C19 on issue #45 with the full checker output at seed 3301 (six of six targets, 48/48 and 64/64 five times) and C5b on "
         "issue #30 as a measured negative (dispersion statistic, power 0.550 at 48 blocks and 0.350 at 16)",
         detail="**C19 (#45).** Claimed the four targets the issue still lists as open and reported the agreement on all six, since the checker runs them together. "
                "The posted run is at seed 3301 with `sha256[:16] 6704761b3cbf8260`, 48/48 on the complete autokey space of `R11-N1-NUMBER-CHANNEL` and 64/64 on each "
                "of the other five, zero disagreements, exit 0 - so finish line (b) is not triggered and this is not a spec-ambiguity report either. The message "
                "says plainly what the check does not cover (the adjudicator, the null and the beam above the decrypt) and offers to push a single-file branch "
                "against a fresh fork if they want the source in-tree rather than linked. What is left is theirs: post `sha256(seed)` and the sealed run. **C5b "
                "(#30).** Offered the doublet-site dispersion statistic as a family that fails, with both block scales, the Wilson intervals, and the diagnostic "
                "reading - coarser is monotonically worse, so a fixed-block statistic is the wrong shape and a smoothed-rate scan is the next thing to try. Said "
                "explicitly that two statistics are not the pre-registered battery of ten that the bound direction asks for. **What this buys the tree:** the two "
                "rows that said 'not yet submitted' now say what they wait for, and a future pass does not have to reconstruct whether anything was ever sent.",
         epistemic="established",
         evidence=["analysis/c19_second_impl_mak.py", "analysis/c19_run_seed3301.txt",
                   "analysis/c5b_dispersion_stat.py", "analysis/c5b_run_seed3301.txt"],
         section=EXT, lane="722")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A15-01", "the C19 result is worth submitting on #45",
         "**submitted, and the only thing left is their sealed seed**",
         "K-EXT-33: six of six targets at 100 per cent, 48/48 on the whole autokey space, posted with the checker output at %s" % C19_URL,
         "wait for `sha256(seed)`, then run the checker at that seed and post the output in the same thread", "open"),
        ("A15-02", "the C5b dispersion statistic is a crossing candidate",
         "**no: it is a measured dead end for a fixed-block statistic, and it was posted as one**",
         "K-EXT-33: power 0.550 at 48 blocks and 0.350 at 16, false-win 0.000, against a bar of 0.80, at %s" % C5B_URL,
         "the shape of the instrument is the finding: a smoothed-rate scan at the session scale, with its bandwidth chosen and reported, is the next attempt",
         "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A15", "audit_date": "2026-12-17",
                     "source": "eighteenth pass, the two tier submissions sent",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E105" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E105", "date": "2026-12-17", "lane": "722",
            "claims": ["K-EXT-33"], "experiments": ["EXP-802-C19-SECOND-IMPL", "EXP-803-C5B-GATE-ATTEMPT"],
            "statistic": "provenance: what was posted to which thread, with which seed and which numbers",
            "value": "C19 on #45: six of six targets, 48/48 and 64/64 five times, seed 3301 (sha256[:16] 6704761b3cbf8260), exit 0. C5b on #30: dispersion power "
                     "0.550 at 48 blocks and 0.350 at 16, false-win 0.000, bar 0.80",
            "null": "not applicable: no new measurement in this row",
            "argument": "provenance",
            "excludes": ["the reading of C19 as unsent work", "the reading of C5b's dispersion statistic as an open candidate"],
            "leaves": ["the sealed-seed run of C19, which needs their `sha256(seed)` first",
                       "a smoothed-rate instrument at the session scale for the T7 mechanism question"],
            "bears_on": ["K-EXT-32", "K-STAT-92", "A12-02"],
            "next": "poll #45 for a sealed seed; if one appears, run `c19_second_impl.py` with it and post the output"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(["python3", "analysis/probe.py", "--id", "P37-C19-SUBMIT", "--outcome", "needed",
                    "--note", "sent: the checker output at seed 3301 is posted on #45 with the four open targets claimed, and the message says what the check does "
                              "not cover. What remains is not ours to do - the maintainer posts sha256(seed) and the sealed run follows (K-EXT-33)"], check=False)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
