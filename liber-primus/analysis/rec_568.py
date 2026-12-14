"""File the eighteenth block, the two-span repair, and the corrected cycle length of the bash-4.2 generator."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

E1 = dict(
    id="EXP-601-C20-EIGHTEEN", lane="657-660",
    question="Blocks 3, 11, 15 and 16 each needed one local shift of the key phase and block 9 needed two isolated skips. "
             "Do the blocks that resist both - 2, 4 and 18 - need two separate phase spans at once?",
    method="Every pair of disjoint spans inside a block, each shifted by one or two key steps in either direction: 1 929 501 "
           "boundary combinations and four sign pairs per block, 13.6 million hashes for block 2 and 12.4 million for block "
           "4, then 7.7 million for the tail. The result was rebuilt from scratch in a separate program that re-derives the "
           "phase path, applies the four recorded pair repairs plus the two block-9 skips plus the new spans, and hashes all "
           "nineteen blocks, so the verification does not reuse the search's state.",
    result="Blocks 2 and 4 fall. Block 2 needs -1 over runes 2-4 and -1 over runes 6-7, which together is a single "
           "seven-rune shift; block 4 needs +1 at rune 28 and +1 over runes 61-64. Rebuilt independently: eighteen of "
           "nineteen committed block hashes now match, blocks 0 through 17, and the reading is "
           "analysis/c20/tier1_read_lane660.txt. Only the last block, the eighty-two-rune tail, still differs, and its "
           "combined length-and-phase search is still running.",
    verdict="pass", artifact="analysis/c20/tier1_read_lane660.txt")

C1 = dict(
    id="K-INST-265", section="3. Instruments and their limits", lane="657-660", epistemic="established",
    text="Eighteen of the nineteen committed C20 tier-1 block hashes are reproduced from the printed runes alone. The "
         "repairs that were needed are all local shifts of the key phase - one span in blocks 3, 11, 15 and 16, two "
         "isolated one-position skips in block 9, one seven-rune shift in block 2 and two shifts in block 4 - and each "
         "block's plaintext is therefore fixed, not merely plausible.",
    detail="A block hash is 256 bits, so an eighteen-block crossing cannot be a fit: the plaintext of those blocks is the "
           "committed one. What the phase spans describe is how that plaintext sits against the flat key cycle, and the "
           "description is consistent across every block, which is why the same search shape that opened block 9 also "
           "opens 2 and 4. The independent rebuild matters: it re-derives the phase path from decode_align and applies only "
           "the recorded specs, so the sweep's own bookkeeping is not trusted. The tail remains, and it is now the only "
           "block that does: its span sweeps are negative for one span at any offset up to seven and for two spans at one "
           "and two steps, so if it is a phase object at all it needs three spans.",
    evidence=["analysis/lane_658_two_excursions.json", "analysis/lane_660_verify.json", "analysis/c20/tier1_read_lane660.txt",
              "analysis/lane_661_tail_spans.json", "analysis/lane_663_tail_words.json"],
    exp="EXP-601-C20-EIGHTEEN")

E2 = dict(
    id="EXP-602-BASH42-CYCLE", lane="665",
    question="An external reviewer rejected our claim that a 343 896-phase pass covers only about 40 percent of the "
             "bash-4.2 generator's state space, saying 868 183 is a first-collision step (mu + lambda) and the cycle is "
             "343 896 with no proper divisor. Who is right?",
    method="Brent's algorithm run directly on the reviewer's generator (bash4.2 compiled ILP32, Lehmer with the "
           "123459876 zero-reseed), from the three seeds they named, which returns mu and lambda separately rather than "
           "their sum. Then minimality: 343 896 = 2^3 * 3 * 7 * 23 * 89, and for each prime p the periodicity of "
           "lambda/p is tested against a full cycle of the sequence.",
    result="The reviewer is right. mu = 210 014, 499 658 and 439 365 for seeds 1, 3301 and 123 459 876, while lambda is "
           "343 896 for all three, so mu + lambda is seed-dependent and our 868 183 was one seed's first collision. No "
           "proper divisor is a period: 171 948, 114 632, 49 128, 14 952 and 3 864 all fail over the full cycle. The "
           "forty-percent-coverage conclusion is withdrawn; the true residual point is that a seed whose transient is long "
           "has not entered the cycle, and the largest mu measured here is 499 658, so one pass does not cover every "
           "seed's pre-period.",
    verdict="pass", artifact="analysis/lane_665_brent_check.json")

C2 = dict(
    id="K-INST-266", section="3. Instruments and their limits", lane="665", epistemic="superseded",
    text="The bash-4.2 ILP32 generator has a recurrent cycle of exactly 343 896 states, the same from every seed, and no "
         "proper divisor of that length is a period. A one-cycle phase pass therefore covers the whole recurrent cycle; "
         "the earlier claim that it covers about forty percent was a misreading of a first-collision step as a cycle "
         "length, and is withdrawn.",
    detail="Measured with Brent's algorithm from seeds 1, 3301 and 123 459 876: lambda 343 896 three times, mu 210 014, "
           "499 658 and 439 365. The figure 868 183 that our audit used is mu + lambda for one seed. What survives is a "
           "statement about seeds rather than about the phase space: transients reach half a million states, so a sweep "
           "that assumes every seed is already on the cycle misses the seeds whose orbit has not arrived yet. Filed as "
           "superseded rather than established because the claim it replaces was ours and the correction is the "
           "reviewer's, verified here independently.",
    evidence=["analysis/lane_665_brent_check.json", "analysis/C20-REPLY-PR39.md"],
    exp="EXP-602-BASH42-CYCLE")


def main():
    subprocess.run(LED + ["experiment", "--id", E1["id"], "--question", E1["question"], "--method", E1["method"],
                          "--result", E1["result"], "--verdict", E1["verdict"], "--artifact", E1["artifact"],
                          "--lane", E1["lane"]], check=True)
    cmd = LED + ["claim", "--id", C1["id"], "--section", C1["section"], "--lane", C1["lane"],
                 "--epistemic", C1["epistemic"], "--text", C1["text"], "--detail", C1["detail"],
                 "--experiment", C1["exp"]]
    for ev in C1["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["experiment", "--id", E2["id"], "--question", E2["question"], "--method", E2["method"],
                          "--result", E2["result"], "--verdict", E2["verdict"], "--artifact", E2["artifact"],
                          "--lane", E2["lane"]], check=True)
    cmd = LED + ["claim", "--id", C2["id"], "--section", C2["section"], "--lane", C2["lane"],
                 "--epistemic", C2["epistemic"], "--text", C2["text"], "--detail", C2["detail"],
                 "--experiment", C2["exp"]]
    for ev in C2["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
