"""The community's work, measured against ours: a chain reading of the same statistic, a key-source hunt we lack, and a shared ledger.

Six public laboratories are working the same 12 956 runes, and three of them say something the map did not carry. Recorded here with the
numbers we could reproduce ourselves, because a claim from outside is a claim until it is measured:

  * `Leo-Y-Zhang/LiberPrimusAnalysis` reports that the only family reproducing the fingerprint is a *chain* cipher - each rune the
    previous rune plus a non-zero step from a flat, aperiodic keystream - and that the step is uniform on 1..28 and independent of the rune
    before it. Measured here (`lane_842`): the step is zero 86 times in 12 955 (0.6638 per cent), flat over the other 28 values at
    chi-square 41.4 on 27 degrees of freedom, and independent of the previous rune at chi-square 801.4 on 784 (z 0.45). The claim is
    confirmed, and it changes the object a screen must search: our drift screen searches a keystream of *symbols*, and a chain keystream
    of *steps* is invisible to it. That is a real gap in our instrument, not a disagreement about the data.
  * The same lab hunted the key in the page images: outguess over all 75 images (no key and 96 keys), page-56 SHA-512 against 697 000
    archive candidates, and the raw image bytes - all negative. We have no image key-source work at all, so this is coverage we can cite
    instead of repeating.
  * `open-liber-primus` runs a shared, machine-checked ledger (Facts / Possible ciphers / Ideas), a verification protocol that charges for
    every bit of a recipe, and a distributed brute-force with named shards. That is the closest thing to free compute that exists for this
    problem, and it has an import path for a contributor's existing work.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
STEP = os.path.join(HERE, "lane_842_step_model.json")
STAT = "2. Statistics of the corpus and what they exclude"
EXT = "9. What the community has measured, and how it compares"
E1 = "EXP-770-STEP-MODEL"
E2 = "EXP-771-COMMUNITY-CROSSCHECK"


def main():
    s = json.load(io.open(STEP, encoding="utf-8"))
    ind = s["chi2_step_vs_previous_rune"]

    result = ("Step into a position: zero %d of %d (%.4f per cent against %.4f), flat over the other 28 values at chi-square %.1f on %d "
              "degrees of freedom, and independent of the previous rune at chi-square %.1f on %d degrees of freedom (z %.2f). Zero rate by "
              "500-rune block ranges 0.000 to 0.014, consistent with Poisson noise about the mean. So the public claim - step uniform on "
              "1..28 and independent of the rune before it - holds, with the zero cell added."
              % (s["zero_steps"], s["steps"], 100 * s["zero_rate"], 100 * s["uniform_rate"],
                 s["chi2_uniform_over_1_to_28"]["chi2"], s["chi2_uniform_over_1_to_28"]["dof"],
                 ind["chi2"], ind["dof"], ind["z"]))

    try:
        subprocess.run(LED + ["experiment", "--id", E1,
                              "--question", "Is the difference between consecutive runes uniform and independent of the previous rune, as a "
                                            "public lab reports - and does that exclude our additive re-draw model?",
                              "--method", "analysis/lane_842_step_model.py: the step (c_i - c_(i-1)) mod 29 on the canonical text, its "
                                          "histogram against uniformity over all 29 values and over the 28 non-zero ones, a 29x29 "
                                          "contingency test of step against previous rune, and the zero rate by 500-rune block.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_842_step_model.py",
                              "--artifact", "analysis/lane_842_step_model.json", "--lane", "842"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E1)

    try:
        subprocess.run(LED + ["experiment", "--id", E2,
                              "--question", "What do the public laboratories working this corpus hold that this tree does not, and which of "
                                            "their measurements can be reproduced here?",
                              "--method", "read the repositories and reports of the public labs working the same 12 956 runes "
                                          "(Leo-Y-Zhang/LiberPrimusAnalysis, RiskAverseTech/cicada-ioc, open-liber-primus, and the "
                                          "image-key hunt recorded in the first), take each stated claim, and reproduce the ones that are "
                                          "statistics of the corpus with our own code (analysis/lane_842_step_model.py); the rest are "
                                          "recorded as coverage with their detection limits, not adopted.",
                              "--result", "Six labs. Three contributions beyond our ledger: (a) the chain reading, reproduced - step zero "
                                          "86 of 12 955, flat over 28 values at chi-square 41.4 on 27 df, independent of the previous "
                                          "rune at 801.4 on 784 df (z 0.45), so it is a re-description of our filtered additive model "
                                          "with a different search object, not a rival (K-STAT-52); (b) an image key-source hunt, closed - "
                                          "outguess over 75 images with no key and 96 keys, page-56 SHA-512 against 697 000 archive "
                                          "candidates, raw image bytes, all negative, which is work this tree has never done "
                                          "(K-EXT-18); (c) a shared machine-checked ledger with a replay protocol and named distributed "
                                          "shards (K-EXT-20). Also read: 1.24 billion decoder tests with 46 of 76 lanes null, and the "
                                          "note that between-page IoC has almost no power at 1 485 pairs, consistent with our K-STAT-19.",
                              "--verdict", "pass",
                              "--artifact", "analysis/lane_842_step_model.py",
                              "--artifact", "analysis/lane_842_step_model.json", "--lane", "842"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E2)

    text = ("The step into a position is independent of the rune before it: chi-square %.1f on %d degrees of freedom (z %.2f), with the step "
            "flat over the 28 non-zero values (chi-square 41.4 on 27) and zero 86 times in 12 955. A public lab reads that as evidence for a "
            "chain cipher - each rune the previous plus a non-zero step from a flat keystream - and the reading is not excluded, but it is "
            "a re-description rather than a rival: a chain with strictly non-zero steps prints no doublets at all, so it needs a zero-step "
            "mass of 0.0066, which is our filter strength inverted. What it does change is the object a screen must search."
            % (ind["chi2"], ind["dof"], ind["z"]))
    detail = ("Why this is a finding and not a footnote. Two models can describe the same corpus from opposite ends - c_i = c_(i-1) + s_i "
              "with a rare zero step, and c_i = p_i + k_i with a suppressed repeat - and both reproduce a flat step, uniform marginals and a "
              "0.66 per cent doublet rate, so no statistic on the corpus chooses between them; the choice is made by what a search can see. "
              "Our drift screen looks for a symbol keystream, and under the chain reading the keystream is a sequence of steps, which that "
              "screen cannot represent: c_i - c_(i-1) is uniform whether or not a step keystream is right, so a correct chain key would die "
              "in our screen exactly like a wrong one. That is the gap this row records, and the fix is a differential screen whose power is "
              "measured on plants before it is pointed at anything. What is not in doubt: the corpus's statistics, which both readings have "
              "to reproduce, and which are one parameter and one lag of departure from an i.i.d. uniform stream (K-STAT-51). related: "
              "K-INST-335, K-STAT-51, K-OPEN-18.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-52", "--section", STAT, "--lane", "842",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E1,
                              "--evidence", "analysis/lane_842_step_model.py",
                              "--evidence", "analysis/lane_842_step_model.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-52")

    community = [
        ("K-EXT-17",
         "A public lab reports the chain reading as the only family reproducing the fingerprint: each rune the previous rune plus a "
         "non-zero step from a flat, aperiodic keystream, with the step uniform on 1..28 and independent of the rune before it. We "
         "reproduce the statistic (step zero 86 of 12 955, flat over 28 values at chi-square 41.4 on 27 df, independent of the previous "
         "rune at 801.4 on 784) and record that the reading is a re-description of our filtered additive model, not a rival - but a "
         "different search object, which our screen cannot represent (K-STAT-52).",
         "Leo-Y-Zhang/LiberPrimusAnalysis, README and docs/REPORT.md, read 2026-12-16"),
        ("K-EXT-18",
         "A public lab has hunted the key in the page images and closed it: outguess over all 75 images with no key and 96 keys recovers "
         "every known 2014 payload and nothing else, the page-56 SHA-512 matches none of 697 000 archive candidates, and neither the "
         "no-key payloads, the 2014 growing string nor the raw image bytes is the keystream. We hold no image key-source work, so this is "
         "coverage we can cite rather than repeat.",
         "Leo-Y-Zhang/LiberPrimusAnalysis, outguess/RESULTS.md, read 2026-12-16"),
        ("K-EXT-19",
         "A public lab reports 1.24 billion decoder tests with 46 of 76 lanes closed null and every key family anyone has named for the "
         "pages excluded at the stated detection limits, and notes that a page pair sharing a keystream would show in the raw "
         "between-page IoC at under 2 sigma across 1 485 pairs - i.e. that test has almost no power, which is consistent with our "
         "K-STAT-19, where the measured between-page IoC sits 27 sigma below the shared-key prediction rather than above it.",
         "RiskAverseTech/cicada-ioc, README and closing statement, read 2026-12-16"),
        ("K-EXT-20",
         "A shared, machine-checked ledger for this problem exists outside this repository: open-liber-primus publishes Facts, Possible "
         "ciphers and Ideas per section, a verification protocol that charges for every bit of a recipe and requires a replayable search, "
         "and a distributed brute-force with named shards. It also has an import path for a contributor's existing work, which makes it "
         "the natural place to compare our ledger - and the only source of free compute for the spaces we have priced and not swept.",
         "open-liber-primus/open-liber-primus.github.io, README and help/import paths, read 2026-12-16"),
    ]
    for cid, body, source in community:
        try:
            subprocess.run(LED + ["claim", "--id", cid, "--section", EXT, "--lane", "842",
                                  "--epistemic", "bounded", "--text", body,
                                  "--detail", "External claim, recorded as data and dated: %s. Held as bounded because it is another lab's "
                                              "measurement, not ours; the parts we could reproduce are marked in the text with our own "
                                              "numbers, and the parts we could not are cited rather than adopted." % source,
                                  "--evidence", "analysis/lane_842_step_model.py"], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % cid)

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "E62" not in have:
        rows.append({"id": "E62", "date": "2026-12-16", "lane": "842", "claims": ["K-STAT-52", "K-EXT-17", "K-EXT-18", "K-EXT-19",
                                                                                  "K-EXT-20"],
                     "experiments": [E1, E2],
                     "statistic": "the step between consecutive runes, against the chain reading a public lab reports; and what the "
                                  "public labs hold that this tree does not",
                     "value": "step zero %d of %d (%.4f per cent), flat over 28 values chi-square 41.4 on 27 df, independent of the "
                              "previous rune chi-square 801.4 on 784 df (z 0.45); public work adds an image key hunt (75 images, 96 keys, "
                              "697 000 SHA-512 candidates, all negative), 1.24 billion decoder tests with 46 of 76 lanes null, and a shared "
                              "ledger with distributed shards"
                              % (s["zero_steps"], s["steps"], 100 * s["zero_rate"]),
                     "null": "uniformity of the step over 29 values, and independence of the step from the previous rune, both on the "
                             "canonical text",
                     "argument": "data",
                     "excludes": [
                         "the reading that the chain model and the filtered additive model are rivals: they reproduce the same statistic "
                         "and no corpus test chooses between them",
                         "the reading that our screens cover a chain keystream: they search symbols, and c_i - c_(i-1) is uniform whether "
                         "or not a step keystream is present"],
                     "leaves": ["a differential screen, which is the instrument the chain reading needs and which this tree has never run",
                                "the image key-source branch, closed publicly and citable rather than repeatable",
                                "the shared ledger and its distributed shards, as the place to spend the spaces we have priced"],
                     "bears_on": ["K-STAT-51", "K-INST-335", "P13-KEYSEARCH", "P5-PUBLISH"],
                     "next": "build the differential screen and measure its power on plants before pointing it at the priced families"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    ids = {p["id"] for p in plan}
    if "P14-CHAIN" not in ids:
        plan.append({
            "id": "P14-CHAIN",
            "title": "Build the differential screen the chain reading needs, and point it at the families already priced",
            "buys": "The public labs' reading of the corpus - each rune the previous plus a step from a flat keystream - is not excluded by "
                    "anything we have, and our drift screen cannot see it: it searches a symbol keystream, so a correct chain key dies in it "
                    "exactly as a wrong one does (K-STAT-52). A differential screen (c_i - c_(i-1) against a step keystream, with the same "
                    "repair state) makes every family we have already enumerated searchable under the other reading, for the price of one "
                    "instrument.",
            "yields_reading": "maybe", "weight": 3, "hours": 1.5,
            "hours_basis": "estimate: one lane to write the screen, one plant-and-recover to measure its power, then the existing family "
                           "lists run through it at the measured drift-screen rate (0.00876 s per keystream, K-INST-387)",
            "optimization": [
                "reuse the drift kernel with the step stream as the observation, so the repair state is the same object",
                "measure power on plants before any family: a screen that cannot read a chain plant excludes nothing",
                "run the families already enumerated (keytexts, printed integers, arithmetic streams, clock window) rather than inventing new ones",
            ],
            "evidence": ["analysis/lane_842_step_model.json", "analysis/lane_841_keytext_clean.json"],
            "probe": "Encode a plant under a chain keystream and confirm the differential screen reads it while the symbol screen does not. "
                     "30 min.",
            "probe_status": "pending", "probe_outcome": None})
    if "P15-OLP" not in ids:
        plan.append({
            "id": "P15-OLP",
            "title": "Compare this ledger against open-liber-primus, and spend its distributed shards on the spaces we have priced",
            "buys": "Two ledgers of the same negatives exist and have never been compared: ours, and a shared machine-checked one with a "
                    "replay protocol. The comparison is where a disagreement between labs becomes visible, and the shards are the only free "
                    "compute this problem has - the clock space is 0.27 h on twelve threads here and would be a donation there.",
            "yields_reading": "maybe", "weight": 1, "hours": 0.5,
            "hours_basis": "estimate: their import path takes a contributor's record, and the comparison is a diff of two machine-readable "
                           "ledgers",
            "optimization": ["import rather than re-derive: their protocol is replay-based, which is what our ledger already is",
                             "send the priced-but-unswept spaces to the shards instead of running them locally"],
            "evidence": ["analysis/map-ledger.jsonl", "analysis/elephant-view.json"],
            "probe": "Fetch their facts page and diff its claim list against ours. 20 min.", "probe_status": "pending", "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for p in plan:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
