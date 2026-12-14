"""Two facts about the maker's book, and one correction to our own instrument.

The book is confirmed. Tier 1's read plaintext matches The Time Machine exactly over its first twenty runes at book offset 408,
so the maker used that text and our reading of it is the same string the maker enciphered. That fixes the source of tier 1 and
makes an edit rate measurable rather than assumed.

The correction is the important part. A skip-aware crib walk - the fix K-INST-278 asked for, where a skip is an equation in
the key rather than something to average over - finds no key at all on tier 1's own crib, and the reason is not the walk.
With tier 1's known key in hand, the strict-filter beam decodes 1 889 runes and zero of nineteen blocks: the strict rule does
not reproduce tier 1. So the tier is not a strict-filter cipher, and every crib instrument built on the strict rule is
untestable against it - which is also what lane_689 found from the other direction when full-tier strict inversion returned
nothing. The negatives in EXP-613 and EXP-615 are statements about the strict model and were written that way; this is the
measurement showing why that wording matters.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-618-C20-BOOK-ANCHOR-STRICT-LIMIT", lane="706",
    question="K-INST-278 said the crib drag failed because the per-phase majority cannot survive a skip, and proposed a "
             "skip-aware walk that treats a skip as an equation in the key. Does that walk validate on tier 1, and if not, is "
             "the walk or the model at fault?",
    method="Tier 1's read plaintext was matched against the book by exact twenty-rune anchoring, which locates the passage and "
           "fixes the maker's source. A skip-aware walk was then run over tier 1's own crib at that offset: at each printed "
           "rune the key symbol is either c - p, or a spent-and-discarded symbol making the previous cipher rune followed by "
           "c - p, with up to eight editorial edits allowed in sixty runes. Separately, the strict-filter beam was given tier 1's "
           "known key [20, 23, 19, 24, 4, 10, 6, 3] and asked to decode the whole tier.",
    result="The anchor is exact: tier 1's plaintext begins at book offset 408, twenty runes identical, so the maker's source is "
           "The Time Machine and our reading is the maker's string. The walk then returns zero keys, and the control explains "
           "why: with the true key the strict-filter beam produces 1 889 runes and 0 of 19 committed blocks. The strict rule "
           "therefore does not generate tier 1 - consistent with lane_689, where full-tier strict inversion also returned "
           "nothing - and a crib walk restricted to strict skips cannot validate against it. The instrument is filed as "
           "unvalidatable rather than negative, and the model's failure is the finding.",
    verdict="fail", artifact="analysis/lane_706_skip_aware_drag.py")

CLAIM = dict(
    id="K-INST-279", section="2. C20, the sealed benchmark", lane="689,706", epistemic="established",
    text="Tier 1's plaintext is Wells' The Time Machine and begins at book offset 408 of the Gutenberg text (twenty runes "
         "identical). The tier is not a strict-filter cipher: with its known key in hand, the strict-filter beam decodes 1 889 "
         "runes and matches 0 of 19 committed blocks, which is why a skip-aware crib walk finds no key on tier 1's own crib. "
         "Crib-dragging the book is therefore unvalidatable with our instrument, and our strict-filter negatives describe the "
         "strict model rather than the maker's mechanism.",
    detail="Why this changes how our own results should be read. EXP-613 and EXP-615 report that tiers 2 and 3 are not "
           "periodic-key additive ciphers through the strict doublet filter at periods 8-24; that wording is exact and stands. "
           "What does not stand is any implication that the strict filter is what tier 1 used, or that a mechanism outside it "
           "is excluded - tier 1 itself is outside it, and tier 1 is solved. So the strict-filter family is one member of the "
           "space, our instrument covers one member, and the maker's own tier sits elsewhere. What this also fixes is the "
           "source: knowing that tier 1 is contiguous Wells at offset 408 gives an edit rate to measure (our span analysis put "
           "it near 5 %, the twenty-rune anchor shows stretches that are exact), and it makes a crib attack a question of "
           "modelling the real mechanism rather than of finding the book. Reopens if: the maker's soft mechanism is recovered, "
           "at which point the drag can be re-run with it and validated on tier 1.",
    evidence=["analysis/lane_706_skip_aware_drag.py", "data/wells_time_machine.txt", "analysis/lane_689_strict_filter.py"],
    exp="EXP-618-C20-BOOK-ANCHOR-STRICT-LIMIT")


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
