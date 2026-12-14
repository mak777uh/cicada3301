"""File the climb's reach at an LP2-sized target, which is what made the sealed tier's null inconclusive."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-590-CLIMB-REACH", lane="593",
    question="The sealed tier is 1 810 runes and the ladder's plants are 240. Does the climb read a plant of the tier's own "
             "shape at the tier's own size, with and without the retry filter and with spliced interrupters, at 128 and "
             "1 024 restarts?",
    method="A 3 x 2 x 3 x 2 design on plants of the target's own kind: clear text from a transliterated KJV, a periodic key, "
           "the retry filter at 0.82 on or off, spliced F runes at 3.6 % on or off, cores of 240 and 1 800 runes, lengths 6 "
           "and 12, restarts 128 and 1 024, three seeds per cell. Interrupters are removed by position. Certification is "
           "positional recovery of the plaintext through the decoder's own phase path, searched over every rotation of the "
           "climbed key.",
    result="At 240 runes everything reads: 1.0000 unfiltered at length 6, 0.9861 filtered, 0.9889 filtered with "
           "interrupters, 0.9972 unfiltered at length 12 and 0.9778 filtered at length 12 with 1 024 restarts. At 1 800 "
           "runes the picture inverts: length 6 reads 0.6980 unfiltered and 0.6819 filtered at 128 restarts, rising to "
           "0.9931 and 0.9844 at 1 024; length 12 reads 0.0769 unfiltered and 0.3569 filtered at 128, and only 0.6850 and "
           "0.4243 at 1 024, with spliced interrupters 0.0752 and 0.4233. So at the sealed tier's size only a short period "
           "is inside the instrument's reach.",
    verdict="negative", artifact="analysis/lane_593_filtered_plant.json")

CLAIM = dict(
    id="K-INST-248", section="3. Instruments and their limits", lane="593", epistemic="established",
    text="The periodic climb's reach is set by period *and* block size *and* budget, and it shrinks with block size: at 240 "
         "runes periods 6 and 12 both recover at 0.98 to 1.00, while at 1 800 runes period 6 needs 1 024 restarts to reach "
         "0.98-0.99 and period 12 does not reach 0.99 at any budget tested (0.4243 filtered, 0.6850 unfiltered). A null "
         "taken with this climb on a 1 800-rune target therefore excludes short periods only.",
    detail="Two consequences, both of them about claims already in the map. First, every periodic null recorded at block "
           "scale - K-INST-235, K-INST-236, K-INST-238, K-INST-239 - was certified on 233 to 277 rune cores where this lane "
           "measures recovery at 0.98 and above, so those closures are inside the instrument's validated regime and are not "
           "touched by this. Second, the whole-body reads are: K-INST-244 stalled at period 4 on 12 441 runes, and this lane "
           "shows why that is not a surprise but the same curve continued - three times the block size, four times less "
           "period. It also puts a floor under the sealed tier's read: with 1 810 runes the tier can only be read if its "
           "keyword is about six runes long, and a keyword of twelve is outside what this instrument can do at 8 192 "
           "restarts, which is what the running sweep is testing. The practical reading is that 'the ladder found nothing' "
           "at book scale is a statement about periods of about four, not about the class.",
    evidence=["analysis/lane_593_filtered_plant.json", "analysis/lane_593_filtered_plant.py"],
    exp="EXP-590-CLIMB-REACH")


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
