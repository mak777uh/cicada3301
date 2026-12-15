"""P16-ALPHABET closed, and the reason pi(n) is not a hole but a corollary.

Two lanes and one principle.  `lane_848` re-ran the keyed-alphabet family for the integer keys at the drift axis each stream's own plant
demanded: six of the seven read to the end of the corpus at axis 600 (fires 308-388), so their 588 decodes are measurements - none of them
keeps a letter path.  The seventh, pi(n), failed its own plant even at 1 181 cells, and `lane_849` says why in a way that retires the family
without a decode: a keystream that changes at only 0.119 of positions cannot be redrawn out of a collision, so it demands 1 105 fires over
the corpus against the 359 its doublet deficit implies (x3.1), and it would print 252 doublets against the corpus's 86.

That is a class filter rather than a lane result, and it is cheap: for any candidate keystream, encode English under the repair rule at the
corpus's suppression, count the fires it demands, and compare with 0.0277 per position.  A random keystream demands 340 fires (0.0262), a
keytext 360 (0.0278) - both at the corpus's rate - so the filter does not cut into the families that matter; it cuts into the ones that are
mathematically incapable of repairing.

  python3 analysis/rec_691.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
L848 = os.path.join(HERE, "lane_848_alphabet_integer.json")
L849 = os.path.join(HERE, "lane_849_fire_budget.json")
STAT = "2. Statistics of the corpus and what they exclude"


def main():
    a = json.load(io.open(L848, encoding="utf-8"))
    b = json.load(io.open(L849, encoding="utf-8"))
    pi = b["streams"]["pi_n"]
    rnd = b["streams"]["random"]
    usable = [k for k, v in a["axes"].items() if v["plant_reads"]]
    fires_used = [a["axes"][k]["fires"] for k in usable]

    result = ("Six of seven integer streams have a plant that reads all 12 956 positions at the axis they demand (fires %d-%d, axis 600), and "
              "%d decodes at that axis keep no letter path to the end. The seventh, pi(n), fails its own plant at 1 181 cells, and the reason "
              "is structural: it changes at only %.3f of positions with a longest constant run of %d, so under the repair rule it demands %d "
              "fires (%.4f per position, %.1f times the corpus's 0.0277) and would print %d doublets against the corpus's %d. A random "
              "keystream demands %d fires and a keytext %d, both at the corpus's rate."
              % (min(fires_used), max(fires_used), a["total_decodes"], pi["changes_at"], pi["longest_constant_run"],
                 pi["fires"], pi["fire_rate"], pi["ratio_to_corpus_fires"], pi["doublets"], b["corpus_doublets"],
                 rnd["fires"], b["streams"].get("keytext(agrippa)", {}).get("fires", 0)))

    for eid, question, method, artifacts, lane, verdict in (
        ("EXP-777-ALPHABET-INTEGER",
         "Do the integer keys survive under a keyed alphabet once the drift axis is sized by their own plants rather than by the previous "
         "lane's 520 cells?",
         "analysis/lane_848_alphabet_integer.py: for each integer stream, encode English under the repair rule at the corpus's suppression, "
         "measure the fires it demands, set the axis to that number, confirm the plant reads to the end, then run all 98 alphabets against "
         "the streams whose plant reads.",
         ["analysis/lane_848_alphabet_integer.py", "analysis/lane_848_alphabet_integer.json"], "848", "pass"),
        ("EXP-778-FIRE-BUDGET",
         "Is the fire rate a keystream demands a class filter - can it exclude a stream that cannot repair, before any decode?",
         "analysis/lane_849_fire_budget.py: encode 12 956 letters of English under the repair rule (suppression 0.807, up to 200 retries) "
         "with each candidate keystream, count fires and printed doublets, and compare with the corpus's 359 fires and 86 doublets, with a "
         "random keystream and a keytext as reference points.",
         ["analysis/lane_849_fire_budget.py", "analysis/lane_849_fire_budget.json"], "849", "pass"),
    ):
        try:
            args = LED + ["experiment", "--id", eid, "--question", question, "--method", method, "--result", result,
                          "--verdict", verdict, "--lane", lane]
            for art in artifacts:
                args += ["--artifact", art]
            subprocess.run(args, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % eid)

    text = ("The integer keys under a keyed alphabet are closed as measurement, not coverage: six of the seven streams read their plants to "
            "the end at the axis they demand, and %d decodes at that axis keep no letter path. The seventh, pi(n), is excluded by a class "
            "argument instead - it demands %.1f times the corpus's fire rate because it changes at %.3f of positions - which retires it "
            "without a decode." % (a["total_decodes"], pi["ratio_to_corpus_fires"], pi["changes_at"]))
    detail = ("Two things worth keeping. First, the axis must be measured from the plant and never guessed: the previous lane's 520 cells was "
              "enough for the keytext keys and not for the integer ones, and guessing would have produced 784 negatives that meant nothing "
              "(this is the audit's recurring error, in the instrument rather than in the loader). Second, the fire rate is a *class filter*: "
              "the repair rule can only redraw if advancing the index changes the key, so a keystream with long constant runs is incapable of "
              "producing the corpus's 86 doublets at the corpus's 359 fires, whatever alphabet, sign or alignment is applied. Measured: "
              "pi(n) needs 1 105 fires (0.0853 per position) with a longest constant run of 36 and would print 252 doublets; a random "
              "keystream needs 340 (0.0262) and a keytext 360 (0.0278), so the filter leaves the live families alone. The cheapest version of "
              "the rule for future lanes: before decoding a candidate, ask whether its fire rate is within noise of 0.0277. related: "
              "K-INST-392, K-STAT-41, K-STAT-51, K-INST-335.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-56", "--section", STAT, "--lane", "849",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", "EXP-778-FIRE-BUDGET",
                              "--evidence", "analysis/lane_849_fire_budget.py",
                              "--evidence", "analysis/lane_849_fire_budget.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-56")

    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-393", "--section", STAT, "--lane", "848",
                              "--epistemic", "established",
                              "--text", "The integer keys under a keyed alphabet are measured and closed: at the 600-cell axis their own "
                                        "plants demand (308-388 fires, reading 12 956 of 12 956), 588 decodes across 98 alphabets keep no "
                                        "letter path to the end. With K-INST-392 this closes the keyed-alphabet class for both libraries.",
                              "--detail", "The axis is the one the plant asks for, not the one the previous lane carried; that is what turns "
                                          "the 784 unreadable decodes of K-INST-392 into 588 measured ones plus one stream retired by argument "
                                          "(K-STAT-56). related: K-INST-392, K-STAT-56, K-STAT-20.",
                              "--experiment", "EXP-777-ALPHABET-INTEGER",
                              "--evidence", "analysis/lane_848_alphabet_integer.py",
                              "--evidence", "analysis/lane_848_alphabet_integer.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-393")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "E68" not in have:
        rows.append({
            "id": "E68", "date": "2026-12-16", "lane": "848",
            "claims": ["K-INST-393"], "experiments": ["EXP-777-ALPHABET-INTEGER"],
            "statistic": "the integer keys under 98 keyed alphabets, at the drift axis their own plants demand",
            "value": "%d decodes at axis 600, 0 keeping a letter path; plants for the six usable streams read 12 956 of 12 956 with %d-%d "
                     "fires" % (a["total_decodes"], min(fires_used), max(fires_used)),
            "null": "plants enciphered with the repair rule inside the alphabet at the same axis",
            "argument": "coverage",
            "excludes": ["any keyed alphabet from the library composed with the counter, prime, totient, prime-gap, quadratic or triangular "
                         "streams"],
            "leaves": ["alphabets outside the keyword construction, and the streams whose plant cannot be built"],
            "bears_on": ["K-INST-392", "K-STAT-56", "P16-ALPHABET"],
            "next": "the class filter of E69 applies before any further stream is screened"})
    if "E69" not in have:
        rows.append({
            "id": "E69", "date": "2026-12-16", "lane": "849",
            "claims": ["K-STAT-56"], "experiments": ["EXP-778-FIRE-BUDGET"],
            "statistic": "the fires a candidate keystream demands when asked to reproduce the corpus's doublet law, against the corpus's "
                         "0.0277 per position",
            "value": "pi(n) demands %d fires (%.4f per position, x%.1f) with a longest constant run of %d and would print %d doublets; a "
                     "random keystream demands %d and a keytext %d, both at the corpus's rate"
                     % (pi["fires"], pi["fire_rate"], pi["ratio_to_corpus_fires"], pi["longest_constant_run"], pi["doublets"],
                        rnd["fires"], b["streams"].get("keytext(agrippa)", {}).get("fires", 0)),
            "null": "a random keystream and a keytext as reference points for the rate a workable stream demands",
            "argument": "theorem",
            "excludes": ["pi(n) mod 29 as the keystream, with any alphabet, sign or alignment: it cannot change often enough to repair",
                         "as a class filter, any stream whose demanded fire rate is far above the corpus's"],
            "leaves": ["streams that change at nearly every position but are still wrong - which is all the live families"],
            "bears_on": ["K-STAT-41", "K-STAT-51", "K-INST-335", "K-INST-392"],
            "next": "apply the rate test before decoding: a stream within noise of 0.0277 is worth a lane, one far above it is not"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
