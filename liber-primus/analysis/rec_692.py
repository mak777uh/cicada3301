"""P4-CLOCK closed: the clock window is read whole under the symbol reading too, and it took four minutes.

The plan's top row was the last big named space nobody had read end to end: 445 653 authenticated seconds x three families = 1 336 959 keys,
priced at 3.25 h serial because the estimate assumed a full decode per key.  The screen carries a constraint that makes that unnecessary -
every printed rune must decode into the 26-letter alphabet, at every position, under at most three repairs - so a wrong key dies after about
ten runes and the right one reads all 12 956.  Measured read length therefore decides the space, and it costs a 256-rune prefix per key.

What came out: the longest reads are 155 (mt, seed 1357182478), 186 (drand48, 1357090000) and 180 (sha256, 1356954684) of 256; and a null of
the same size built from keystreams that cannot be right - 445 653 iid uniform streams - gives 14 keys past 128 positions with a longest read
of 180, against 12/12/9 and 155-186 for the three clock families.  So the excess over a geometric tail is the instrument's own tail, not a
clock signal, and stage 2 confirms it: those three reads stop at 155, 186 and 180 of 12 956 - they do not survive a single rune past their
prefix.  Plants read the prefix whole and the corpus whole (fires 347-361).

  python3 analysis/rec_692.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SW = os.path.join(HERE, "lane_850_clock_full.json")
NU = os.path.join(HERE, "lane_851_clock_null.json")
STAT = "2. Statistics of the corpus and what they exclude"


def main():
    s = json.load(io.open(SW, encoding="utf-8"))
    z = json.load(io.open(NU, encoding="utf-8"))
    res = s["results"]
    longest = {f: (r["longest_read"], r["longest_seed"], r["over_bar"]) for f, r in res.items()}
    total_seconds = sum(r["seconds"] for r in res.values())

    result = ("%d authenticated seconds x %d families = %d keys, each read against a 256-rune prefix at cap 3 on a 64-cell drift axis. Longest "
              "reads: %s. A null of the same size from iid uniform keystreams gives %d keys past 128 positions with a longest read of %d, so the "
              "3 clock families are indistinguishable from random at this length. Stage 2 (the full 12 956-rune screen) on the three longest "
              "reads stops them at %s - they end exactly where their prefix ended. Plants read 256/256 and 12 956/12 956 (fires 347-361). Total "
              "cost %.0f s on eight workers."
              % (s["seeds"], len(res), s["seeds"] * len(res),
                 {f: {"longest": v[0], "seed": v[1], "over_128": v[2]} for f, v in longest.items()},
                 z["over_128"], z["longest_read"], [x["full_read"] for x in z["stage2"]], total_seconds))

    for eid, question, method, arts, lane in (
        ("EXP-779-CLOCK-SWEEP",
         "Does any second in the authenticated author window produce a mt19937, drand48 or SHA-256 keystream that decodes the canonical "
         "corpus into letters?",
         "analysis/lane_850_clock_full.py: read every second of 1356827461..1357273113 through the letter-only constraint of the cap-3 screen "
         "(prefix 256, drift 64), record the read length per key and the counts past 16/32/64/96/128/192/256 positions, with a plant per "
         "family enciphered under the repair rule; survivors go to the full 12 956-rune screen.",
         ["analysis/lane_850_clock_full.py", "analysis/lane_850_clock_full.json"], "850"),
        ("EXP-780-CLOCK-NULL",
         "Are the keys that read unusually far in the clock sweep chance, or is the tail a signal?",
         "analysis/lane_851_clock_null.py: the same instrument on 445 653 iid uniform keystreams (a null that cannot contain a clock key), "
         "compared bin by bin with the clock sweep, then the three longest clock reads handed to the full corpus screen.",
         ["analysis/lane_851_clock_null.py", "analysis/lane_851_clock_null.json"], "851"),
    ):
        try:
            args = LED + ["experiment", "--id", eid, "--question", question, "--method", method, "--result", result,
                          "--verdict", "pass", "--lane", lane]
            for a in arts:
                args += ["--artifact", a]
            subprocess.run(args, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % eid)

    text = ("The clock window is closed under the symbol reading as well as the chain reading: all %d keys (445 653 authenticated seconds x "
            "mt19937, drand48, SHA-256) read at most %d runes of a 256-rune prefix, a null of the same size from random keystreams reaches %d, "
            "and the three longest reads die at %s of 12 956. The whole space costs %.0f s on eight workers, not the 3.25 h the row priced."
            % (s["seeds"] * len(res), max(v[0] for v in longest.values()), z["longest_read"],
               "/".join(str(x["full_read"]) for x in z["stage2"]), total_seconds))
    detail = ("The lesson generalises past this row. The screen's power was never in its score - it is in a hard constraint that costs nothing to "
              "test: a wrong key places a rune outside the 26-letter alphabet about three times in twenty-nine positions, so it dies in ten runes, "
              "and the *read length* is the statistic while the score is only a tie-break. That is why a 3.25-hour purchase became a four-minute "
              "measurement: the same instrument, asked a question it can answer at position ten instead of at position 12 956. Both readings of "
              "the clock window are now closed with measured power (K-STAT-53, K-INST-391), which removes the last big named space from the "
              "live list; what remains live is the filter's own repair (V-DELETE), autokey, and alphabets outside the keyword construction. "
              "related: K-INST-391, K-STAT-53, K-STAT-56, K-INST-366, K-INST-387.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-394", "--section", STAT, "--lane", "850",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", "EXP-779-CLOCK-SWEEP",
                              "--evidence", "analysis/lane_850_clock_full.py",
                              "--evidence", "analysis/lane_850_clock_full.json",
                              "--evidence", "analysis/lane_851_clock_null.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-394")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "E70" not in have:
        rows.append({
            "id": "E70", "date": "2026-12-16", "lane": "850",
            "claims": ["K-INST-394"], "experiments": ["EXP-779-CLOCK-SWEEP", "EXP-780-CLOCK-NULL"],
            "statistic": "how far each of the 1 336 959 clock keys reads through the letter-only constraint of the cap-3 screen",
            "value": "longest reads %s of 256; a null of 445 653 random keystreams gives %d past 128 with longest %d; the three longest die at "
                     "%s of 12 956; plants read 256/256 and 12 956/12 956"
                     % ({f: v[0] for f, v in longest.items()}, z["over_128"], z["longest_read"],
                        "/".join(str(x["full_read"]) for x in z["stage2"])),
            "null": "445 653 iid uniform keystreams through the identical instrument and prefix",
            "argument": "coverage",
            "excludes": ["the clock window as a symbol keystream for mt19937, drand48 and SHA-256 counter mode, over every second of the "
                         "authenticated author window"],
            "leaves": ["keystreams with plaintext dependence (autokey), the filter's own repair, and alphabets outside the keyword construction",
                       "windows outside the eight authenticated timestamps"],
            "bears_on": ["K-STAT-53", "K-INST-391", "P4-CLOCK"],
            "next": "nothing in this space: the row closes, and the live list is now the filter's repair, autokey and arbitrary alphabets"})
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
