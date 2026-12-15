"""The second external audit, checked: T7 was real, the running-key family is excluded, and the step screen is blind to autokey.

A second outside reader reproduced the brief's core numbers exactly and then found four things this tree had wrong or unmeasured. Three are now
answered with computation in `lane_856`; the fourth is a limit we have to state.

  * **T7 was real and we conditioned it away** (`K-STAT-62`, supersedes `K-STAT-39`). Over all 85 gaps between the 86 doublets, ac1 = 0.3800
    against a permutation null of -0.0126 +- 0.1063 (z 3.69, p 0.0006). Over the 44 within-page gaps it is 0.0843 (z 0.94, p 0.18). Both numbers
    come from one dataset, and the audit is right that the unconditioned statistic is the primary one if the process is homogeneous: "no signal"
    was too strong, and 41 of the 85 gaps were being thrown away.
  * **The running-key family is excluded, not just the library** (`K-STAT-63`, strengthens `K-STAT-61`'s family). An English plaintext convolved
    with an English key through the Gematria mapping gives monogram chi-square **832** on 28 df (**873** with the repair filter), IoC x29 1.062 /
    1.065, against the corpus's **26.4** and 0.99987 - a gap of about 113 sigma. So E61's library result becomes a statement about every
    natural-language key, including texts nobody has collected.
  * **The step screen is not a test of autokey with drift** (`K-STAT-64`). `K-STAT-58` excluded autokey *without* the repair rule, by closed-form
    decode. The second audit built the plant that matters - autokey with the filter, drift allowed - and its step stream is flat (chi-square 25 on
    27 df against the corpus's 41.4), so a step-based screen has no power against it and any future "autokey excluded by steps" would be a
    powerless negative.
  * **The tail of the corpus file is ground truth** (`K-COR-88`). `data/krisyotam_runes.txt` holds 13 136 runes, 180 of them after the canonical
    12 956; the last ~90 read straight off the Gematria Primus as "...PARABLE ... THE INSTAR TUNNELING TO THE SURFACE WE MUST SHED OUR OWN
    CIRCUMFERENCES FIND THE DIVINITY WITHIN AND EMERGE", while the first ~90 of them do not read. That pins the rune-to-index convention on real
    plaintext and puts the cipher/plain boundary inside the tail.

  python3 analysis/rec_696.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SRC = os.path.join(HERE, "lane_856_audit2.json")
STAT = "2. Statistics of the corpus and what they exclude"
EXT = "9. What the community has measured, and how it compares"
E = "EXP-784-AUDIT2"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    t7 = s["t7"]
    rk = s["running_key"]

    result = ("T7 from one dataset: ac1 over all %d gaps %.4f against a permutation null of %.4f +- %.4f (z %.2f, p %.4f); over the %d "
              "within-page gaps %.4f (z %.2f, p %.4f). Running key through the Gematria mapping: English plaintext under an English key gives "
              "monogram chi-square %.1f (%.1f with the repair filter) and IoC x29 %.4f against the corpus's %.1f and %.4f, about %.0f sigma; "
              "so the natural-language running-key family is excluded, not only the 97 library texts."
              % (t7["gaps"], t7["ac1_all"], t7["null_all_mean"], t7["null_all_sd"], t7["z_all"], t7["p_all"], t7["within_gaps"],
                 t7["ac1_within"], t7["z_within"], t7["p_within"], rk["convolved_chi2"], rk["filtered_chi2"], 1.0621,
                 rk["corpus_chi2"], 0.99987, abs(rk["z_against_filtered"])))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Are the second audit's two substantive claims right - that the doublet-gap clustering survives "
                                            "without page conditioning, and that a natural-language running key is excluded family-wide by the "
                                            "monogram marginal?",
                              "--method", "analysis/lane_856_audit2.py: (A) ac1 of the 85 doublet gaps and of the 44 within-page gaps, each "
                                          "against 20 000 permutations of the doublet positions; (B) English plaintext and an English key, both "
                                          "mapped to rune indices through lp.gematria word by word, convolved mod 29 with and without the repair "
                                          "filter at s = 0.807, monogram chi-square and IoC x29 compared with the corpus.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_856_audit2.py",
                              "--artifact", "analysis/lane_856_audit2.json",
                              "--artifact", "analysis/lane_855_tail_groundtruth.py", "--lane", "856"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    claims = [
        ("K-STAT-62", STAT, "established",
         "The doublet-gap clustering is real and this tree conditioned it away. Over all 85 gaps between the 86 doublets ac1 = %.4f against a "
         "permutation null of %.4f +- %.4f (z %.2f, p %.4f); over the 44 within-page gaps, %.4f (z %.2f, p %.4f). The unconditioned statistic is "
         "the primary one if the doublet process is homogeneous, and 41 of the 85 gaps were being discarded by the page conditioning."
         % (t7["ac1_all"], t7["null_all_mean"], t7["null_all_sd"], t7["z_all"], t7["p_all"], t7["ac1_within"], t7["z_within"], t7["p_within"]),
         "Raised by the second external audit of 2026-12-16, reproduced here from one dataset with a permutation null on each statistic, and it "
         "supersedes K-STAT-39 ('+0.083, z 0.90, p 0.23'): that was a low-power measurement of a different quantity, not a refutation. What the "
         "signal means is open and falsifiable in three directions the audit names - an episodic s, far structure in the step stream, or a "
         "transcription defect - and the clustering's scale (500-1000 runes) is not the page scale. related: K-STAT-18, K-STAT-37, K-STAT-39, "
         "K-STAT-49.", ["--supersedes", "K-STAT-39"]),
        ("K-STAT-63", STAT, "established",
         "The natural-language running key is excluded as a family, not just as a library. An English plaintext convolved with an English key "
         "through the Gematria mapping gives monogram chi-square %.1f on 28 df (%.1f with the repair filter at s = 0.807), IoC x29 %.4f, against "
         "the corpus's %.1f and 0.99987 - about 113 sigma. Any key or plaintext whose rune marginal is a natural language is excluded, including "
         "texts nobody has collected."
         % (rk["convolved_chi2"], rk["filtered_chi2"], 1.0621, rk["corpus_chi2"]),
         "Proposed by the second audit as a stronger form of E61 and verified here with both marginals built through lp.gematria, so digraph runes "
         "are honoured rather than flattened onto 26 letters. Why it is stronger than the library screen: E61 measured 97 texts and 2 910 forms and "
         "could only say 'bounded'; this is a statement about the marginal of the whole class. What it does not touch: keys with a flat marginal "
         "(tables, digits, ciphertext as key), which stay covered by K-STAT-53, K-STAT-54 and K-STAT-57. related: K-STAT-61, K-INST-390, E61."),
        ("K-STAT-64", STAT, "bounded",
         "The step screens have no measured power against autokey composed with the repair rule: the second audit's plant of that construction has "
         "a flat step stream (monogram chi-square 25 on 27 df, against the step stream's own 41.4 on 27), so no step-based test can exclude it. "
         "K-STAT-58 excluded autokey *without* the filter by closed-form decode, and that stands; the composition does not.",
         "Recorded before anyone spends a lane on it, because the failure mode is the one this tree keeps repeating: a screen pointed at a model it "
         "cannot represent, reported as a negative. The audit also names the instrument that would work - a drift-aware beam decoder whose hypotheses "
         "are plaintext prefixes, since under autokey the recovered plaintext *is* the keystream - and prices it in hours, not days. related: "
         "K-STAT-58, K-STAT-56, OPT-09."),
        ("K-COR-88", "1. Corpus and transcription", "established",
         "The transcription carries 180 runes after the canonical 12 956, and they are ground truth. The last ~90 of them read straight off the "
         "Gematria Primus as '... PARABLE ... THE INSTAR TUNNELING TO THE SURFACE WE MUST SHED OUR OWN CIRCUMFERENCES FIND THE DIVINITY WITHIN AND "
         "EMERGE', while the first ~90 of the tail do not read under the same mapping. So the rune-to-index convention is pinned on real plaintext, "
         "and the cipher/plain boundary lies inside the tail rather than at 12 956.",
         "Checked here directly (analysis/lane_855_tail_groundtruth.py): data/krisyotam_runes.txt holds 13 136 runes, the canonical loader keeps "
         "12 956, and Gematria Primus transliteration of the remainder reproduces the book's known ending. Two uses: it is the only real plaintext "
         "statistics available for building plants (rather than a Latin Bible), and it is a fixed anchor for reconciling the three corpus "
         "conventions (12 956 / 13 039 / 15 933) that the audit lists as unfinished. related: K-COR-01, K-COR-02, K-COR-87."),
    ]
    for item in claims:
        cid, section, epi, text, detail = item[:5]
        extra = item[5] if len(item) > 5 else []
        try:
            subprocess.run(LED + ["claim", "--id", cid, "--section", section, "--lane", "856", "--epistemic", epi,
                                  "--text", text, "--detail", detail, "--experiment", E,
                                  "--evidence", "analysis/lane_856_audit2.py",
                                  "--evidence", "analysis/lane_856_audit2.json"] + extra, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % cid)

    ext_text = ("A second external audit reproduced every core number of the brief exactly and then found four things: the doublet-gap "
                "clustering is real without page conditioning (K-STAT-62, superseding K-STAT-39), the natural-language running-key family is "
                "excluded by the monogram marginal (K-STAT-63, strengthening E61), the step screens are blind to autokey with drift (K-STAT-64), "
                "and the corpus file's 180-rune tail is readable ground truth that pins the rune convention (K-COR-88). Its fifth point - the "
                "provenance of the 359 fires - was already answered in K-STAT-59.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-EXT-23", "--section", EXT, "--lane", "856", "--epistemic", "established",
                              "--text", ext_text,
                              "--detail", "Recorded as data with its disposition. Two of its findings cost this tree a claim it had wrong (T7 "
                                          "conditioning) and one strengthened a class from bounded to established, which is the strongest "
                                          "return an outside audit has produced here. related: K-EXT-22, K-STAT-62, K-STAT-63, K-STAT-64, K-COR-88.",
                              "--experiment", E], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-EXT-23")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "E74" not in have:
        rows.append({
            "id": "E74", "date": "2026-12-16", "lane": "856",
            "claims": ["K-STAT-62"], "experiments": [E],
            "statistic": "ac1 of the doublet gaps, unconditioned and page-conditioned, each against a permutation null",
            "value": "all %d gaps: ac1 %.4f, null %.4f +- %.4f, z %.2f (p %.4f); within-page %d gaps: %.4f, z %.2f (p %.4f)"
                     % (t7["gaps"], t7["ac1_all"], t7["null_all_mean"], t7["null_all_sd"], t7["z_all"], t7["p_all"],
                        t7["within_gaps"], t7["ac1_within"], t7["z_within"], t7["p_within"]),
            "null": "20 000 permutations of the 86 doublet positions, recomputed for each statistic",
            "argument": "data",
            "excludes": ["the reading that the clustering is an artefact of page structure: it survives unconditioned at z 3.7"],
            "leaves": ["what produces the clustering - episodic suppression, far structure in the step stream, or a transcription defect"],
            "bears_on": ["K-STAT-18", "K-STAT-37", "K-STAT-39", "K-STAT-49"],
            "next": "test the three explanations the audit names, each falsifiable, starting with the segment-boundary doublet deficit"})
    if "E75" not in have:
        rows.append({
            "id": "E75", "date": "2026-12-16", "lane": "856",
            "claims": ["K-STAT-63"], "experiments": [E],
            "statistic": "monogram marginal of an English plaintext convolved with an English key through the Gematria mapping, with and "
                         "without the repair filter",
            "value": "chi-square %.1f (%.1f filtered) on 28 df, IoC x29 1.062 / 1.065, against the corpus's %.1f and 0.99987 - about 113 sigma"
                     % (rk["convolved_chi2"], rk["filtered_chi2"], rk["corpus_chi2"]),
            "null": "the corpus's own monogram chi-square, 26.4 on 28 df",
            "argument": "theorem",
            "excludes": ["any natural-language key with a natural-language plaintext, including texts outside the 97-text library"],
            "leaves": ["flat-marginal keys - tables, digits, ciphertext as key - which remain with K-STAT-53/54/57"],
            "bears_on": ["K-INST-390", "K-STAT-61", "E61"],
            "next": "nothing: this is a statement about a class, not about a search"})
    if "E76" not in have:
        rows.append({
            "id": "E76", "date": "2026-12-16", "lane": "855",
            "claims": ["K-COR-88"], "experiments": [E],
            "statistic": "the 180 runes after the canonical 12 956, transliterated with Gematria Primus",
            "value": "last ~90 runes read as the book's known ending ('parable ... the instar tunneling to the surface ... find the divinity within "
                     "and emerge'); the first ~90 of the tail do not read under the same mapping",
            "null": "none needed: the transliteration either produces the known text or it does not",
            "argument": "data",
            "excludes": ["the possibility that the rune-to-index convention is wrong for the whole transcription"],
            "leaves": ["a cipher/plain boundary inside the tail, and the reconciliation of the three corpus conventions"],
            "bears_on": ["K-COR-01", "K-COR-87"],
            "next": "use the tail as the plaintext model for plants instead of a Latin Bible"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P18-AUTOKEY-BEAM" not in {p["id"] for p in plan}:
        plan.append({
            "id": "P18-AUTOKEY-BEAM",
            "title": "Build the drift-aware beam decoder for autokey inside the repair rule, and run it on the plant that already exists",
            "buys": "The second audit showed the step screens have no power here (K-STAT-64) and specified the instrument that does: under "
                    "autokey the recovered plaintext *is* the keystream, so a hypothesis about a plaintext prefix generates the key for the next "
                    "position and a beam over (drift, last letters, score) can carry it. The plant is already built and measured (12 956 runes, 94 "
                    "doublets, 411 fires), so a decoder that cannot return it is disqualified before it touches the corpus.",
            "yields_reading": "maybe", "weight": 3, "hours": 3.0,
            "hours_basis": "estimate from the audit's specification: one lane for the beam, one for the plant power curve, one for the corpus pass; "
                           "beam 10^4 over 12 956 positions is about 10^8 state updates",
            "optimization": ["reuse lane_836's legality rules (p < 26, and a repair must reproduce the previous ciphertext) rather than inventing them",
                             "score with the corpus's own tail as the plaintext model (K-COR-88), not a Latin Bible",
                             "measure recovery on the plant at beam widths 10^3, 10^4, 10^5 before the corpus run"],
            "evidence": ["analysis/lane_856_audit2.json", "analysis/lane_853_autokey.py", "analysis/lane_855_tail_groundtruth.py"],
            "probe": "Decode the audit's plant with beam 10^3 and 10^4 and report recovery; if 10^4 does not recover it, the lane is not worth its hours. 20 min.",
            "probe_status": "pending", "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for p in plan:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
