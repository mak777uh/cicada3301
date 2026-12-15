"""The survivors are exchangeable, so the suppression is blind - which settles what kind of channel the corpus is.

The object has one parameter now, and the question the map leaves open is what the suppression *is*. Two constructions produce a one-parameter
deficit and they differ in the only place the survivors are visible:

  blind     the repair fires on something that knows only the printed neighbour: the survivors are exchangeable with random sites;
  informed  the repair fires according to the rune, the position in the word, or the page: the survivors carry that structure, and the corpus
            would then have a channel about the plaintext beyond the count.

Three exchangeability tests, each with its own exposure. Rune identity: chi-square over 29 bins against how often each rune occurs at all.
Position in the word: first pair, interior, last pair, against the pair counts - and scaled to the 60 within-word survivors, not to all 86,
because 26 of them lie across a word break (K-INST-358) and the first version of this lane scaled to 86, which manufactured a p of 0.010.
Page: against each page's own number of pairs, since pages differ in length.

Result: p = 0.409 rune identity, 0.384 position in word, 0.447 page. All exchangeable, and the smallest is far above the Bonferroni threshold
of 0.0167 for three tests.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SEC = "2. Statistics of the corpus and what they exclude"

EXP = dict(id="EXP-727-DOUBLET-EXCHANGEABILITY", lane="807",
           question="Are the 86 surviving doublets exchangeable with random sites, which would make the suppression blind, or do they carry "
                    "structure, which would make it informed?",
           method="Three chi-square tests with their own exposures: rune identity over 29 bins against each rune's occurrence count; position "
                  "in the word (first / interior / last) against the pair counts, scaled to the 60 within-word survivors because 26 of the 86 "
                  "lie across a word break; page against each page's own pair count.",
           result="p = 0.409 (rune identity, chi-square 28.9 on 28 df), 0.384 (position in word, chi-square 1.92 on 2 df, observed 15/26/19 "
                  "against 18.7/26.6/14.8), 0.447 (page, chi-square 54.7 on 55 df, 34 of 55 pages carry at least one, max 5). All three are "
                  "exchangeable, with the smallest p far above the Bonferroni threshold of 0.0167 for three tests.",
           verdict="pass", artifact="analysis/lane_807_doublet_exchangeability.py")

CLAIM = dict(id="K-STAT-40", section=SEC, lane="807", epistemic="established",
             text="The 86 surviving doublets are exchangeable with random sites: p = 0.409 by rune identity (chi-square over 29 bins against each "
                  "rune's occurrence count), 0.384 by position in the word (first 15, interior 26, last 19 against 18.7, 26.6, 14.8 for the 60 "
                  "within-word survivors), and 0.447 by page (34 of 55 pages carry at least one, maximum 5, chi-square 54.7 on 55 df). The firing "
                  "decision therefore shows no dependence on the rune, on where the pair sits in its word, or on the page.",
             detail="Why established. Three tests, each with the exposure that is right for it, and a correction that matters: the first version "
                    "scaled the word-position expectations to all 86 doublets when only 60 are inside words, which reported p = 0.010 and would "
                    "have been written up as a foothold. Scaling to the 60 gives 0.384. What it settles: the class of informed rules keyed on rune "
                    "value, word position or page is excluded, so the suppression destroys plaintext information rather than encoding it, and the "
                    "corpus's only channel about the plaintext is the count. What it does not settle: exchangeability of the survivors cannot "
                    "exclude every informed rule - one that fires on a property perfectly correlated with these three would pass - and it says "
                    "nothing about the plaintext side of the channel, which is where a solve would have to come from. related: EXP-727, K-STAT-39, "
                    "K-INST-358, K-STAT-31.",
             evidence=["analysis/lane_807_doublet_exchangeability.py", "analysis/lane_807_doublet_exchangeability.json",
                       "docs/ELEPHANT-MAP.md"],
             exp="EXP-727-DOUBLET-EXCHANGEABILITY")

ROW = {
    "id": "E27", "date": "2026-12-15", "lane": "807", "claims": ["K-STAT-40"],
    "experiments": ["EXP-727-DOUBLET-EXCHANGEABILITY"],
    "statistic": "exchangeability of the 86 survivors: rune identity, position in word, page",
    "value": "p = 0.409, 0.384, 0.447 - all exchangeable, smallest far above the Bonferroni threshold for three tests",
    "null": "each test's own exposure (rune occurrence counts, pair counts within words, pair counts per page)",
    "argument": "statistic",
    "excludes": ["an informed repair keyed on the rune value, the position inside the word, or the page",
                 "any hope that the survivors carry plaintext structure beyond their number"],
    "leaves": "a blind stochastic repair, and a corpus whose only plaintext channel is the count - which is why the deficit, not the sites, is "
              "what any future attack has to use",
    "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
    "next": "use the count as the channel: the fire rate 0.807 is a measured parameter of the construction, so a candidate decode can be tested "
            "for whether it *could* have produced 86 survivors at that rate before any language model is applied",
}


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                              "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                              "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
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

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
