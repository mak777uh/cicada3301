"""File the publication: the tier-1 partial credit is now an issue in the benchmark's own repository."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

CLAIM = dict(
    id="K-INST-261", section="3. Instruments and their limits", lane="publication", epistemic="established",
    text="The C20 tier-1 partial-credit reading was published to the benchmark's repository as issue #50 "
         "(Dukotah/cicada3301) on 2026-12-14, with the matched block hashes, the reading as runes, the method and a "
         "verification snippet that needs none of this project's code.",
    detail="Published through the account's own authenticated gh CLI after two automated routes failed: the workspace's "
           "GitHub App has no write permission on that repository (403 on both issue creation and commenting), and the "
           "browser-automation service could not connect its Chrome extension. Worth recording because it is the first time "
           "anything from this map has been put in front of an external reader as a claim with its evidence attached, and "
           "because the claim is deliberately narrow: 15 of 19 blocks and no whole-plaintext match.",
    evidence=["docs/C20-TIER1-ISSUE.md", "analysis/C20-ISSUE-BODY.md", "analysis/c20/tier1_read_lane631.txt"],
    exp="EXP-596-C20-BLOCK-CREDIT")


def main():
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
