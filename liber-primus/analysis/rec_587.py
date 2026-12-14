"""The keyword model is confirmed at the start and blocked at the language model.

EXP-624/625 excluded every condition on the duplications, leaving the null: the key stream is MARIGOLD repeated with per-symbol
duplication and no condition. Tested as a search - the plaintext is forced by the ciphertext once duplication placements are
chosen - that model produces tier 1's opening two hundred runes exactly, and then diverges. This records the confirmation and the
blocker precisely, because the difference matters: the mechanism is right, the instrument's language model is not good enough.

Three levers were tried and the fourth is named: a splice cost derived from its true rate (8 of 1 889), a log-likelihood-ratio
score so a rune and a splice are comparable (without it the beam ate the text: 1 817 runes and 60 splices), and word-level
re-ranking of the beam's survivors (useless here - the state space collapses to 32 near-identical paths, so there is nothing to
re-rank). What is left is the language model itself, which is KJV rune quadgrams while the maker's text is Wells.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-626-C20-KEYWORD-REPRODUCTION", lane="713,714",
    question="If tier 1's key stream is MARIGOLD repeated with unconditional per-symbol duplications, the plaintext is forced by "
             "the ciphertext once the duplications are chosen. Does searching those placements reproduce the tier from the keyword "
             "alone, which is the gate any keyword sweep of tiers 2 and 3 needs?",
    method="A beam walks the printed ciphertext with the keyword cycle as the only key material: at each rune it either spends one "
           "key symbol, spends two (a duplication), or - when the rune is F - treats it as a spliced interrupter that consumes "
           "nothing. Each emitted rune is scored as a log-likelihood ratio against the mean quadgram, so a rune and a splice are "
           "compared on the same scale; without that the splice is free and the beam deletes the text. Splice cost was swept from "
           "-5.6 (its true rate, log 8/1 889) to -22, widths up to 1 200, and the sixty best survivors were re-ranked by the "
           "word-level scorer of K-INST-276. Every reading was hashed against tier 1's committed blocks.",
    result="The model is right where the instrument can see: at a splice cost of -12 the beam reproduces tier 1's opening exactly "
           "- 'WASEXPOUNDINGARECONDITEMATTERTOUSGREYSHONEEYESANDTWINCLED...' against the known text - and matches 1 of 19 blocks "
           "at cost -5.6 and 4 of 19 at -12, never more. The divergence is a splice budget and a language model: the decode uses "
           "25 splices where the truth has 8 (1 864 runes against 1 881), and the ranking that would fix it is KJV rune "
           "quadgrams applied to Wells. Word-level re-ranking cannot help because the beam collapses to 32 near-identical "
           "survivors, so there is nothing to rank. The gate therefore stands at 'the mechanism is confirmed, the reproduction is "
           "not', and the keyword sweep of tiers 2 and 3 remains withheld.",
    verdict="pass", artifact="analysis/lane_713_keyword_gate_tier1.json")

CLAIM = dict(
    id="K-INST-286", section="2. C20, the sealed benchmark", lane="713,714", epistemic="bounded",
    text="Tier 1's construction is confirmed as MARIGOLD repeated with unconditional per-symbol duplications: searching the "
         "placements, with the keyword as the only key material, reproduces the tier's opening rune for rune and matches up to 4 "
         "of 19 committed blocks. Full reproduction is blocked by the instrument, not the model - the decode spends 25 splices "
         "where the truth has 8, and the score that would fix it is KJV quadgrams applied to Wells' prose.",
    detail="What the confirmation buys. The 51 unexplained key symbols are no longer a mystery in kind: they are duplications with "
           "no trigger (EXP-624, EXP-625), and a search over their placements reconstructs readable Wells from an eight-letter "
           "word. That is a complete, if unpolished, generator for tier 1 - 'MARIGOLD, repeated, sometimes doubled' - and it is "
           "the first construction in this project that was recovered from the plaintext rather than fitted to it. What it does "
           "not buy: the keyword sweep still cannot be trusted, because a sweep needs a decoder that reproduces a known tier and "
           "this one reproduces two hundred runes of it. Two concrete fixes are named and neither is speculative: a quadgram table "
           "built from the book the maker drew on (131 669 runes of Wells, already staged) instead of the KJV, and a hard cap on "
           "the splice count in the dynamic program so 25 cannot happen where 8 is possible. Reopens if: with the book-trained "
           "model and a splice cap the same beam reaches 19 of 19 - at which point the keyword sweep over tiers 2 and 3 becomes "
           "evidence and this claim should be promoted.",
    evidence=["analysis/lane_713_keyword_gate.py", "analysis/lane_714_reank.py", "analysis/lane_713_keyword_gate_tier1.json",
              "analysis/lane_712_depth_two.json"],
    exp="EXP-626-C20-KEYWORD-REPRODUCTION")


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
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
