"""File the body-as-one-stream read: what it settles at periods 2 and 3, what it stalls on at 4, and the pair instrument."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-585-CONTINUOUS-PERIODIC", lane="589",
    question="Every periodic read in this map decodes a ~250-rune block with the key starting at its first rune. K-STAT-19 "
             "concluded the stream runs continuously across the body, and under a period-L key the phase of a page is then "
             "not free - it is whatever the book's runes before it sum to. Does reading all 12 441 runes at once, which "
             "searches every rotation of the key at the same time, change the answer at short periods?",
    method="The body concatenated with the interrupters stripped and decoded by the batched climb at 128 restarts; the bar "
           "a plant of the body's own length enciphered the book's way with a periodic key of the same length and "
           "certified by the margin it holds over an independent-key plant through the same climb; the null that "
           "independent-key plant. A cell is unmeasured unless the plant separates from the null by at least one nat, "
           "because otherwise the climb has found nothing on the plant and a corpus number would be a null of the search.",
    result="Period 2: bar -10.9968, null -13.8271, body -13.8036, gap 2.8067 nats. Period 3: bar -11.0492, null -13.7669, "
           "body -13.7583, gap 2.7091. Period 4: the climb cannot separate its own plant at all (bar -13.6354 against null "
           "-13.7461, 0.11 nats, positional recovery 0.1739), so the cell is unmeasured, and the cost per length had grown "
           "to 851 s from 227 s. Period 21 was unmeasured the same way (0.02 nats).",
    verdict="negative", artifact="analysis/lane_589_cont_a.json")

CLAIM = dict(
    id="K-INST-244", section="3. Instruments and their limits", lane="589", epistemic="bounded",
    text="Read as one 12 441-rune stream - which is the only reading under which K-STAT-19's continuity makes the phase "
         "non-free - periods 2 and 3 are null with gaps of 2.8067 and 2.7091 nats against plants that certify, and the "
         "instrument stalls from period 4, where the climb cannot separate its own plant from an independent-key plant "
         "(0.11 nats) and every later cell is unmeasured rather than negative.",
    detail="The value of this lane is the reading, not the numbers: it is the first in the map that lets one key run "
           "across the whole body, and at periods 2 and 3 it answers with a margin no near miss approaches. What it also "
           "shows is that the climb does not scale to this length - not because the body is large but because the plant "
           "stops being recoverable, which is the same ceiling lane 581 measured per block, arriving at period 4 instead "
           "of 19 because the search space now has the whole book to fit and the same budget of restarts. Bounded by "
           "three measured lengths, by the plant being a transliterated KJV rather than the book's own cleartext, and by "
           "the retry filter being present in the plant but not searched for: the phase path of a repair is absorbed by "
           "the climb, but a repair count that the climb cannot explain leaves the plant unrecovered.",
    evidence=["analysis/lane_589_cont_a.json", "analysis/lane_589_cont_b.json",
              "analysis/lane_589_continuous_periodic.py"],
    exp="EXP-585-CONTINUOUS-PERIODIC")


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
