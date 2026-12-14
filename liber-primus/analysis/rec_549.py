"""File the library running-key leg re-read with the interrupter skipped, which closes that family in both conventions."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-579-LIBRARY-FSKIP", lane="553",
    question="K-INST-226 closed the library running key as null under the convention where the interrupter consumes "
             "keystream, and K-INST-215 then showed that the same convention question can make an instrument blind to a "
             "body built the book's way. Lane 552 measured that this leg's own screen keeps its true offset under both "
             "conventions, so the leg can be re-read rather than rebuilt. Does it stay null skip-aware?",
    method="Interrupters removed from both sides: every unsolved block stripped of its F runes and every library text "
           "stripped of its own F runes, so the comparison is core against core. The same stage-1 screen as the as-is leg "
           "(12-rune windows, 30-rune step, 6 windows), the same top six offsets per sign, then the exact repair-aware "
           "stream decoder on the stripped core. The bar is a 200-rune clear-text plant enciphered with the best library "
           "stream under the same skip convention, so every cell is judged against a target of its own kind. Checkpointed "
           "per page.",
    result="54 blocks, zero hits. The closest cell is page 67 under stoker_dracula.txt at offset 8612, sign +1: decode "
           "-13.1002 per window against a bar of -11.4436, a gap of 1.6566. Median gap 2.1467. Next closest are page 72 "
           "under levi_history_of_magic.txt at 1.7130, page 30 under plato_republic_jowett.txt at 1.8986 and page 38 "
           "under voltaire_candide.txt at 1.9454. The decoder marked 48 repairs across the whole sweep, so the sweep did "
           "exercise the repair path rather than silently ignoring it.",
    verdict="negative", artifact="analysis/lane_553_library_skip.json")

CLAIM = dict(
    id="K-INST-237", section="4. Mechanism recovery", lane="553", epistemic="bounded",
    text="The library running key is null in both conventions. Read the book's way - interrupters stripped on both sides "
         "- 54 blocks give zero hits, the closest at 1.6566 nats below a plant of its own kind (page 67, "
         "stoker_dracula.txt, offset 8612) and the median at 2.1467; read the consuming way (K-INST-226) not one block "
         "produced a single window above the screen threshold and the best whole-sweep decode sat 0.8264 below the plant "
         "that leg quoted. "
         "The library family is therefore closed as a running-key source, and closed for the reason that matters: the "
         "same leg read two ways.",
    detail="The two legs are not redundant, because the convention changes the object rather than the score: an "
           "instrument that assumes the interrupter consumes a keystream reads a body built the book's way at 0.178 "
           "(K-INST-215), and the ladder's nulls were exactly this artefact until they were re-read (K-INST-234 to "
           "K-INST-236). Here the two answers agree, and that agreement is the finding: the library fails under both "
           "readings, so no convention correction can revive it. What makes the agreement meaningful is that the same "
           "screen was measured to keep its true offset under both conventions first (EXP-557-LIBRARY-SKIP-GATE: rank 0 "
           "at -11.4764 as-is and -11.5015 skip-aware), so the leg was re-read rather than rebuilt and the comparison is "
           "between two measurements of one instrument, not between two instruments. Bounded, and the bounds are "
           "specific: 54 blocks as this corpus loader enumerates them (16 to 64, 67 to 70, 72 - pages 65, 66 and 71 are "
           "not in that set), only the top six screen offsets per sign reach the exact decoder, the library is English "
           "and Latin prose plus the KJV and the Armada text sets rather than every book ever printed, and the "
           "adjudicator recognises natural-language text, so a running key drawn from a codebook, a numeric table or a "
           "non-Indo-European source would not be seen. The repairs counter reaching 48 is the check that the sweep "
           "walked the repair path: a null from a decoder that never repaired anything would measure less.",
    evidence=["analysis/lane_553_library_skip.json", "analysis/lane_553_library_skip_sweep.py",
              "analysis/lane_552_library_skip_gate.json"],
    exp="EXP-579-LIBRARY-FSKIP")


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
