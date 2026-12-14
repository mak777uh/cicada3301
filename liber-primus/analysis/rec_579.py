"""Crib-drag fails on filtered ciphertext for a reason worth stating precisely.

The idea was cheap and had a real check: tier 1's plaintext is Wells, so if tier 2 is another passage of the same book, a crib
of sixty printed runes fixes the key at every phase and the commitment decides. That is true for a plain periodic cipher and
false here, and tier 1 says why in its own numbers. At the true offset with period eight the per-phase majority yields
[19, 24, 10, 6, 3, 20, 23, 19] against the known [20, 23, 19, 24, 4, 10, 6, 3]: ten mismatches in sixty runes, and a key that
is the truth rotated by two and corrupted, because the first doublet at printed position 2 spends an extra key symbol and
shifts every later phase. A drag that cannot recover the key from the plaintext it already knows cannot be pointed at a book.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-617-C20-CRIB-DRAG-FILTER", lane="704,705",
    question="Tier 1's plaintext is The Time Machine, so a crib-drag against the same book would fix tier 2's key at every "
             "phase without any language search. Does crib-dragging survive the LP2 doublet filter?",
    method="The book was fetched from Project Gutenberg (#35, 131 669 rune indices after transliteration with the greedy "
           "multi-letter rule) and the drag was written twice: first as a plain per-residue solve (key symbol at printed i is "
           "C_i - P_i, constant on i mod p), then as a majority solve that tolerates mismatches within a 60-rune crib and hands "
           "the recovered key to the strict-filter beam so the phase path could be reconstructed. Both were gated on tier 1, "
           "where the key and the whole digest are known: a drag that cannot reproduce 19 of 19 blocks there is not evidence "
           "about any other tier.",
    result="The gate fails, and the measurement of the failure is the result. At tier 1's true offset with period 8, ten of "
           "sixty residues disagree and the majority key is [19, 24, 10, 6, 3, 20, 23, 19] against the known "
           "[20, 23, 19, 24, 4, 10, 6, 3] - the truth rotated by two and corrupted, because the first doublet at printed "
           "position 2 spends an extra key symbol and shifts every later phase by one. No offset of the book was therefore "
           "searched: the instrument cannot validate itself on the one tier whose answer is known, so its silence on tiers 2 "
           "and 3 would carry no information. The book and the two drags remain in the tree as the starting point for a "
           "skip-aware version.",
    verdict="fail", artifact="analysis/lane_705_crib_filter.py")

CLAIM = dict(
    id="K-INST-278", section="2. C20, the sealed benchmark", lane="704,705", epistemic="bounded",
    text="Crib-dragging cannot be used on the C20 tiers as a search over the maker's book: under the LP2 doublet filter the "
         "per-phase key derived from a crib is corrupted by the first skip (tier 1: 10 mismatches in 60 runes at its true "
         "offset, key recovered as the truth rotated by two and then wrong), so a drag that cannot reproduce the known tier "
         "cannot test an unknown one. Alignment and key have to be inferred jointly, not read off a crib.",
    detail="Why this is recorded rather than worked around. The drag's whole economy is that a crib determines the key; the "
           "filter breaks exactly that, because whether a printed rune consumes one or two key symbols depends on the key "
           "itself. Three exits exist and none is cheap: a skip-aware depth-first walk over the crib (branching 2-3 per rune, "
           "multiplied by ~130 000 candidate offsets and 30 periods); tolerating the maker's light edits inside the crib (about "
           "5 % of runes, which multiplies the branching again); or knowing the passage in advance, which is what tier 1 had "
           "because the plaintext was already read. The book itself is staged under data/wells_time_machine.txt (Gutenberg "
           "#35, fetched this session) and the two drags are committed, so a skip-aware version starts from measured ground. "
           "Reopens if: a skip-aware drag reproduces tier 1 from the book untouched (it should, being that text) and then "
           "fails on tier 2.",
    evidence=["analysis/lane_704_crib_drag.py", "analysis/lane_705_crib_filter.py", "analysis/lane_703_gap_calibration.py",
              "data/wells_time_machine.txt"],
    exp="EXP-617-C20-CRIB-DRAG-FILTER")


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
