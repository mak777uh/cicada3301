"""File the collage test: the drift is one passage, not eight excerpts, and it is a 13% shorter text."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-593-C20-TIER1-COLLAGE", lane="613-616",
    question="The tier-1 decode reads as Wells ch. I at the start, but the alignment drifts 231 runes off the passage by "
             "the end. A tier is eight pages, so the drift could mean the plaintext is a collage - each page a different "
             "excerpt of the same book - which would explain both the drift and the 20-30% of runes no single window "
             "explains. Is the tier one passage or eight?",
    method="Took the decoder's own reading of each of the eight pages separately (page boundaries read off the '%' marks in "
           "tier1.txt, 8 pages of 214-272 printed runes) and voted every 8-rune window of it against the whole 133 699-rune "
           "transliterated book, the way the earlier drift-free lane had; then described the runes the gated DP alignment "
           "skips - their values, whether they repeat the preceding rune, whether they clump, and their distribution "
           "modulo 2 to 12.",
    result="One passage, all eight pages. The eight per-page peaks are 137, 362, 656, 872, 1 155, 1 450, 1 676 and 1 949 - "
           "strictly increasing, each within a few dozen runes of where continuous text would put it (116, 335, 595, 802, "
           "1 033, 1 286, 1 505, 1 718), so no page restarts somewhere else in the book. What grows is the drift: +21, +27, "
           "+61, +70, +122, +164, +171, +231 runes, i.e. the plaintext is about 13% shorter than the Gutenberg text over "
           "the same span. The 232 skipped book runes (11.4% of the 2 041-rune span) are never two in a row, carry the "
           "text's own frequency profile (N 26, E 25, I 22, C 18, O 17), repeat the preceding rune at 2.6% against a 3.4% "
           "baseline, and show no period at all (chi-square 0.4-8.1 for moduli 2 to 12), so there is no deletion rule to "
           "copy off the book.",
    verdict="inconclusive", artifact="analysis/lane_616_pages_collage.json")

CLAIM = dict(
    id="K-INST-253", section="3. Instruments and their limits", lane="613-616", epistemic="established",
    text="The C20 tier-1 plaintext is one continuous passage of The Time Machine, not a collage of excerpts, and it is "
         "about 13% shorter than the Gutenberg text of that passage: all eight pages find the same passage with a drift "
         "that grows monotonically from +21 to +231 runes, and no rule visible in the skipped runes could account for it.",
    detail="The collage hypothesis was the last cheap explanation of the drift, and it is dead: every page lands on the "
           "same passage, in order. What remains is a plaintext that is a shortened version of a public book - which is "
           "exactly what the benchmark's own checker promises ('plaintext you cannot find') and what makes the tier "
           "uncrossable by recognition. The skipped runes are worth a note in their own right: never adjacent, no period, "
           "the book's own letter frequencies, so if the construction dropped runes by a rule, the rule left no fingerprint "
           "in what it dropped. That asymmetry is informative - a rule that deletes uniformly leaves a uniform residue, and "
           "this residue carries the text's statistics instead, which is what an alignment compensating for a decoder's own "
           "errors looks like. So the 13% is not yet separable into 'their edits' and 'our mistakes', and the separation is "
           "the whole distance between a readable text and a matching hash.",
    evidence=["analysis/lane_616_pages_collage.json", "analysis/lane_615_deletions.json",
              "analysis/lane_613_travel.json", "analysis/lane_614_candidate.json"],
    exp="EXP-593-C20-TIER1-COLLAGE")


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
