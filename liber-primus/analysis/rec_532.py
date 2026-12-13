"""Eleventh intake: two of its four fixes verified here and applied, with one count corrected."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-558-INTAKE11-VERIFY", lane="558",
    question="The eleventh intake says two of the frontier's 26 claims are only unverified because their artifacts were "
             "believed absent: K-EXT-03 (the payload as meta-parameters, needing analysis/pp49_51/canon_256.bin) and "
             "K-EXT-04 (a community hints list). Are they absent here, and do the intake's numbers hold?",
    method="Look for the files, then re-measure rather than re-quote: the canonical payload's sha256, whether all 32 "
           "variants reduce to its mod-29 stream, whether canon_256_decpref.bin differs in bytes and in stream; and for the "
           "hints list, its length and the presence of each item the claim enumerates.",
    result="Both files are in the tree and the claims were unverified against their own repository. canon_256.bin is 256 "
           "bytes, sha256 4c8dc85531d25679..., and all 32 variant files reduce to exactly its mod-29 stream; "
           "canon_256_decpref.bin differs in 6 of 256 bytes and its mod-29 stream differs, so the refuted variant stays "
           "refuted. The hints file is 228 lines and carries telnet (3), wisdom (2), trailing-space (2), the onion "
           "p7amjopgric7dfdi (2) and primes (4); one figure does not reproduce - the intake reports 18 mentions of the 2012 "
           "P.S. number and the file has 4 occurrences of 2012.",
    verdict="pass", artifact="analysis/pp49_51/canon_256.bin")

PROMOTE = [
    ("K-EXT-03", "bounded",
     "artifact was in the tree all along: analysis/pp49_51/canon_256.bin (256 B, sha256 4c8dc855...), and all 32 variants "
     "in analysis/pp49_51/variants/ reduce to its mod-29 stream while canon_256_decpref.bin differs in 6 of 256 bytes and "
     "in stream, which is the variant the claim already refuted. Bounded because it is a statement about our reading of "
     "the payload, not about its meaning"),
    ("K-EXT-04", "bounded",
     "the list is in the tree at corpus/H-branch-recovery/recovered/claude_master-roadmap-libra-qk527u/sources/"
     "community/krisyotam_HINTS-NEVER-USED.md, 228 lines, and every item the claim enumerates is located in it by line. "
     "Bounded because a list is exactly as much evidence as a list: it says what the community recorded, not that any "
     "item is live"),
]

ATTACH = [
    ("K-EXT-03", ["analysis/pp49_51/canon_256.bin"]),
    ("K-EXT-04", ["corpus/H-branch-recovery/recovered/claude_master-roadmap-libra-qk527u/sources/community/"
                  "krisyotam_HINTS-NEVER-USED.md"]),
    ("K-EX-08", ["analysis/lane_520b_familycheck.json"]),
]


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
    for cid, paths in ATTACH:
        for p in paths:
            subprocess.run(LED + ["attach", "--id", cid, "--evidence", p], check=True)
    for cid, to, reason in PROMOTE:
        subprocess.run(LED + ["promote", "--id", cid, "--to", to, "--reason", reason], check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
