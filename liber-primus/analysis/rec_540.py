"""File the library running-key leg under the as-is convention: 56 of 56 blocks, and the gap that remains open."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-567-LIBRARY-ASIS", lane="529",
    question="The library door: does any of the 87 texts this map collected as running keys read any of the 56 unsolved "
             "blocks under the convention every earlier lane used, with the interrupter consuming keystream? Row 3 of the "
             "queue, and the one family where a positive is possible without a new idea.",
    method="Each block against each text: a rigid quadgram screen over 12-rune windows at a 30-rune step, six windows per "
           "block, keeping the twelve best offsets per sign; then the exact repair-aware stream decoder of lane 519b on the "
           "best candidate. A plant on the longest block fixes what the instrument can see: a 277-rune English text "
           "enciphered at offset 400 of agrippa_occult_philosophy_book1_1651jf.txt with five repairs, run through the same "
           "screen and the same decoder. Per-page checkpointing, so the artifact is always a consistent prefix and the run "
           "is resumable; it ran to 56 of 56.",
    result="Complete: 56 of 56 blocks. Zero of the 56 produced a single 12-rune window above the screen threshold - the best "
           "screen rate is 0.000 on every block - so stage 1 kept nothing anywhere. The best decode in the whole sweep is "
           "-13.3425 per window (page 72, gibbon_decline_fall_v1.txt at +1 offset 59229); the next two are page 48 at "
           "-13.5197 and page 23 at -13.5350. The plant keeps its true offset at rank 0 and its true score is -12.5161 "
           "against a null median of -13.8989, so the best corpus cell sits 0.83 nats below a genuine plant and 0.56 above "
           "the plant's null median.",
    verdict="negative", artifact="analysis/lane_529_texts.json")

CLAIM = dict(
    id="K-INST-226", section="5. External keys and the string-seed class", lane="529", epistemic="bounded",
    text="The library running key is null across all 56 unsolved blocks under the convention where the interrupter consumes "
         "keystream: no block produced a single 12-rune window above the screen threshold, and the best decode of the whole "
         "sweep is -13.3425 (page 72 under gibbon_decline_fall_v1.txt at offset 59229) against a plant on page 45 whose "
         "true text scores -12.5161 with its null median at -13.8989.",
    detail="Bounded, and the record should be read with the gap in view rather than the verdict: the best corpus cell is "
           "0.83 nats from a genuinely decrypted plant, which is nearer than a comfortable null. Two things keep that from "
           "being a finding and both are stated here rather than buried. First, the sweep's artifact carries only the stage-1 "
           "row per page, so the decode column comes from the log's top candidate per block and cannot be re-ranked after the "
           "fact. Second, and this is the measurement that would settle it, the plant is a single 277-rune block while the "
           "sweep's closest cells are the short blocks, where a rigid 12-rune screen is underpowered - the same per-block "
           "plant column the queue asks for as row 5. Until that column exists this is a negative at the screen plus a "
           "best-cell comparison, not an unconditional exclusion. The second leg, the same library with the interrupter "
           "skipped, is in flight at 45 of 54 pages and will be filed separately rather than merged into this number.",
    evidence=["analysis/lane_529_texts.json", "analysis/lane_529.log", "analysis/lane_529_texts_fast.py"],
    exp="EXP-567-LIBRARY-ASIS")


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
