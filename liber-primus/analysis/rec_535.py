"""File the click family, its prior, and the self-referential bar that briefly made it look like a hit."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-561-CLICK", lane="556",
    question="A keystream that advances by a fixed step modulo 29 - k_i = (a*i + b) mod 29 - is a period-29 key whose period "
             "is the alphabet itself: not a keyword (periods 1-18 are closed), not a PRNG, not a text. The map had no record "
             "of it. Does it read?",
    method="All 841 streams (29 steps x 29 intercepts, the intercept absorbing the page phase), both signs, both "
           "interrupter conventions, on all 54 blocks: a rigid quadgram screen over the whole matrix of streams first, then "
           "the exact repair-aware decoder on each block's best three, judged against a progression plant at the longest "
           "block length. Separately, the doublet identity of lane 544/545 predicts each step's corpus doublet rate as "
           "q(-a), so the prior can be stated before the read.",
    result="Prior: no step predicts the body's 0.698 % rate - the closest are a = 4 and a = 11 at 1.584 % - so the family "
           "was excluded by the corrected null before it was read, and the read agrees. Gate: (a=7, b=11) comes back first "
           "at -11.2191 on a 240-rune plant. Plant bar at the longest block: -11.2178 (277 runes, 0 repairs). Corpus, raw "
           "convention: 54 blocks, 0 hits, closest gap 2.3096 (page 72). F-stripped: 54 blocks, 0 hits, closest gap 2.3409 "
           "(page 67). One instrument defect caught mid-run and recorded: the first version used the maximum screen score "
           "over all corpus blocks as the bar, which made page 72 a hit at 0.0294 by construction - a cell cannot be close "
           "to a bar made of the cells.",
    verdict="negative", artifact="analysis/lane_556_click.json")

CLAIM = dict(
    id="K-INST-219", section="5. External keys and the string-seed class", lane="556", epistemic="bounded",
    text="The click family is not the key: an additive keystream advancing by a fixed step modulo 29, over all 841 streams, "
         "both signs and both interrupter conventions, gives 54 blocks with zero hits and a closest gap of 2.3096 nats "
         "(raw) and 2.3409 (F-stripped) against a progression plant at -11.2178. The corrected doublet null had already "
         "excluded it: no step predicts less than 1.584 % where the body shows 0.698 %.",
    detail="The value here is the agreement between a prior and a read rather than either alone: K-INST-203 says a "
           "keystream's adjacent-difference distribution decides the corpus doublet rate, and for a progression that "
           "distribution is a single value, so the whole family's predicted rates can be tabulated before any decode. They "
           "range from 1.58 % to 5.4 % and the body sits below all of them, which is what a null looks like when it is "
           "predicted rather than discovered. Bounded by the construction: a progression modulo 29, not a progression over "
           "a page, not a progression with interruptions, and not the repair-mechanism variants of it beyond what the exact "
           "decoder allows.",
    evidence=["analysis/lane_556_click.json", "analysis/lane_556_click.py"],
    exp="EXP-561-CLICK")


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
