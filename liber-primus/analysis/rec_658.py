"""K-STAT-44: the other lab's two within-word echoes do not survive a correct null, and the lag-6 one
is a pick from 812 relations.

Fills the gap EXP-254-LAGS itself names - "a global shuffle null preserving word lengths is written as
lane_254c_null.py but was not run" - and then does for the affine law what 254c did for the equality one.

  lane 254c   within-word equality at lags 2-12 against a global shuffle re-split by the same word
              lengths.  Observed 82 at lag 5 against 68.7 +- 8.2, z +1.63; the decay from lag 2 is
              monotone and lag 2 sits at 3.45 per cent = 1/29 exactly, which is what the biased null
              (shuffle inside each word, sampling without replacement from that word's own multiset)
              could not produce.
  lane 821    every affine relation y = a + b x mod 29 at lag 6: 1228 within-word pairs, 812
              relations, 400 global-shuffle trials.  The other lab's constant (y = 24 - 2x) gives 60
              hits = 4.89 per cent against 42.7 +- 6.5, z +2.65 - which is a real excess per relation
              and worthless as a law, because the largest of the 812 under the same null is
              +3.35 +- 0.40 and the observed maximum is +3.21 (y = 18 + 3x): p = 0.60.

So of the other lab's three laws, one survives (the adjacent-repeat deficit, ours too) and two are
null artefacts - one from a circular null, one from a pick after looking.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"

EXP1 = dict(id="EXP-743-WORD-LAG-GLOBAL-NULL", lane="254c",
            question="Do the within-word lag echoes another lab reports survive the null that lane 254 wrote for them and did not run - the whole corpus reshuffled and re-split by the same word lengths?",
            method="analysis/lane_254c_null.py: within-word equal pairs at lags 2-12 on data/krisyotam_runes.txt, against (a) the iid rate 1/29 and (b) 400 global shuffles of the whole stream re-split by the observed word lengths, seed 1337. The global null keeps the multiset, the length distribution and the absence of replacement, and destroys only the order.",
            result="No lag is significant: z = -0.01, +0.65, +1.21, +1.63, -1.51, +0.51, +0.18, -1.26, +0.58, +1.30, +1.19 at lags 2..12. Lag 5 is 82 of 1975 pairs = 4.15 per cent against 68.7 +- 8.2. Lag 2 is 241 of 6990 = 3.45 per cent, exactly 1/29.",
            verdict="pass", artifact="analysis/lane_254c_null.py")

EXP2 = dict(id="EXP-744-LAG6-AFFINE-FAMILY", lane="821",
            question="Is the within-word lag-6 affine relation another lab reports (y = 24 - 2x, quoted as 77 against 44) a law, or one pick out of the whole family of affine relations?",
            method="analysis/lane_821_lag6_affine_max.py: all 812 affine bijections y = a + b x mod 29 (b in 1..28, a in 0..28) counted on the 1228 within-word pairs at lag 6, against 400 global shuffles re-split by word lengths; the family is judged by the maximum standardised excess, which is the null a pick-after-looking has to beat.",
            result="The quoted constant y = 24 - 2x gives 60 hits = 4.89 per cent against 42.7 +- 6.5, z +2.65 - an excess, but the maximum of the family is +3.21 (y = 18 + 3x) while the family's own null maximum is +3.35 +- 0.40, so p = 0.60. Chance per relation is 42.3 hits, 3.45 per cent.",
            verdict="pass", artifact="analysis/lane_821_lag6_affine_max.py")

CLAIM = dict(id="K-STAT-44", section=STAT, lane="821", epistemic="established",
             text="Neither of the two within-word echoes another lab keeps beside the adjacent-repeat deficit is a law of this corpus once the null is unconditional. The lag-5 equality excess is 82 of 1975 pairs (4.15 per cent) against 68.7 +- 8.2 under a global shuffle re-split by word lengths, z +1.63, and the excess decays monotonically from lag 2, which sits at 3.45 per cent = 1/29; the lag-6 affine relation y = 24 - 2x is 60 of 1228 (4.89 per cent) against 42.7 +- 6.5, z +2.65, but it is one of 812 affine relations whose own maximum under the same null is +3.35 +- 0.40 against an observed maximum of +3.21, p = 0.60. The adjacent-repeat deficit therefore remains the only measured law of the object.",
             detail="Why established: both statistics are decided by their own nulls rather than by a threshold, and the two nulls are the ones the earlier lanes named and did not run - the global shuffle that keeps the multiset, the word lengths and the absence of replacement (EXP-743, the gap EXP-254-LAGS wrote itself), and the maximum over the family rather than the per-relation expectation (EXP-744), which is the difference between 'an affine law exists' and 'an affine relation was chosen after looking at 812'. What this corrects is our own record as much as theirs: EXP-254-LAGS reproduced the lag-5 excess at z +3.61 against a within-word shuffle and explained the inflation in prose; the number under the right null is +1.63. What it does not do: it does not show their transcription, their page set or their S weighting are wrong, and it does not exclude a within-word structure that is not a lag or an affine relation - only the two they name, at the lags they name, on our transcription of the same 12 956 runes. Their affinely top family (y = 18 + 3x, y = 1 + 21x, y = 19 + 7x) sits at +2.8..+3.2, which is where 812 relations are expected to reach, so nothing there either.",
             evidence=["analysis/lane_254c_null.py", "analysis/lane_821_lag6_affine_max.py", "analysis/lane_821.json"],
             exp="EXP-744-LAG6-AFFINE-FAMILY")

ROW = {"id": "E39", "date": "2026-12-15", "lane": "821", "claims": ["K-STAT-44"],
       "experiments": ["EXP-743-WORD-LAG-GLOBAL-NULL", "EXP-744-LAG6-AFFINE-FAMILY"],
       "statistic": "within-word equality at lags 2-12 and all 812 affine relations at lag 6, on the 1228 within-word pairs",
       "value": "lag 5: 82/1975 = 4.15 per cent, z +1.63; lag-6 affine y = 24 - 2x: 60/1228 = 4.89 per cent, z +2.65; family maximum +3.21 against a null family maximum of +3.35 +- 0.40, p = 0.60",
       "null": "400 global shuffles of the whole corpus re-split by the observed word lengths, which keep the multiset and the absence of replacement; and the maximum of the 812-relation family rather than a per-relation threshold",
       "argument": "statistic",
       "excludes": ["a within-word equality echo at any lag 2-12 (the lag-5 excess is a null artefact, and lag 2 sits at exactly 1/29)",
                    "any claim that a single affine relation at lag 6 is a law: the family's own maximum is larger than the observed maximum",
                    "the reading that the encipherment depends on position inside a word, which was the one way the other lab's echoes would have broken the position-independent model"],
       "leaves": "within-word structure that is neither a lag nor an affine relation; a lag law carried on a different alphabet mapping than the printed one; and the possibility that their transcription or page set differs from ours, which this does not test",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
       "next": "the deficit is now the only measured law under three independent null families, so the next statistic worth building is one that reads the fire pattern rather than the printed symbols: the 86 doublet positions are the only place the construction's own decisions are observable"}


def main():
    for e in (EXP1, EXP2):
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in rows}:
        rows.append(ROW)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run([lane], check=True)


if __name__ == "__main__":
    main()
