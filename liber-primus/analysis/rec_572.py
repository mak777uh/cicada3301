"""File the cluster quads and the edit-script measurement, and record the submission."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

E1 = dict(
    id="EXP-608-C20-CLUSTER-QUADS", lane="683",
    question="Three corrections anywhere are being swept; what about four, restricted to the two places where the tail stops "
             "being English?",
    method="Every four-position subset of the thirty-four runes around 'peopl nsjoo talc' and 'don now', each position taking "
           "any of the eight runes the key can supply there, 111 348 776 hash tests.",
    result="Negative. Together with the six-correction sweep at the word model's wildcards and the four-correction sweep over "
           "the whole tail, the tail's difference from the reading is now known not to be four key-value corrections in the "
           "damaged clusters either.",
    verdict="negative", artifact="analysis/lane_683_tail_cluster_quads.json")

E2 = dict(
    id="EXP-609-C20-EDIT-SCRIPT", lane="684",
    question="If the maker edited the book on a schedule - every nth word dropped - the schedule would be measurable in the "
             "eighteen verified blocks and could be applied to the nineteen we cannot read.",
    method="Aligned the 1 800 verified runes to the source novel with difflib and read off the edit script: which spans were "
           "deleted from the book, which inserted, and the distances between them. The passage was located by scoring every "
           "sixty-rune window.",
    result="Negative, and mildly informative: 38 deletion blocks and 66 insertion blocks over 1 800 runes, with gaps between "
           "edits of 41, 53, 59, 47, 29, 99, 5, 40, 20, 8, 131 … - no periodicity in the histogram, and the insertion lengths "
           "spread over 1 to 16 runes. The edits are also finer than the commitment file's summary implies: 'word drops and "
           "adjacent swaps' understates them, because there are letter-level differences too. That is why the book stopped "
           "being able to localise the tail.",
    verdict="negative", artifact="analysis/lane_684_edit_script.json")

CLAIM = dict(
    id="K-INST-271", section="3. Instruments and their limits", lane="683-684", epistemic="bounded",
    text="The maker's editing of the source novel is not periodic: over the eighteen verified blocks it consists of 38 "
         "deletion spans and 66 insertion spans with irregular gaps and lengths from one to sixteen runes, plus letter-level "
         "differences that the commitment file's phrase 'word drops and adjacent swaps' does not mention. No schedule exists "
         "to transfer from the readable blocks to the tail.",
    detail="Filed as bounded rather than established because the alignment itself carries the uncertainty: the passage offset "
           "was located by a sixty-rune window that matches 40 of 60, so individual edit positions could be off by a rune or "
           "two. The negative does not depend on that precision - a schedule would show up as a spike in the gap histogram, "
           "and the histogram is flat over 5 to 180 runes. The practical consequence is that the book can no longer serve as a "
           "position prior for the tail, which is what the earlier book-guided successes had relied on.",
    evidence=["analysis/lane_684_edit_script.json", "analysis/lane_683_tail_cluster_quads.json"],
    exp="EXP-608-C20-CLUSTER-QUADS")


def main():
    subprocess.run(LED + ["experiment", "--id", E1["id"], "--question", E1["question"], "--method", E1["method"],
                          "--result", E1["result"], "--verdict", E1["verdict"], "--artifact", E1["artifact"],
                          "--lane", E1["lane"]], check=True)
    subprocess.run(LED + ["experiment", "--id", E2["id"], "--question", E2["question"], "--method", E2["method"],
                          "--result", E2["result"], "--verdict", E2["verdict"], "--artifact", E2["artifact"],
                          "--lane", E2["lane"]], check=True)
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
