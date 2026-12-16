"""Section 7 of the audit: the π-invariance argument, the π-composition attack, and the lag-5 echo decided by its own multiplicity.

Three things arrive here that this tree had not recorded, and one of them corrects a claim of ours in a direction that is not flattering.

1. **π-invariance.** The audit's §7.1 draws a consequence from the Lean invariant L1 that nobody had drawn: if the encoder wrote `c = π(p + k)` for any
   permutation π of the 29 runes, then IoC, the doublet deficit, T7 and every lag statistic are unchanged, and every additive decode at π ≠ id returns
   garbage. So every additive negative in both projects is conditional on π = id. That is true by construction and it re-prices the tree's negatives
   rather than refuting any of them.
2. **π-composition.** §7.2 reports the affine subfamily exhausted (812 π × 5 numeric streams × offsets 0-9 × 55 pages, best -7.461) with the full 29!
   open. This tree has never tested π-composition at all, so the row is recorded as external and priced, not as covered.
3. **The lag-5 echo.** §7.3 says the within-word lag-5 excess survives a repair-aware keyskip null, 111 against 84.3 ± 8.7, z +3.07 - contradicting
   `K-STAT-44`, which blamed the lab's null and gave z +1.63 against a shuffle. `lane_880` runs **both** nulls on the pin: the effect survives both,
   and dies to the multiplicity of scanning twelve lags. So the audit is right about the null and wrong about the law, and our own claim was right about
   the verdict for the wrong reason.

    python3 analysis/rec_710.py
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
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-795-LAG5-BOTH-NULLS"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_880_lag5_echo.json"), encoding="utf-8"))
    lags = d["lags"]
    fam = d["family_max"]
    l5, l4 = lags["5"], lags["4"]

    once(
        map_ledger.record_experiment, EXP,
        question="Is the within-word lag-5 equality excess an artefact of the other lab's null, or a real anomaly that survives a repair-aware null "
                 "and then dies to multiplicity?",
        method="one corpus (the pin, cut at 12 956 runes), one word definition (3 316 words, 12 956 runes of them); equality counts at lags 2..12 "
               "within words; two nulls of 400 draws each - a global shuffle re-split by the same word lengths, and a filtered-iid stream at "
               "s = 0.8075 re-split the same way, which is the audit's control; and the maximum over the twelve lags, standardised per lag, with the "
               "null's own maximum distribution as the bar",
        result="lag 5: %d of %d pairs (%.2f %%) against shuffle %s +- %s (z %s, p %s) and against keyskip %s +- %s (z %s, p %s). Lag 4 is close behind "
               "(%d of %d, z %s / %s). Family: the best lag is 5 under both nulls with a maximum z of %s, and a null draw reaches that in %s (shuffle) "
               "and %s (keyskip) of 400 - so the per-lag anomaly is real and the twelve-lag claim is not."
               % (l5["observed"], l5["pairs"], 100 * l5["rate"], l5["nullA_shuffle_mean"], l5["nullA_sd"], l5["z_A"], l5["p_A"],
                  l5["nullB_keyskip_mean"], l5["nullB_sd"], l5["z_B"], l5["p_B"],
                  l4["observed"], l4["pairs"], l4["z_A"], l4["z_B"],
                  fam["max_z_A"], fam["p_family_A"], fam["p_family_B"]),
        verdict="pass",
        artifacts=["analysis/lane_880_lag5_echo.py", "analysis/lane_880_lag5_echo.json"],
        lane="880")

    once(map_ledger.record_claim, "K-STAT-85",
         "The lag-5 echo is real per lag and not a law: it survives a repair-aware null (z +2.06) as well as a shuffle (z +2.09), but twelve lags are "
         "scanned and a null reaches that maximum in a quarter to a third of draws",
         detail="The correction of `K-STAT-44`, and it corrects in both directions at once. **The audit's null is not the fault.** It said 111 observed "
                "against 84.3 +- 8.7 from a keyskip simulation with matched word lengths and p_keep, z +3.07; `K-STAT-44` had said the excess was "
                "an artefact of the other lab's null and gave z +1.63 against a global shuffle. Run side by side on the pin with one word definition "
                "(3 316 words, 12 956 runes in them), lag 5 reads **%d of %d pairs, %.2f %%**, against the shuffle's %s +- %s (z +%s, p %s) and against "
                "the keyskip null's %s +- %s (z +%s, p %s). The two nulls agree, so the excess does not depend on which one is used - the audit was "
                "right to insist on the mechanistic null. **What decides it is the multiplicity they flagged and did not measure.** The statistic is "
                "the maximum over lags 2..12, and a null draw reaches the observed maximum (z %s) in **%s of shuffles and %s of keyskip draws**. So "
                "the per-lag anomaly is real, the family is not: this is a candidate, not the third law of the corpus, and the honest statement is "
                "that a within-word structure of some kind at short lags remains unexplained but undemonstrated. Lag 4 sits just below lag 5 "
                "(%d of %d pairs, z +%s shuffle, +%s keyskip), which is what a scan over twelve correlated lags is supposed to produce."
                % (l5["observed"], l5["pairs"], 100 * l5["rate"], l5["nullA_shuffle_mean"], l5["nullA_sd"], l5["z_A"], l5["p_A"],
                   l5["nullB_keyskip_mean"], l5["nullB_sd"], l5["z_B"], l5["p_B"],
                   fam["max_z_A"], fam["p_family_A"], fam["p_family_B"], l4["observed"], l4["pairs"], l4["z_A"], l4["z_B"]),
         epistemic="bounded",
         evidence=["analysis/lane_880_lag5_echo.py", "analysis/lane_880_lag5_echo.json"],
         experiment=EXP, section=STAT, lane="880", supersedes="K-STAT-44")

    once(map_ledger.record_claim, "K-INST-403",
         "Every additive negative in this tree is conditional on the encoder writing c = p + k and not c = pi(p + k): a permutation of the output "
         "alphabet leaves IoC, the doublet deficit, T7 and every lag statistic exactly unchanged",
         detail="The audit's §7.1 draws this from the Lean invariant L1 and it is right, which re-prices rather than refutes the tree's negatives. The "
                "argument is short and total: equality of two runes is preserved by any bijection, so the doublet count, its gaps, the IoC and every "
                "lag-p pair count are functions of the *equality pattern*, and π moves no equality. Consequently (a) no statistic of this corpus can "
                "see π, so the OTP-class verdict holds for π-composed encipherments exactly as for plain ones; (b) every additive decode - totient, "
                "MT, V-DELETE, the 200 key texts, all of it - returns noise at π != id even with the right key; (c) nothing in either ledger tests π, "
                "so 'the additive families are excluded' silently means 'excluded at π = id'. What this does *not* mean: that π is likely. A "
                "29! space is hostile to a hand-built cipher, and the affine subfamily is already dead by the audit's own sweep. What it does mean is "
                "that the conditional belongs in every statement of an additive negative, and it is now in this one.",
         epistemic="established",
         evidence=["analysis/lean_loop.py", "analysis/audit-register.jsonl"],
         section=INST, lane="879")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A7-11", "the Lean core is studied and reproduced: strict keyskip excluded, any plaintext fits at free key, L1 alphabet-permutation invariance, "
         "L2a/b/c skip legality, SampleBound without axioms",
         "confirmed as a description of this tree's own Lean results", "the theorems are in `lean/lp2/` and are re-run by `lane_794_lean_loop.py`; the "
         "audit's summary of what they say matches", "no change", "closed"),
        ("A7-12", "consequence of L1 that nobody drew: c = pi(p + k) leaves every corpus statistic invariant, so all additive negatives are conditional "
         "on pi = id",
         "confirmed by argument", "K-INST-403: equality patterns are preserved by any bijection, so the doublet count, gaps, IoC and lag counts are "
         "functions of the equality pattern alone", "the conditional is now written into the negative it governs; no test can settle pi without a decode",
         "closed"),
        ("A7-13", "the affine pi-composition is exhausted with power: 812 pi x 5 numeric streams x offsets 0-9 x 55 pages, best -7.461 at the noise floor; "
         "full pi (29!) open, needing a difference-chain MCMC",
         "accepted as external; not tested in this tree", "no lane here composes a permutation with the alphabet. The affine *map* family is covered "
         "(the 812 affine transformations, K-STAT-77's neighbour), but pi-composition is a different object", "priced as P28; the register does not "
         "claim the space is closed", "closed"),
        ("A7-14", "cross-lab check of the within-word echoes: lag 1 at -17 sigma (known suppression), lags 2-4 explained by a keyskip control, lag 5 "
         "confirmed as residual at z +3.07, lag 6 not confirmed",
         "half confirmed, and the half that changes a claim of ours is the null", "lane_880 and K-STAT-85: lag 5 survives our own keyskip null at "
         "z +2.06 as well as a shuffle at +2.09, so the audit's mechanistic null is the right one and our earlier blame was misplaced; but the family "
         "maximum over twelve lags is reached by a null in 27-34 per cent of draws, so it is a candidate, not a law", "K-STAT-85 supersedes K-STAT-44",
         "closed"),
        ("A7-15", "the network review: LP unresolved at 75 per cent of the book, four parallel AI laboratories converging on the OTP class, "
         "CryptanalysisBench and in-context-learning papers showing LLMs do not break polyalphabetic or algorithmic ciphers",
         "accepted as external context; no measurement of ours is implied", "nothing here is a result of this tree; the useful consequence is that the "
         "agentic plant -> corpus -> null discipline is the stronger method, which is what this tree already does", "no action", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A7", "audit_date": "2026-12-17",
                     "source": "seventh audit, section 7 (theorems, pi-composition, cross-lab)", "claim": claim,
                     "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in erows}
    if "E94" not in ids:
        erows.append({
            "id": "E94", "date": "2026-12-17", "lane": "880",
            "claims": ["K-STAT-85", "K-INST-403"], "experiments": [EXP],
            "statistic": "within-word equality counts at lags 2..12 on the pin, against two nulls of 400 draws - a global shuffle re-split by word "
                         "lengths, and a filtered-iid stream at s = 0.8075 re-split the same way - with the maximum over the twelve lags standardised "
                         "per lag as the family statistic",
            "value": "lag 5: 72 of 1 645 pairs (4.38 %) against shuffle 56.2 +- 7.6 (z +2.09, p 0.025) and keyskip 56.5 +- 7.5 (z +2.06, p 0.028); "
                     "lag 4 110 of 2 677 (z +1.69 / +1.79); family maximum z 2.09 at lag 5, reached by 26.8 % of shuffles and 33.8 % of keyskip draws",
            "null": "400 draws of each of two matched nulls, and the null's own distribution of the maximum over the twelve lags",
            "argument": "statistics",
            "excludes": ["the reading of the lag-5 echo as a law of the corpus: the per-lag anomaly survives the mechanistic null, the family claim does not",
                         "blaming the other laboratory's null for the echo, which was this tree's earlier position"],
            "leaves": ["a within-word structure at short lags that no current test demonstrates - the three candidate causes are a period-5 component, a "
                       "word-boundary interaction with the filter, and a typesetting artefact",
                       "the full pi-composition (29!), which needs P28's MCMC and is untouched here"],
            "bears_on": ["K-STAT-32", "K-STAT-44", "K-STAT-62", "K-INST-403"],
            "next": "if the echo is to be pursued it needs an independent instrument, not another null: a period-5 keystream plant with word boundaries, "
                    "asking whether the filter throws extra repeats onto lag 5 by construction"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    pids = {r["id"] for r in prows}
    if "P28-PI-COMPOSITION-MCMC" not in pids:
        prows.append({
            "id": "P28-PI-COMPOSITION-MCMC",
            "title": "Test the full alphabet-permutation composition c = pi(p + k) with a difference-chain objective inside an MCMC over pi",
            "buys": "Every additive negative in this tree - and in the other project - is conditional on the encoder not permuting the output alphabet, "
                    "and nothing in either ledger has ever tested that conditional (`K-INST-403`). The affine subfamily is already dead externally, so "
                    "what remains is a 29! space where the objective cannot be 'score the decode' (a wrong pi gives a wrong plaintext, so the score is "
                    "uninformative until pi is nearly right): it has to be a difference-chain statistic that is informative at 12 of 29 correct symbols, "
                    "inside a search over pi, with the plaintext re-voted between steps. That is an instrument, and it is the only route to a conditional "
                    "that governs hundreds of negatives.",
            "yields_reading": "maybe",
            "weight": 3,
            "hours": 6.0,
            "hours_basis": "one differencing objective (653 candidates/s by the audit's own measure), an MCMC wrapper over pi, and an EM step that "
                            "re-votes pi from the decodes; plus plants at 12, 16 and 20 correct symbols to prove the gradient exists",
            "optimization": [
                "start the MCMC from the affine family, which is already excluded, so the first question is whether anything beats it",
                "score with the difference-chain DP this tree already has for the chain reading (`K-INST-364`'s verifier), not with a language model",
                "re-vote pi from p_hat - sign*K only after the decode is above the funnel's gradient threshold",
                "plant first: a known pi at 12, 16 and 20 correct symbols, and the affine truth, which the audit reports recovering (a=17, b=5)",
            ],
            "evidence": ["analysis/audit-register.jsonl", "analysis/lane_880_lag5_echo.json",
                         "analysis/lane_859_repaired_read.py"],
            "probe": "run the audit's own positive control here: sweep the 812 affine pi over one numeric stream at offset 0 and check that the true "
                     "pi is recovered. If this tree cannot reproduce that, the instrument is not ready and the 6 hours start with the objective. "
                     "30 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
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
