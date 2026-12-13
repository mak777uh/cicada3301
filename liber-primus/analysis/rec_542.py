"""File the per-block C9 plant column: the negative narrows, and the reason it was bounded is not the one given."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-569-C9-PERBLOCK", lane="567",
    question="Row 5 of the queue. K-INST-190 recorded the C9 V-NULL read over the corpus as bounded because its plant bar "
             "was pooled from 120- and 240-rune plants while the closest cells were the five shortest blocks. Does a plant "
             "built at each block's own length with that block's own family make the negative unconditional, or does it "
             "show something else?",
    method="For every page in the stored read, the best cell was located, then a plant was built at exactly that page's "
           "length, enciphered with that cell's family and sign and the same six seeds, and decoded by the same reader - "
           "each plant enciphered and decoded with the *same* stream, since an earlier version of this lane enciphered with "
           "one seed and decoded with others and measured zero recovery by construction. A page's bar counts as valid only "
           "if at least one of its six plants returns at least 0.90 of the planted positions, which is K-INST-188's rule: "
           "a bar the reader cannot clear on its own plant measures nothing. The gap is then page-local, plant minus cell, "
           "same length and same instrument.",
    result="54 pages. Only 28 have a valid bar. On those, the local gap runs from 1.6229 to more, median 1.9826: no cell is "
           "within 1 nat of its own plant, 16 of 28 are within 2. The pooled gaps over the same 28 rows are barely "
           "different (minimum 1.5650, median 1.9747), so length-matching changes the numbers hardly at all. On the other "
           "26 pages the reader fails to recover its own plant with every one of its six seeds - recovery 0.049 to 0.077 - "
           "so those cells carry no measured power. Length is not the driver: valid pages have median length 261 and void "
           "ones 263, with valid as short as 85 and void as long as 277. The driver is the family - ansi 8 of 15 void, "
           "drand48 9 of 12, py27 4 of 6, glibc 2 of 7, java 1 of 8, mt19937 2 of 6.",
    verdict="negative", artifact="analysis/lane_567_perblock_plant.json")

CLAIM = dict(
    id="K-INST-228", section="4. Mechanism recovery", lane="567", epistemic="established",
    text="The C9 V-NULL negative covers 28 of the 54 blocks, not 54. On those 28 the corpus cell sits at least 1.6229 nats "
         "below a plant of its own length and family (median 1.9826, none within 1 nat, 16 within 2). On the other 26 the "
         "reader does not recover its own plant with any of its six seeds - recovery 0.049 to 0.077 - so those cells have "
         "no measured power at all. The reason the negative was bounded was misidentified: length is not the driver "
         "(median 261 for valid pages against 263 for void ones), the family is - ansi 8 of 15 void, drand48 9 of 12, py27 4 "
         "of 6, glibc 2 of 7, java 1 of 8, mt19937 2 of 6.",
    detail="Two things this changes. First, the coverage claim: a pooled plant bar makes every cell look judged, and here "
           "half of them were judged by a reader that cannot read its own plant with their family, so the honest statement "
           "is 28 blocks covered rather than 54. Those 26 pages are named in the artifact. Second, the diagnosis: K-INST-190 "
           "attributed the bound to short blocks against a long plant, which this column refutes - the failures are spread "
           "evenly over length and concentrated in particular families, which points at the reader's admissibility filter "
           "interacting with the stream's structure rather than at a shortage of runes. The one caveat in the other "
           "direction: valid here means at least one of six seeds recovers, so a page is validated by its best draw, which "
           "is the same selection the scan applies and is therefore the right comparison; but it also means the "
           "per-page power is between 0.90 and 1.00 only where at least one draw worked, and a per-seed power curve is not "
           "what this lane measured.",
    evidence=["analysis/lane_567_perblock_plant.json", "analysis/lane_567_perblock_plant.py"],
    exp="EXP-569-C9-PERBLOCK")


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
