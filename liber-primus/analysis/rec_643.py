"""The clustering was the page breaks, and with it goes the last residual anomaly - plus five claims that leaned on it.

E24 (dispersion Poisson at every scale) and E25 (ac(1) = +0.38 by permutation, p = 0.0004) could not both be face value. The suspect named in
E24 was page breaks: the 85 gaps were differenced over the concatenated book, and a gap that straddles a page break is not a gap between two
doublets of one stream, because a doublet cannot span a page.

Measured within pages only: 44 gaps remain (39 of the 85 straddled a break), ac(1) = +0.0826, z = +0.90 against the same memory-one null,
permutation p = 0.2334, dispersion -0.91 / -0.70 / -0.21 at widths 50 / 100 / 200, runs-of-stays z = -0.76. Nothing is left. The correlation,
the clustering, the drift and the 'only unexplained fact' were one bookkeeping error in how the gap series was built.

So this record does the unglamorous part properly: it supersedes every claim that leaned on the contaminated series, rewrites the prose that
called the drift a fact, and leaves the object with one parameter and no residual anomaly.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SEC = "2. Statistics of the corpus and what they exclude"

EXP = dict(id="EXP-726-PAGE-BREAKS", lane="806",
           question="Is the gap autocorrelation the page breaks, or a property of the doublet process?",
           method="Recomputed both statistics with the gap series built three ways - all gaps over the concatenated book, within-page gaps only, "
                  "cross-page pseudo-gaps alone - each against 200 memory-one chains at the corpus's rate and the corpus's own page lengths, and "
                  "against 20 000 permutations of the within-page gaps; added a model-free run-length statistic on the signs of the gaps about "
                  "their median.",
           result="39 of the 85 gaps straddled a page break, leaving 44 real gaps. Within pages: ac(1) = +0.0826 (z = +0.90, permutation "
                  "p = 0.2334), dispersion z = -0.91 / -0.70 / -0.21 at widths 50 / 100 / 200, runs z = -0.76. Nothing survives. The +0.38, "
                  "the permutation p of 0.0004 and the whole 'clustering with a memory of one event' were the page-crossing pseudo-gaps.",
           verdict="pass", artifact="analysis/lane_806_page_breaks.py")

CLAIM = dict(id="K-STAT-39", section=SEC, lane="806", epistemic="established",
             text="The doublet gap series carries no serial structure once page breaks are handled: of the 85 gaps taken over the concatenated "
                  "book, 39 straddle a page break and are not gaps between two doublets of one stream at all. Within pages the 44 remaining gaps "
                  "give ac(1) = +0.0826 (z = +0.90 against 200 memory-one chains at the corpus's own rate and page lengths; permutation p = "
                  "0.2334), dispersion z = -0.91 / -0.70 / -0.21 at widths 50 / 100 / 200 sites, and runs-of-stays z = -0.76.",
             detail="Why established. Three constructions of the same series, two nulls (a simulated model and a distribution-free permutation), "
                    "a run-length statistic that needs no model, and the arithmetic that explains the difference: pages average 235 runes and the "
                    "mean gap is 151, so a large share of intervals must cross a break. What it settles: the drift, the clustering and the "
                    "'memory of one event' were an artefact of differencing across page boundaries; the corpus is memory-one with a suppressed "
                    "self-transition and nothing else, at every measure this project has. What it does not settle: whether a within-page series "
                    "of 44 gaps could have detected a small real clustering - power falls with the count, and this negative is at 44 events. "
                    "related: EXP-726, K-STAT-21, and the five superseded claims listed below.",
             evidence=["analysis/lane_806_page_breaks.py", "analysis/lane_806_page_breaks.json", "docs/ELEPHANT-MAP.md"],
             exp="EXP-726-PAGE-BREAKS")

ROW = {
    "id": "E26", "date": "2026-12-15", "lane": "806", "claims": ["K-STAT-39"], "experiments": ["EXP-726-PAGE-BREAKS"],
    "statistic": "gap autocorrelation and dispersion recomputed with page breaks handled three ways",
    "value": "44 within-page gaps: ac(1) = +0.0826 (z +0.90, permutation p 0.2334), dispersion z -0.91/-0.70/-0.21, runs z -0.76; 39 of the "
             "85 gaps were page-crossing pseudo-gaps",
    "null": "200 memory-one chains at the corpus's rate and page lengths, plus 20 000 permutations of the within-page gaps",
    "argument": "statistic",
    "excludes": ["the drift, the clustering and the 'memory of one event' as properties of the ciphertext - they were differencing artefacts",
                 "any need for a second parameter in the object: one suppressed self-transition explains every measurement"],
    "leaves": "nothing outstanding: the object in ELEPHANT.md section 2 now has no residual anomaly, only the open question of what produces the "
              "suppression",
    "bears_on": ["V-DELETE", "V-SILENT", "autokey"],
    "next": "restate what the suppression *is* rather than how it varies: a stochastic keyskip is the only mechanism consistent with one "
            "parameter, and its fire rate is what the deficit fixes at 0.807",
}

SUPERSEDE = [
    ("K-STAT-36", "measured on a gap series that differenced across page breaks: 39 of its 85 gaps were pseudo-gaps. Within pages the "
                  "correlation is +0.0826 with permutation p 0.2334 (K-STAT-39)"),
    ("K-STAT-37", "the permutation test was sound but applied to the contaminated series; on within-page gaps p = 0.2334 (K-STAT-39)"),
    ("K-STAT-38", "the conflict it recorded is resolved rather than bounded: the dispersion was right and the correlation was the page breaks "
                  "(K-STAT-39)"),
    ("K-STAT-35", "its null was a memory-one chain and its statistic was a periodogram of the contaminated series; the whole question it "
                  "answers dissolves with the artefact (K-STAT-39)"),
    ("K-STAT-34", "the change point was run on the contaminated gap aggregation path; with the artefact removed there is no drift to locate "
                  "(K-STAT-39)"),
]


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
    for rid, why in SUPERSEDE:
        subprocess.run(LED + ["promote", "--id", rid, "--to", "superseded", "--reason", why,
                              "--evidence", "analysis/lane_806_page_breaks.py"], check=False)

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in rows}:
        rows.append(ROW)
    for r in rows:
        if r["id"] in ("E06", "E20", "E21", "E22", "E23", "E24", "E25"):
            r["leaves"] = ("nothing: superseded by E26 - the series this row used contained page-crossing pseudo-gaps, and with them removed "
                           "there is no drift, no clustering and no conflict")
            r["next"] = "superseded by E26 (K-STAT-39)"
            r["bears_on"] = []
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
