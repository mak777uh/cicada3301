"""File the convention matrix and the C9 re-read under the book's own convention."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-574-CONVENTION-MATRIX", lane="574",
    question="Three turns in a row went wrong the same way: a plant enciphered in one orientation while the decoder inverted "
             "another. K-INST-215 found the same class in the F convention, where a plant built the book's way reads at 0.178 "
             "while a skip-aware read recovers 1.0000. Which instrument can read which plant, checked mechanically rather "
             "than by attention?",
    method="A plant of 247 runes with 15 interrupters was enciphered in every combination of sign (-1 and +1) and "
           "interrupter convention (F consumes a key step, F consumes none), and read by both instruments in the tree - the "
           "C9 V-NULL reader and the stream repair decoder - at both signs where the instrument has one. Deliberately "
           "mismatched cells were included on purpose, because a mismatch that looks like a weak signal is what cost three "
           "turns. For the interrupter-skipped convention the reader's rigid key indexing was expressed by zeroing the key "
           "at each frozen interrupter, which makes p = C + sign*0 = F there.",
    result="The reader is clean in sign and not clean in the interrupter. With a rigid key: 1.0000 at sign -1 and 1.0000 at "
           "sign +1 when the interrupter consumes a step; 0.0567 and 0.0648 when it does not - which is the convention the "
           "book's own solved pages demonstrate. Every planted mismatch reads 0.0243 to 0.0486, so the sign is handled "
           "correctly. Zeroing the key at the interrupter restores 1.0000 and 0.9960, so the skipping convention is "
           "expressible without touching the reader. The stream repair decoder recovers 1.0000 under both interrupter "
           "conventions when the convention is expressed in the stream, and it has no sign parameter at all.",
    verdict="pass", artifact="analysis/lane_574_conventions.json")

EXP2 = dict(
    id="EXP-575-C9-FSKIP", lane="575",
    question="Every C9 V-NULL negative in this tree was read with the interrupter consuming keystream, where the reader "
             "recovers 1.0000 - but the book's solved pages show F consuming nothing, where the same reader recovers 0.065. "
             "Is the class null under the convention the book actually uses?",
    method="The whole read was repeated under the F-skipped convention using lane 574's recipe: the key stream is zeroed at "
           "each interrupter position and uncompressed elsewhere, so the rigid reader reproduces the skipping exactly. All "
           "54 blocks, six families, six seeds, both signs. Every cell is judged against a plant built at the same block's "
           "length in the same convention and family, with a sign-aware and convention-aware encoder, and a plant that fails "
           "to recover marks the cell unmeasured rather than null.",
    result="648 cells, 648 measured, bar recovery minimum 0.972, zero hits. Closest gap 1.4491 nats, median 1.9734. So the "
           "C9 class is null under the book's own convention as well, and for the first time every cell of that read has a "
           "bar that was demonstrated to work at its own length in its own convention.",
    verdict="negative", artifact="analysis/lane_575_c9_fskip.json")

CLAIM1 = dict(
    id="K-INST-232", section="4. Mechanism recovery", lane="574", epistemic="established",
    text="The C9 reader is convention-clean in sign and not in the interrupter. With a rigid key it recovers 1.0000 at both "
         "signs when the interrupter consumes a keystream step, and 0.0567 / 0.0648 when it does not - the convention the "
         "book's solved pages demonstrate. Planted mismatches read 0.0243-0.0486, so the sign is handled. Zeroing the key at "
         "a frozen interrupter restores 1.0000 and 0.9960 without touching the reader.",
    detail="This is the mechanical version of the check that three turns of this work needed and did not have: a plant and a "
           "decoder must agree on orientation, and a bare recovery number cannot tell you that they do. The matrix exists so "
           "the next lane can cite a cell instead of rediscovering the mismatch. It also produces something usable rather "
           "than a caution: the zeroing recipe means the whole C9 class can be read in the book's own convention at no cost "
           "and with demonstrated power, which EXP-575-C9-FSKIP then did. The remaining asymmetry is in the other direction: "
           "the stream repair decoder has no sign parameter at all, so every read it has made is sign -1 only, and that is "
           "recorded as a limit of the instrument rather than a choice.",
    evidence=["analysis/lane_574_conventions.json", "analysis/lane_574_conventions.py"],
    exp="EXP-574-CONVENTION-MATRIX")

CLAIM2 = dict(
    id="K-INST-233", section="4. Mechanism recovery", lane="575", epistemic="established",
    text="The C9 V-NULL class is null under the book's own convention, with every cell measured: 648 cells over 54 blocks, six "
         "families, six seeds and both signs, bar recovery minimum 0.972, zero hits, closest gap 1.4491 nats and median "
         "1.9734. Together with K-INST-231, which covers the same class with the interrupter consuming keystream, the class "
         "is now closed in both conventions the book could use.",
    detail="The value is not the null, which was already known under the other convention, but that this read has a bar "
           "demonstrated at each block's own length *and* in the same convention - the two things K-INST-190 was bounded by "
           "and K-INST-228 got wrong. The mechanism by which it was possible is K-INST-232's zeroing recipe, which needs no "
           "change to the vendored reader: at a frozen interrupter the ciphertext is F and the plaintext is F, so the reader "
           "needs K = 0 there and its rigid indexing then reproduces the skip. Two limits worth stating: the six families are "
           "the same six the tree already sweeps, so this is a convention re-read and not new key material; and the reader "
           "remains a V-NULL reader, so a cipher that inserts nulls anywhere rather than only at repeats is outside it, as "
           "K-INST-188 measured (0.04-0.45 recovery on free-skip plants).",
    evidence=["analysis/lane_575_c9_fskip.json", "analysis/lane_575_c9_fskip.py"],
    exp="EXP-575-C9-FSKIP")


def main():
    for e in (EXP1, EXP2):
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", e["lane"]], check=True)
    for c in (CLAIM1, CLAIM2):
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
