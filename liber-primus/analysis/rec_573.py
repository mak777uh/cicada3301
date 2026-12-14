"""File the tier-2/3 key climb, with the calibration that makes the number mean something."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-610-TIER-CLIMB", lane="686-687",
    question="Tier 1's period-eight key was found by climbing a language score rather than guessed. Do tiers 2 and 3 fall to "
             "the same instrument at any period a coordinate descent can move?",
    method="Coordinate descent on the key entries, maximising the mean quadgram log-probability of the decryption, from six "
           "random restarts at periods 8 and 16 and three at periods 32 and 64, for both tiers; every resulting plaintext "
           "hashed against that tier's own committed block set. The same score on the eighteen verified tier-1 blocks is the "
           "calibration: -10.879.",
    result="Negative. Best scores are -14.699 / -14.585 at periods 8 and 16 and -14.496 / -14.277 at 32 and 64 for tier 2, "
           "-14.716 / -14.599 / -14.495 / -14.247 for tier 3: three to four nats per quadgram below the text we know is right, "
           "which is the level of noise, and no block hash at any period. The keys the descent lands on are unstructured and "
           "differ per restart, which is what a fit to noise looks like. Longer keys score higher precisely because they fit "
           "more freely, so their scores carry less information than the short ones; only a hash would have meant anything, "
           "and none came.",
    verdict="negative", artifact="analysis/lane_687_tier_longkey.json")

CLAIM = dict(
    id="K-INST-272", section="3. Instruments and their limits", lane="686-687", epistemic="bounded",
    text="Tiers 2 and 3 of the C20 benchmark are not readable with a periodic additive key of period 8, 16, 32 or 64 found by "
         "language-score descent: the best fits sit three to four nats per quadgram below verified English and no block "
         "matches. Whatever keys those tiers use, they are not reachable by the instrument that recovered tier 1's.",
    detail="The calibration is the point of the entry. A climb's score is only meaningful against the score of text known to "
           "be right, which is -10.879 here; without that number, -14.5 looks like a near miss when it is noise. Bounded "
           "rather than established because the search space is enormous - a non-periodic stream, a period beyond 64, or a "
           "construction with any decoy structure at all are outside what was tried, and tier 1 itself needed decoy decisions "
           "plus phase repairs to read, none of which this climb models.",
    evidence=["analysis/lane_686_tier_climb.json", "analysis/lane_687_tier_longkey.json",
              "analysis/lane_681_tiers_share_key.json"],
    exp="EXP-610-TIER-CLIMB")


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
