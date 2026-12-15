"""The fifth audit's attack session: one real coverage hole, one claim of power that does not survive a plant with plaintext in it.

The audit did what an attack session should do - pinned the corpus by hash, ran plant -> power -> family -> null with an alphabet-correct
instrument, and withdrew one of its own earlier findings. Three of its results are confirmed here, one is corrected, and one is refuted in a
way that matters for a claim this tree has been quoting for a month.

**Confirmed (`K-STAT-77`, `lane_865`).** The coverage hole is real. `E63`/`K-STAT-53` say "a chain cipher whose step keystream repeats with
any period up to 4 000" is excluded; both lanes behind that take their pairs *inside pages* - `lane_845`'s docstring says so - and the
longest page is 277 runes, so every lag above 276 has zero pairs and the maximum was taken over lags that do not exist. The audit's plants
were 37 and 211 runes, inside the window, which is why the lanes' own control never exposed it. On the concatenated stream, lags 2..6000,
the statistics read 3.55 (step equal-match, at 1684), 4.72 (symbol slope-1, at 3545 - the audit's own number to two decimals) and 5.24
(any affine, at 1792), against a filtered-iid null of 3.95 +- 0.29, 4.68 +- 0.31 and 5.36 +- 0.26. Nothing.

**Refuted (`K-STAT-77`, `lane_866`).** The audit reported the same zone as *closed with power*: plants of period 500 and 3 000 reaching
z 564 and 516. Those plants are streams of the keystream itself, with no plaintext behind them. Under the corpus's construction the step
stream is s_i = (p_i - p_{i-1}) + step_i, so the plaintext's own steps mask the periodic component completely:

    period  500   slope-1 z at its own lag   1.79 (author's runes)   1.99 (filtered iid)   **590.6** (no plaintext)
    period 3000   slope-1 z at its own lag   1.63                    1.85                  **528.0** (no plaintext)

The same keystream, with and without a plaintext, differs by a factor of three hundred. So the statistic does not test a periodic-step
cipher at all: it tests whether a stream *is* a keystream. `E63`'s claim and the audit's replacement are withdrawn together, and the honest
status is that a periodic step keystream is **open** at every period and can only be closed by a decoder.

**Confirmed (`K-STAT-78`).** The layout-reset exclusion, which is stronger than the boundary count of `K-STAT-71`. A filter that restarts
at every word would put a doublet at 1/29 of word openings - 110 of 3 179 - and the corpus has 25 (0.786 %); at line openings 4 of 594; at
page openings 0 of 54. The repair is continuous at every scale, so V-DELETE and the transition-rule semantics inherit that.

**Confirmed and corrected (`K-COR-89`).** 12 956 is exactly the sum of the first 55 pages, so the canonical block is page-aligned and no page
is cut in half - contrary to what `corpus_canonical` has been saying, and the audit noticed it. Fixed there.

Also recorded: the audit's retraction of its own F4, and the reason it gives, which is better than ours. It reports that `lane_845` prints
`max(z)` - the maximum of the *signed* z - so its "0.40" was lag 2 while the maximum of |z| is 1.32, entirely typical; and that "lags up to
4000" were effectively 276, which is this same coverage hole. Our `K-STAT-70` refuted the claim numerically without explaining the mechanism;
the register now carries both.

    python3 analysis/rec_702.py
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
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
COR = "1. Corpus and transcription"
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s5 = json.load(io.open(os.path.join(HERE, "lane_865_long_lag_coverage.json"), encoding="utf-8"))
    s6 = json.load(io.open(os.path.join(HERE, "lane_866_period_power.json"), encoding="utf-8"))
    c = s5["corpus"]
    nl = s5["null"]

    exp = once(
        map_ledger.record_experiment, "EXP-791-LONG-LAG-POWER",
        question="Do the lag statistics close periodic step keystreams above lag 276, and did they have power there at all?",
        method="the 29x29xlag pair tensor over the concatenated 12 956-rune stream, lags 1..6000, for step equal-match, symbol slope-1 "
               "and the 812 affine maps; plants of period 500 and 3000 enciphered over three plaintexts (the author's runes, filtered "
               "iid, and no plaintext at all); a 120-draw filtered-iid null; and the layout-reset counts at word, line and page openings",
        result="corpus lags 2..6000: step %s at %d, slope-1 %s at %d, any-affine %s at %d; null %s / %s / %s. Power on a periodic step key "
               "(period 500 / 3000): slope-1 z %s / %s on the author's runes, %s / %s on filtered iid, and %s / %s on a stream with no "
               "plaintext. Layout: word openings %d/%d doublet, line %d/%d, page %d/%d."
               % (c["step_equal_match"]["max_abs_z_lags_2_up"], c["step_equal_match"]["at_lag"],
                  c["symbol_slope1"]["max_z"], c["symbol_slope1"]["at_lag"],
                  c["symbol_any_affine"]["max_z"], c["symbol_any_affine"]["at_lag"],
                  nl["step_equal_match"]["mean"], nl["symbol_slope1"]["mean"], nl["symbol_any_affine"]["mean"],
                  s6["plants"]["500"]["solved-pages tiled"]["slope1_z_at_own_lag"],
                  s6["plants"]["3000"]["solved-pages tiled"]["slope1_z_at_own_lag"],
                  s6["plants"]["500"]["filtered iid"]["slope1_z_at_own_lag"],
                  s6["plants"]["3000"]["filtered iid"]["slope1_z_at_own_lag"],
                  s6["plants"]["500"]["keystream without a plaintext (the audit's plant)"]["slope1_z_at_own_lag"],
                  s6["plants"]["3000"]["keystream without a plaintext (the audit's plant)"]["slope1_z_at_own_lag"],
                  s5["layout_reset"]["word_initial"]["doublets"], s5["layout_reset"]["word_initial"]["openings"],
                  s5["layout_reset"]["line_initial"]["doublets"], s5["layout_reset"]["line_initial"]["openings"],
                  s5["layout_reset"]["page_initial"]["doublets"], s5["layout_reset"]["page_initial"]["boundaries"]),
        verdict="pass",
        artifacts=["analysis/lane_865_long_lag_coverage.py", "analysis/lane_865_long_lag_coverage.json",
                   "analysis/lane_866_period_power.py", "analysis/lane_866_period_power.json"],
        lane="865")

    once(map_ledger.record_claim, "K-STAT-77",
         "Periodic step keystreams are open at every period, not excluded: the lag statistics have no power once a plaintext is present, "
         "and the old sweep's 'up to 4000' was effectively 276",
         detail="Two defects and one correction, all measured. (1) **Coverage.** `E63`/`K-STAT-53`'s 'any period up to 4 000' came from lanes "
                "that take their pairs inside pages (`lane_845`'s docstring says so), and the longest page is 277 runes, so every lag above "
                "276 had zero pairs and the maximum was taken over lags that do not exist; the plants were 37 and 211 runes, inside the "
                "window, so the control could not expose it. A fifth external audit found this. (2) **The closed zone.** On the "
                "concatenated stream, lags 2..6000, the corpus reads 3.55 (step equal-match at 1684), 4.72 (symbol slope-1 at 3545) and "
                "5.24 (any affine at 1792) against a filtered-iid null of 3.95 +- 0.29, 4.68 +- 0.31 and 5.36 +- 0.26 - nothing above the "
                "null anywhere. (3) **Power, which is the part that changes the claim.** The audit reported the same zone closed because its "
                "plants reached z 564 and 516. Those plants are streams of the keystream itself, with no plaintext behind them, and under "
                "the corpus's construction s_i = (p_i - p_{i-1}) + step_i, so a real plaintext masks the periodic component: the same "
                "keystream gives slope-1 z **1.79 / 1.63** on the author's runes, 1.99 / 1.85 on filtered iid, and **590.6 / 528.0** with "
                "no plaintext. The statistic tests whether a stream is a keystream, not whether a cipher is a periodic-step cipher. "
                "Therefore E63's negative and the audit's replacement are withdrawn together, and the family is open at every period; only "
                "a decoder closes it.",
         epistemic="established",
         evidence=["analysis/lane_865_long_lag_coverage.py", "analysis/lane_865_long_lag_coverage.json",
                   "analysis/lane_866_period_power.py", "analysis/lane_866_period_power.json"],
         experiment="EXP-791-LONG-LAG-POWER", section=STAT, lane="865", supersedes="K-STAT-53")

    once(map_ledger.record_claim, "K-STAT-78",
         "The repair is continuous at every scale: a filter that restarted at a word opening would put a doublet there 1/29 of the time",
         detail="A stronger statement than the boundary count of `K-STAT-71`, and paid for by a fifth audit's suggestion. A filter that "
                "restarts resets its comparison, so the first position of each unit carries a doublet at 1/29 = 3.45 %; the corpus carries "
                "0.66 % overall. Measured at three scales: word openings 25 of 3 179 = 0.786 % (a restart would give about 110), line "
                "openings 4 of 594, page openings 0 of 54. So V-DELETE and every transition-rule semantic inherit continuity across words, "
                "lines and pages, and no layout-reset variant of the encoder needs testing.",
         epistemic="established",
         evidence=["analysis/lane_865_long_lag_coverage.py", "analysis/lane_865_long_lag_coverage.json"],
         experiment="EXP-791-LONG-LAG-POWER", section=STAT, lane="865")

    once(map_ledger.record_claim, "K-COR-89",
         "The canonical block is exactly the first 55 pages: no page is cut in half, contrary to what the loader said",
         detail="12 956 is the sum of the first 55 page lengths in `data/krisyotam_runes.txt` to the rune (the file holds 57 slots: 55 "
                "enciphered pages of 66 to 277 runes, then AN END at 85 and the PARABLE at 95). `corpus_canonical`'s docstring said the "
                "truncation 'cuts the last page in half', which is wrong and was noticed independently by a fifth external audit; its note "
                "is corrected. The correction matters because any per-page statistic that trusted the old sentence would have treated the "
                "final page as partial and dropped or down-weighted its 66 runes.",
         epistemic="established",
         evidence=["analysis/lane_865_long_lag_coverage.json", "analysis/corpus_canonical.py"],
         experiment="EXP-791-LONG-LAG-POWER", section=COR, lane="865")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A5-10", "E63's 'periods up to 4000' is page-local and effectively covers only 276; the zone 277..4000 was never measured",
         "confirmed, and it undermines the audit's own replacement", "K-STAT-77: the hole is real (lane_845's pairs are inside pages, "
         "longest page 277), and the concatenated sweep 2..6000 reads 3.55/4.72/5.24 against a null of 3.95/4.68/5.36 - but the audit's "
         "powered plants (z 564/516) are streams with no plaintext, and with a plaintext the same keystream gives z 1.8", "E63 superseded by "
         "K-STAT-77: the family is open at every period", "closed"),
        ("A5-11", "their F4 (hyper-flat) retraction: lane_845 prints max of signed z, not |z|, and effective lags were 276",
         "confirmed", "K-STAT-70 refuted the claim numerically (p 0.79); the audit supplies the mechanism - 0.40 was lag 2 while max|z| is "
         "1.32 - and the same coverage hole", "both explanations now sit in the register; no anomaly exists", "closed"),
        ("A5-12", "the filter does not restart at word, line or page boundaries (word-initial 0.784 % against 3.45 % if it did)",
         "confirmed", "K-STAT-78: 25 of 3 179 word openings, 4 of 594 line openings, 0 of 54 page boundaries, against 1/29 = 3.45 % for a "
         "restart", "recorded as the stronger form of K-STAT-71", "closed"),
        ("A5-13", "169 named derivations x 3 combination rules on page 1, plant -2.97 against a null of -3.61, everything at the null",
         "cannot verify, but consistent", "their instrument is alphabet-correct, and their plant margin 0.65 nats per rune is the same order "
         "as this tree's 1.86 on a matched model; page 1 is 262 runes, so the test is a screen rather than a family exclusion", "recorded as "
         "external; the same families are covered here by E81 with 72 variants and 0 reads", "closed"),
        ("A5-14", "the corpus is exactly the first 55 pages, so no page is cut in half",
         "confirmed", "K-COR-89: sum of the first 55 page lengths is 12 956 to the rune; `corpus_canonical`'s note corrected", "fixed in the "
                                                                                                                             "loader", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A5", "audit_date": "2026-12-17",
                     "source": "fifth external audit, attack session", "claim": claim, "verdict": verdict,
                     "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in erows}
    if "E85" not in ids:
        erows.append({
            "id": "E85", "date": "2026-12-17", "lane": "865",
            "claims": ["K-STAT-77", "K-STAT-78", "K-COR-89"], "experiments": ["EXP-791-LONG-LAG-POWER"],
            "statistic": "the 29x29xlag pair tensor over the concatenated stream (lags 1..6000) for step equal-match, symbol slope-1 and "
                         "the 812 affine maps; the same statistics on plants with and without a plaintext; layout-reset counts",
            "value": "corpus 3.55 / 4.72 / 5.24 against nulls 3.95 +- 0.29 / 4.68 +- 0.31 / 5.36 +- 0.26; a periodic step key of period "
                     "500 gives slope-1 z 1.79 with a plaintext and 590.6 without; word openings 25/3179 doublet, line 4/594, page 0/54",
            "null": "120 filtered-iid streams of the same length through the identical statistics, and three plaintexts for the plant "
                    "(author's runes, filtered iid, none)",
            "argument": "statistics",
            "excludes": ["the claim that periodic step keystreams are excluded at any period",
                         "a filter restart at a word, line or page boundary"],
            "leaves": ["periodic step keystreams at every period, which only a decoder can close",
                       "whether the audit's lower-lag statistics gain anything from being read on the concatenated stream"],
            "bears_on": ["K-STAT-53", "E63", "K-STAT-71", "K-INST-331"],
            "next": "no further lag sweep of this family: P18's decoder is the instrument, and a screen cannot do it"})
    if "E86" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E86", "date": "2026-12-17", "lane": "866",
            "claims": ["K-STAT-77"], "experiments": ["EXP-791-LONG-LAG-POWER"],
            "statistic": "the power of the slope-1 and step equal-match statistics at the signal's own lag, as a function of what sits "
                         "under the keystream",
            "value": "period 500: 1.79 (author's runes), 1.99 (filtered iid), 590.6 (no plaintext); period 3000: 1.63, 1.85, 528.0",
            "null": "the same statistics on 120 filtered-iid streams: maximum 3.95-5.36",
            "argument": "instrument",
            "excludes": ["any claim that a lag statistic has power against a periodic step keystream under a natural plaintext"],
            "leaves": ["what a decoder needs to assume about the step stream's period, which is now the only route"],
            "bears_on": ["K-STAT-77", "E63"],
            "next": "the same plant construction applies to every future screen: a plant without a plaintext measures the keystream, "
                    "not the cipher"})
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
