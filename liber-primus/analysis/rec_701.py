"""The fifth audit: the running-key magnitude is convention-dependent, and both published numbers inside it are wrong.

The fifth external reader reproduced the brief's core exactly - N, D, z, IoC, entropy, monogram chi-square, triplets, bigrams, the lag
profile, both s values, the step marginals - and then closed the natural-language running key analytically at **chi-square 422-439**, where
this tree's `K-STAT-63` says **832**. Two numbers, a factor of two apart, for the same class and the same N. `lane_864` computes the
convolution under both of this alphabet's conventions and finds that neither published *plaintext* figure is the empirical one:

    plaintext marginal, digraph-preserving (364 k runes)   IoC x 29 = 1.754
    plaintext marginal, solved pages (1 769 runes, anchor)  IoC x 29 = 1.777 +- 0.252   <- the author's own hand
    letter-splitting marginal                              IoC x 29 = 2.027
    convolution of two like marginals                      IoC x 29 = 1.054
    corpus                                                 IoC x 29 = 1.002

So the *plaintext* rune marginal is sharp, about as sharp as English letters (1.73), and the *convolution* is flat, because convolving two
distributions over Z_29 nearly averages them. That is why the predicted chi-square is large at all. At n = 12 956, chi2 = n(IoC_conv - 1):

    plaintext digraph / key digraph     704
    plaintext digraph / key letters     797
    plaintext letters / key letters     974
    this tree's filtered simulation     832
    the fifth audit's flatter marginals 422 - 439

`K-STAT-63`'s 832 is inside that range, so the exclusion holds and in fact strengthens; what does not hold is the number this tree quoted
for the plaintext marginal - **1.062**, which is neither the marginal (1.75) nor the convolution (1.054) but has been read as the former.
The audit's 1.224 is closer to the anchor but still below it. `K-STAT-76` restates the class exclusion as a range with the anchor named,
and the honest bar is the weakest convention: **53 sigma**, not 113.

The audit's other five findings are either already closed here - T7's unconditioned ac(1) = 0.3795 (`K-STAT-62`), the cyclic provenance of
359 fires (`K-STAT-59`, `K-STAT-69`), the step screen's powerlessness against autokey with drift (`K-STAT-64`), the tail as ground truth
(`K-COR-88`) - or unverifiable here. Its autokey closure is the one that has to be recorded carefully: it reports plant recovery of 95.7 %
and 98.7 % while its own prose cites this tree's `p < 26` legality rule, and `K-STAT-75` says that rule passes a true key 28 % of the time
on a sentence and never on a paragraph, so the reported plants cannot have been screened through it. Recorded as external work with that
question attached, and with its "the drift variant is physically inconsistent" left open, because `P18-AUTOKEY-BEAM` was built on the
opposite assumption.

    python3 analysis/rec_701.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
REG = os.path.join(HERE, "audit-register.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
EXT = "9. What the community has measured, and how it compares"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s = json.load(io.open(os.path.join(HERE, "lane_864_runningkey_marginal.json"), encoding="utf-8"))
    ch = s["predicted_monogram_chi2"]
    an = s["solved_pages_anchor"]
    cv = s["conventions"]

    exp = once(
        map_ledger.record_experiment, "EXP-790-RUNNINGKEY-MARGINAL",
        question="Which convention gives the running-key monogram marginal, and is this tree's 832 or the audit's 422 the right number?",
        method="the rune marginal of English under both of this alphabet's conventions (digraph-preserving and letter-splitting), the "
               "circular convolution of two marginals over Z_29, and the empirical anchor of the solved pages; chi-square at n = 12956 "
               "from chi2 = n(IoC_conv - 1)",
        result="plaintext marginal IoC x29: digraph 1.754, letter-splitting 2.027, solved-pages anchor %s +- %s. Convolution of like "
               "marginals 1.054, so the predicted chi-square is %s (dig/dig), %s (dig/letters), %s (letters/letters), against the corpus's "
               "%s. This tree's 832 is inside that range; the plaintext marginal quoted in K-STAT-63 (1.062) is not the marginal and not "
               "the convolution."
               % (an["ioc_x29"], an["sd_of_ioc_x29_at_this_size"], ch["plaintext_digraph_key_digraph"],
                  ch["plaintext_digraph_key_letters"], ch["plaintext_letters_key_letters"], ch["corpus_observed_chi2"]),
        verdict="pass",
        artifacts=["analysis/lane_864_runningkey_marginal.py", "analysis/lane_864_runningkey_marginal.json"],
        lane="864")

    once(map_ledger.record_claim, "K-STAT-76",
         "The natural-language running key is excluded at 53 to 127 sigma depending on the marginal convention, and the plaintext rune "
         "marginal is 1.75, not the 1.062 this tree had been quoting",
         detail="A fifth external reader closed the class analytically at monogram chi-square 422-439 where `K-STAT-63` says 832, so both "
                "conventions were computed here from the alphabet itself (`lane_864`). The plaintext rune marginal under the "
                "digraph-preserving convention - the one the corpus is written in - is IoC x29 = %.4f over 364 k runes, and the empirical "
                "anchor of the author's own hand (the five solved pages, 1 769 runes) is %.4f +- %.3f, which is as sharp as English "
                "letters. The *convolution* of two such marginals is %.4f, because convolving over Z_29 nearly averages them, and with "
                "chi2 = n(IoC_conv - 1) at n = 12956 that predicts %s (digraph plaintext, digraph key), %s (digraph, letters) and %s "
                "(letters, letters) against the corpus's %s - which is 53 sigma at the audit's flattest marginals and 127 at the sharpest. "
                "The exclusion therefore stands and strengthens; what changes is the bookkeeping: the plaintext marginal in `K-STAT-63` "
                "reads 1.062, which is neither the marginal (%.3f) nor the convolution (%.3f) and was being read as the former, and the "
                "audit's 1.224 is closer to the anchor but still below it. The bar to quote is the weakest convention, 53 sigma."
                % (cv["digraph_preserving"]["ioc_x29"], an["ioc_x29"], an["sd_of_ioc_x29_at_this_size"],
                   ch["predicted_ioc_x29_digraph_digraph"],
                   ch["plaintext_digraph_key_digraph"], ch["plaintext_digraph_key_letters"],
                   ch["plaintext_letters_key_letters"], ch["corpus_observed_chi2"],
                   cv["digraph_preserving"]["ioc_x29"], ch["predicted_ioc_x29_digraph_digraph"]),
         epistemic="established",
         evidence=["analysis/lane_864_runningkey_marginal.py", "analysis/lane_864_runningkey_marginal.json"],
         experiment="EXP-790-RUNNINGKEY-MARGINAL", section=STAT, lane="864")

    once(map_ledger.record_claim, "K-EXT-28",
         "A fifth audit reports the autokey family closed with measured power, but its plants cannot have passed the gate its prose cites",
         detail="Recorded as external work with the question attached rather than as a closed class. The audit reports HMM plant recovery of "
                "95.7 % (lag-1) and 98.7 % (lag-2), with the corpus score equal to its own null in both cases (-9.47 against -9.45 random and "
                "-9.48 uniform-key plant) and ciphertext-autokey excluded at -13.80; it also reports the lesson that a sequential decoder's "
                "absolute score is an optimizer artefact unless the triple {corpus, random, uniform-key plant} is shown, which this tree "
                "should adopt verbatim. Two points keep it from being a closure here. First, its prose cites this tree's `p < 26` legality "
                "rule, and `K-STAT-75` measures that rule as passing a true key 28 % of the time on a sentence and never on a paragraph, so "
                "either the code does not gate at 26 - in which case the prose is wrong - or the plants did not recover as reported; the "
                "audit should say which. Second, it dismisses the drift variant as 'physically inconsistent' because the key pointer runs "
                "into future plaintext, which is exactly the semantics `P18-AUTOKEY-BEAM` was built on; that disagreement is open and it is "
                "the one place where two readers who agree on almost everything differ.",
         epistemic="open",
         evidence=["analysis/audit-register.jsonl", "analysis/lane_863_gate_pass_rate.json"],
         experiment="EXP-790-RUNNINGKEY-MARGINAL", section=EXT, lane="864")

    once(map_ledger.record_claim, "K-EXT-29",
         "A fifth audit's tail measurements agree on the convention and disagree on the rate: the boundary lies inside the 180-rune tail, "
         "but its plaintext doublet rate is 1.68 % against this tree's 3.19 %",
         detail="The audit confirms `K-COR-88` from the public file independently: the last ~70 runes of the 180-rune tail read by direct "
                "Gematria transliteration as the book's known ending, the first ~110 do not read under the direct reading or under atbash, "
                "so the cipher/plain boundary is inside the tail and the rune-to-index convention is pinned on ground truth. Two numbers do "
                "not agree: it reports an adjacent-repeat rate of 1.676 % for plaintext in runes and a plaintext IoC of 1.224, where "
                "`K-STAT-31` gives 3.19 % and `K-STAT-76` now measures 1.75-1.78. The likely cause is sample size and register: 90 readable "
                "runes cannot estimate a 3 % rate, and the audit's own register is a technical corpus rather than the book's archaic English. "
                "Neither figure changes the deficit's size by anything like its error bar, but a reader should take the anchor from the "
                "solved pages, not from the tail.",
         epistemic="established",
         evidence=["analysis/lane_864_runningkey_marginal.json", "analysis/lane_855_tail_groundtruth.py"],
         experiment="EXP-790-RUNNINGKEY-MARGINAL", section=EXT, lane="864")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A5-01", "T7: ac(1) over all 85 gaps is 0.3795, z 3.78; the brief's 0.083 is within-page conditioning and the signal is real",
         "confirmed", "K-STAT-62 (already): 0.3800 over all 85, permutation null -0.0126 +- 0.1063, z 3.69, p 0.0006; within pages "
                      "0.0843 (z 0.94)", "K-STAT-62 supersedes K-STAT-39; the three falsifiable branches are in the plan", "closed"),
        ("A5-02", "the two s routes are cyclic and the provenance of the 359 fires must be shown",
         "confirmed", "K-STAT-59 (359 = 445 - 86, derived; three fire quantities separated) and K-STAT-69 (one degree of freedom: "
                      "s_recursive = s_single/(1 - r))", "'independent' removed from the text; the band carries the semantic choice", "closed"),
        ("A5-03", "the natural-language running key is excluded family-wide by the monogram marginal at chi-square 422-439, ~50 sigma",
         "confirmed in conclusion, magnitude corrected", "K-STAT-76: the convention range is 422-974, the empirical plaintext marginal is "
                                                        "1.777 +- 0.252 on the solved pages, and the bar is 53 sigma at the flattest "
                                                        "convention, 127 at the sharpest", "K-STAT-63's 832 sits inside the range; its plaintext "
                                                                                           "IoC of 1.062 is corrected", "closed"),
        ("A5-04", "the step screen has no power against autokey with drift (plant step chi-square 25 against the corpus's 41.4)",
         "confirmed", "K-STAT-64, measured independently here with the same plant", "recorded as an instrument limit before any autokey "
                                                                                    "negative could be published", "closed"),
        ("A5-05", "the autokey family is closed entirely: lag-1 (plant 95.7 %), lag-2 (98.7 %), plaintext-resample, ciphertext-autokey "
                  "(-13.80), with corpus score equal to its own null",
         "cannot verify", "K-EXT-28: the code is not in this tree; its prose cites the p < 26 gate, which K-STAT-75 measures as passing a "
                          "true key 28 % of the time on a sentence and never on a paragraph, so either the code does not gate or the plants "
                          "did not recover", "P18-AUTOKEY-BEAM stands; the drift-variant disagreement is open", "open"),
        ("A5-06", "a sequential decoder's absolute score is an optimizer artefact; every such claim must show corpus, random and uniform-key "
                  "plant scores together",
         "accepted", "their triple (-9.47 / -9.45 / -9.48) is the demonstration, and it is a discipline this tree should adopt", "adopted as a "
                                                                                                                            "requirement for P18", "closed"),
        ("A5-07", "the tail: the boundary lies inside the 180 runes, the direct transliteration reads the known ending, and plaintext in runes "
                  "has a 1.676 % adjacent-repeat rate and IoC 1.224",
         "partly", "K-EXT-29: the convention agrees with K-COR-88, but the rate disagrees with K-STAT-31 (3.19 %) and the IoC with "
                   "K-STAT-76 (1.75-1.78 on the solved pages); 90 readable runes cannot estimate a 3 % rate", "anchor taken from the solved "
                                                                                                       "pages, not the tail", "closed"),
        ("A5-08", "shifts x atbash x 55 segments, 24 keyword Vigenere keys, periods 1-24, word/line-boundary doublets: all at the calibrated "
                  "null",
         "confirmed", "consistent with this tree's own screens (K-COR-69, K-STAT-42, K-STAT-13) and adds an independent null calibration",
         "no action; recorded as corroboration", "closed"),
        ("A5-09", "doublets avoid the first 20 runes of a segment (3 against 7.3 expected) and prefer the last 20 (9 against 7.3); 7 of 10 "
                  "'deserts' are 54-92 runes after a boundary",
         "open", "a position-in-segment statistic with its own null has not been run here; the audit reports low power and says so", "probe: "
                                                                                                                                "bin doublets by position in segment with a page-local permutation null", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A5", "audit_date": "2026-12-16",
                     "source": "fifth external audit, public corpus only (private repo 404 for them)",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E84" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E84", "date": "2026-12-17", "lane": "864",
            "claims": ["K-STAT-76", "K-EXT-28", "K-EXT-29"], "experiments": ["EXP-790-RUNNINGKEY-MARGINAL"],
            "statistic": "the rune marginal of English under both conventions, its circular convolution, and the monogram chi-square the "
                         "convolution predicts at n = 12956",
            "value": "plaintext marginal IoC x29 1.754 (digraph) / 2.027 (letters) / 1.777 +- 0.252 (solved pages); convolution 1.054; "
                     "predicted chi2 704 / 797 / 974 against the corpus's 26.36; the audit's 422-439 is the flattest convention",
            "null": "none needed: the prediction is arithmetic from the alphabet, and the corpus's own chi-square is the comparison",
            "argument": "statistics",
            "excludes": ["any natural-language key against a natural-language plaintext, at 53 sigma at the flattest convention"],
            "leaves": ["keys with a flat marginal - tables, digits, ciphertext as key - which stay with E63/E64/E71"],
            "bears_on": ["K-STAT-63", "K-STAT-31", "E61", "K-COR-88"],
            "next": "quote the range and the anchor rather than a single chi-square, and take the plaintext marginal from the solved pages"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
