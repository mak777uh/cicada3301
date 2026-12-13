"""File the autokey primer read under the skip convention: the fifth family to hold both ways."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-560-AUTOKEY-SKIP", lane="555",
    question="Lane 547 closed autokey under an unknown primer of length 1-3 on the raw rune stream, in the only arm with "
             "power (length 3, additive, 2.4596 nats of plant separation). Under the interrupter-skipped convention the "
             "ciphertext is the F-stripped core, so does that verdict hold?",
    method="The same vectorised search over all 24 389 primers of length 3, additive, on each block with F removed, with "
           "the gate rebuilt on a stripped plant: the true primer must be recovered and the plant must separate from a "
           "uniform-random block before any corpus cell counts.",
    result="Gate holds under the stripped construction: plant -11.3241 with primer [5, 11, 27] recovered, random -13.6786, "
           "separation 2.3546. Corpus: 54 blocks, 0 hits, closest gap 2.0092 nats, median -13.6438 against the random "
           "arm's -13.6786 - the book sits on the noise level again. So the autokey verdict holds under both conventions.",
    verdict="negative", artifact="analysis/lane_555_autokey_skip.json")

CLAIM = dict(
    id="K-INST-218", section="5. External keys and the string-seed class", lane="555", epistemic="bounded",
    text="Autokey under an unknown primer of length three is null under the interrupter-skipped convention as well as under "
         "the raw one: 54 blocks, zero hits, closest gap 2.0092 nats, median at the noise level, behind a gate that "
         "recovers the true primer with 2.3546 nats of separation. Five families now hold in both directions.",
    detail="The two conventions give the same verdict by different arithmetic, which is the useful part: under the raw "
           "convention the primer search has to fight a flat landscape because a wrong primer only corrupts every third "
           "position, and under the stripped convention it fights the same landscape over a shorter stream. Both land on "
           "noise. Bounded as the original: primer length above three, the subtractive convention and a 240-rune window "
           "remain unread.",
    evidence=["analysis/lane_555_autokey_skip.json", "analysis/lane_555_autokey_skip.py"],
    exp="EXP-560-AUTOKEY-SKIP")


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


if __name__ == "__main__":
    main()
