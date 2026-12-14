"""File the interrupters-by-position trap, and the first read of the sealed C20 tier 1."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-588-INTERRUPTER-POSITION", lane="593",
    question="A plant for a periodic search has to carry the same spliced interrupters a real target carries. How are they "
             "removed, and does the removal method matter to the answer?",
    method="The same clear text, key and climb, with the plant built three ways - no filter, the retry filter at 0.82, and "
           "the filter plus spliced F runes at 3.6 % - at cores of 240 and 1 800 runes, lengths 6 and 12, 128 and 1 024 "
           "restarts, three seeds each. Interrupters are removed by position. The first version of the lane removed them by "
           "value, which is the trap this experiment exists to measure.",
    result="Removing by value deletes real ciphertext, because (p + k) mod 29 reaches index 0 whenever p + k does: 5 of a "
           "240-rune plant and 65 of a 1 810-rune plant went missing, and the lane reported 0.1574 and 0.1404 recovery on "
           "plants that decode. With the interrupters removed by position the same cells read 1.0000, 0.9861 and 0.9889 at "
           "240 runes, and 0.9931 (no filter) and 0.9844 (filtered) at 1 800 runes and 1 024 restarts.",
    verdict="negative", artifact="analysis/lane_593_filtered_plant.json")

CLAIM1 = dict(
    id="K-INST-246", section="3. Instruments and their limits", lane="593", epistemic="established",
    text="A plant's spliced interrupters must be removed by position, never by value: a ciphertext rune can itself be index "
         "0, so stripping every zero from a printed stream deletes real ciphertext and desynchronises the plant by one rune "
         "per deletion. Measured both ways on the same plants: by value gives 0.1574 and 0.1404 recovery where by position "
         "gives 1.0000 and 0.9889, and 65 of 1 810 runes went missing in the larger plant.",
    detail="This is the same defect as the map's other plant errors - a plant that is not of the kind the search looks for "
           "measures nothing - but it is worse than them in one way: it fails silently and it fails downward, so an "
           "instrument that works looks blind. It also propagates, because the corpus's own convention is to treat every F "
           "as an interrupter and strip it; that convention is right for the corpus, where the encipherer reserves F as the "
           "word mark, and wrong for a synthetic plant where F is generated, and the difference has to be carried explicitly "
           "as a mask. Found while reading an external sealed benchmark, which is what the benchmark is for.",
    evidence=["analysis/lane_593_filtered_plant.json", "analysis/lane_593_filtered_plant.py",
              "analysis/diag_phase_align.py"],
    exp="EXP-588-INTERRUPTER-POSITION")

EXP2 = dict(
    id="EXP-589-C20-TIER1", lane="592",
    question="C20 tier 1 is an external sealed benchmark: a periodic-keyword Vigenere through an LP2 doublet filter with F "
             "interrupters, 1 889 printed runes, plaintext committed by hash. This map claims to read exactly that class. "
             "Does the ladder read it?",
    method="The public tier file is vendored into analysis/c20/ and checked against its committed sha256 before it is read. "
           "Runes are parsed, F interrupters stripped, and lengths 2 to 40 swept with the batched climb at 128 restarts. "
           "Every candidate is checked against the published commitments using the checker's own normalisation - rune "
           "indices as two ASCII digits, sha256 of the whole string and of each 100-rune block - so a hit is a verdict "
           "independent of any bar of ours.",
    result="The file matches its commitment (f9726509). 1 889 printed runes, 79 F interrupters, core 1 810, 22 doublets "
           "(1.216 %). All 39 lengths were read: zero of the 19 committed blocks matched at any length and the whole-text "
           "hash never matched; the best per-window score is -13.1906 at length 36, which is noise. The read is underpowered "
           "rather than decisive: at this size the same climb recovers 0.6819 to 0.6980 of a tier-shaped plant at 128 "
           "restarts and 0.9844 to 0.9931 at 1 024 (K-INST-246's lane), so the 1 024-restart sweep is the real test and is "
           "running.",
    verdict="negative", artifact="analysis/lane_592_c20_tier1.json")

CLAIM2 = dict(
    id="K-INST-247", section="3. Instruments and their limits", lane="592", epistemic="bounded",
    text="The sealed C20 tier 1 - periodic keyword, LP2 doublet filter, F interrupters, 1 889 printed runes - is not read by "
         "the ladder at 128 restarts: all 39 lengths swept, zero of 19 committed blocks matched, whole-text hash never "
         "matched, best per-window -13.1906 at length 36. Bounded rather than negative, because at the tier's own size the "
         "same instrument recovers only 0.6819 to 0.6980 of a plant of that shape at 128 restarts.",
    detail="What makes this worth recording before it is decisive is the shape of the test rather than the number: it is the "
           "first time this map has been pointed at a target whose answer it does not hold, and the verdict arrives as a "
           "hash rather than as a score, so nothing here can be tuned towards it. The disclosure is generous enough to make "
           "the class exactly ours, which is also the warning: if the 1 024-restart sweep returns nothing either, then the "
           "ladder's negative results rest on an instrument that cannot read a known-construction target of LP2's size, and "
           "that is a statement about every closure from K-INST-235 to K-INST-239 rather than about the corpus.",
    evidence=["analysis/lane_592_c20_tier1.json", "analysis/lane_592_c20_tier1.py", "analysis/c20/COMMITMENTS.json"],
    exp="EXP-589-C20-TIER1")


def main():
    for exp, claim in ((EXP1, CLAIM1), (EXP2, CLAIM2)):
        subprocess.run(LED + ["experiment", "--id", exp["id"], "--question", exp["question"], "--method", exp["method"],
                              "--result", exp["result"], "--verdict", exp["verdict"], "--artifact", exp["artifact"],
                              "--lane", exp["lane"]], check=True)
        cmd = LED + ["claim", "--id", claim["id"], "--section", claim["section"], "--lane", claim["lane"],
                     "--epistemic", claim["epistemic"], "--text", claim["text"], "--detail", claim["detail"],
                     "--experiment", claim["exp"]]
        for ev in claim["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
