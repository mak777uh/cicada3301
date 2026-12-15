"""The external audit of 2026-12-16, answered with arithmetic: two findings accepted and fixed, one answered better than it was asked.

The audit (`K-AUD-01`..`K-AUD-05`, an outside agent working from a fresh clone) made five findings. This recorder writes down the disposition and
the numbers behind each, because a correction that is not in the ledger did not happen.

  * `K-AUD-02` — "the fire count is not independent of the doublet count" — **accepted, and it was an error**: `lane_828` computes 359 as 445
    expected equal pairs minus 86 observed, so "0.807" and "0.8129" are two monotone functions of the same 86 doublets. `elephant_view.py` called
    it an independent check and no longer does. The audit is also right that three quantities have been conflated: simulated at the corpus's own s,
    the encoder produces 353 positions with a fire and 364 total fires, against closed forms 363.1 and 373.6; the derived 360.7 is a third thing.
  * `K-AUD-01` — "the mechanism is not identifiable from the ciphertext" — **accepted**: a chain cipher with increment 0 at probability
    r = 86/12955 and uniform increments otherwise reproduces every observable, and on the same English plaintext it produces 74 doublets where the
    repair model produces 94 and the corpus has 86, with χ² 27.6 / 21.6 / 26.4 and IoC×29 0.99997 / 0.99950 / 0.99987. The repair model is now
    recorded as a description, not an identification.
  * `K-AUD-03` — "E69 excluded pi(n) from one simulation, without established decoder power" — **accepted as a criticism, and the conclusion is
    now carried by a bound that needs no decoder**: a printed repeat is *forced* whenever the plaintext repeats across two positions where the
    keystream does not change. For pi(n) that forced count is 343-365 over 29 offsets and both signs (mean 353.6), against 86 in the corpus; the
    same procedure on a random keystream gives 7-25. So pi(n) is excluded by arithmetic, and the fire-budget framing is retained only as a
    heuristic.
  * `K-AUD-04` — "the public copy cannot reproduce the lanes" — **accepted**: `data/kjv.txt` is gitignored, so every lane that calls
    `l834.english()` failed in a fresh clone, and `lane_852` silently shrank its word set when the list was missing. Fixed: `english_source()`
    falls back to a committed Bible and says so on stderr; `lane_852` fails closed; `data/MANIFEST.md` records the SHA-256 of every input.
  * `K-AUD-05` — "HMAC-SHA256 is not in the hash family" — **accepted as work**: recorded as plan row `P17-HMAC`, with the audit's protocol
    (test vectors, plants across s and drift, same-size null) as its requirement.

  python3 analysis/rec_695.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SRC = os.path.join(HERE, "lane_854_audit_response.json")
STAT = "2. Statistics of the corpus and what they exclude"
EXT = "9. What the community has measured, and how it compares"
E = "EXP-783-AUDIT-RESPONSE"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    f = s["fires"]
    fr = s["forced_repeats"]
    mo = s["models"]
    d = s["corpus"]["doublets"]

    result = ("Three findings checked by computation. Fires: 445 - 86 = %.1f is derived, not observed; simulated at the corpus's own s the "
              "encoder produces %.0f positions with a fire and %.0f total fires against closed forms %.1f and %.1f. Identifiability: a chain "
              "law with increment 0 at probability r reproduces every observable - on English it gives %d doublets against the repair model's %d "
              "and the corpus's %d (chi2 %.1f / %.1f / %.1f, IoC x29 %.5f / %.5f / %.5f). pi(n): forced repeats over 29 offsets and both signs "
              "are %d-%d (mean %.1f) against %d in the corpus, with a random keystream giving %d-%d, so the exclusion needs no decoder."
              % (f["derived_suppressed"], f["simulated_positions_with_fire"], f["simulated_total_fires"],
                 f["closed_form_positions_with_fire"], f["closed_form_total_fires"],
                 mo["chain_stats"]["doublets"], mo["additive_stats"]["doublets"], mo["corpus_stats"]["doublets"],
                 mo["chain_stats"]["chi2_uniform"], mo["additive_stats"]["chi2_uniform"], mo["corpus_stats"]["chi2_uniform"],
                 mo["chain_stats"]["ioc_x29"], mo["additive_stats"]["ioc_x29"], mo["corpus_stats"]["ioc_x29"],
                 fr["pi_n"]["min"], fr["pi_n"]["max"], fr["pi_n"]["mean"], d, fr["random"]["min"], fr["random"]["max"]))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Are the external audit's three substantive objections to this tree correct - the fire count's "
                                            "independence, the identifiability of the mechanism, and the exclusion of pi(n) - and what does "
                                            "arithmetic say about each?",
                              "--method", "analysis/lane_854_audit_response.py: (A) the three fire quantities from the encoder at the corpus's "
                                          "own suppression and from their closed forms; (B) the chain law's transition matrix against the "
                                          "repair law's, and both generative models run on the same English plaintext for four observables; "
                                          "(C) forced printed repeats for pi(n) - positions where the plaintext repeats across an unchanged "
                                          "keystream - over all 29 offsets and both signs, with a random keystream as control.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_854_audit_response.py",
                              "--artifact", "analysis/lane_854_audit_response.json", "--lane", "854"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    claims = [
        ("K-STAT-59", STAT, "established",
         "The two estimates of the filter strength are not independent: both are monotone functions of the same 86 doublets, so the 0.807 the "
         "ledger called a check and the 0.8129 it called the fit agree by construction. Three quantities had been conflated and are now "
         "separated: the suppressed repeats (445 - 86 = 360.7, derived), the positions carrying at least one redraw (363.1 expected, 353 "
         "simulated) and the total redraws (373.6 expected, 364 simulated).",
         "Found by the external audit of 2026-12-16 (K-AUD-02) and confirmed here by reading lane_828, where FIRES = 359 is written as '445 "
         "expected equal pairs at 1/29 minus 86 observed'. elephant_view.py called this an independent check and now records it as the same "
         "counter through another formula. What survives unchanged: the parameter value, its tolerance, and every screen that used it - the "
         "error was in the claim of independence, not in the arithmetic. related: K-STAT-23, K-STAT-41, K-STAT-51."),
        ("K-STAT-60", STAT, "established",
         "The mechanism is not identifiable from the ciphertext. A chain cipher whose increments are 0 with probability r = 86/12955 and uniform "
         "on 1..28 otherwise reproduces every statistic this tree measures; run on the same English plaintext it yields 74 doublets against the "
         "repair model's 94 and the corpus's 86, with chi-square 27.6 / 21.6 / 26.4 and IoC x29 0.99997 / 0.99950 / 0.99987. The repair model is "
         "therefore a description that fits, not an identification.",
         "Accepted from the external audit (K-AUD-01) and verified by simulation rather than by argument. The consequence for this tree is "
         "wording, not arithmetic: 'the deficit belongs to the filter' becomes 'on this description the deficit is placed in the filter', and "
         "the OTP statement becomes conditional on the description. K-STAT-51's statistics stand; its identification language is superseded by "
         "this sentence. related: K-STAT-51, K-STAT-52, K-STAT-53, K-STAT-59."),
        ("K-STAT-61", STAT, "established",
         "pi(n) is excluded by a bound that needs no decoder: a printed repeat is forced wherever the plaintext repeats across two positions where "
         "the keystream does not change. For pi(n) that count is 343-365 over all 29 offsets and both signs (mean 353.6), against 86 repeats in "
         "the corpus, while a random keystream forces 7-25. Any cap, drift budget or alphabet leaves the forced count unchanged.",
         "This replaces the argument of K-STAT-56, which the external audit correctly found too weak: that lane excluded pi(n) from one simulated "
         "fire count with one alignment and a decoder whose plant had died at position 787 (K-AUD-03). The forced-repeat count is an arithmetic "
         "consequence of the keystream's shape and the plaintext's repeat rate, so it does not depend on the screen at all. related: K-STAT-56, "
         "K-STAT-51, E69."),
    ]
    for cid, section, epi, text, detail in claims:
        try:
            subprocess.run(LED + ["claim", "--id", cid, "--section", section, "--lane", "854", "--epistemic", epi,
                                  "--text", text, "--detail", detail, "--experiment", E,
                                  "--evidence", "analysis/lane_854_audit_response.py",
                                  "--evidence", "analysis/lane_854_audit_response.json"], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % cid)

    ext_text = ("An external audit (an agent working from a fresh clone on 2026-12-16, findings K-AUD-01..05) checked this tree and was right "
                "about four of five things: the fire count is not an independent estimate, the mechanism is not identifiable from the "
                "ciphertext, E69's exclusion of pi(n) rested on one simulation with an unestablished decoder, and the public copy could not "
                "reproduce the lanes because data/kjv.txt is not committed. All four are now fixed or restated (K-STAT-59, K-STAT-60, "
                "K-STAT-61, data/MANIFEST.md plus a fail-closed word list); the fifth, that HMAC-SHA256 was never in the hash family, is "
                "recorded as plan row P17-HMAC.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-EXT-22", "--section", EXT, "--lane", "854", "--epistemic", "established",
                              "--text", ext_text,
                              "--detail", "Recorded as data with its disposition, because an audit that is not answered in the ledger leaves "
                                          "the error in circulation. The audit's own copy was HEAD ebe6176 rather than the 67c7fe9 it asked "
                                          "for, and its preflight was red for input reasons - which is itself the finding K-AUD-04 names.",
                              "--experiment", E,
                              "--evidence", "analysis/lane_854_audit_response.py"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-EXT-22")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    for r in rows:
        if r["id"] == "E69":
            r["claims"] = sorted(set(r.get("claims", []) + ["K-STAT-61"]))
            r["argument"] = "theorem (forced repeats)"
            r["value"] = ("pi(n) forces 343-365 printed repeats over 29 offsets and both signs (mean 353.6) against the corpus's 86; a random "
                          "keystream forces 7-25. K-STAT-56's fire-budget framing is retained as a heuristic only.")
            r["next"] = "none: the bound is arithmetic and independent of decoder power"
    if "E73" not in have:
        rows.append({
            "id": "E73", "date": "2026-12-16", "lane": "854",
            "claims": ["K-STAT-59", "K-STAT-60", "K-STAT-61", "K-EXT-22"], "experiments": [E],
            "statistic": "the three corrections an external audit forced: fire-count provenance, identifiability of the mechanism, and a "
                         "decoder-free bound on pi(n)",
            "value": "fires: derived 360.7 vs simulated 353 positions / 364 total vs closed forms 363.1 / 373.6; models: chain 74 doublets, "
                     "repair 94, corpus 86 with chi-square 27.6 / 21.6 / 26.4; pi(n) forced repeats 343-365 against 86, random 7-25",
            "null": "a random keystream for the forced-repeat count, and the same English plaintext for both generative models",
            "argument": "data",
            "excludes": ["pi(n) as a keystream, under any offset, sign, alphabet, cap or drift, by arithmetic rather than by screen",
                         "the claim that the filter strength was measured twice independently"],
            "leaves": ["the identification of the mechanism, which no statistic on the ciphertext can settle",
                       "HMAC-SHA256 and the other keyed-hash constructions (P17-HMAC)"],
            "bears_on": ["K-STAT-51", "K-STAT-56", "K-STAT-23", "K-AUD-01", "K-AUD-02", "K-AUD-03", "K-AUD-04", "K-AUD-05"],
            "next": "keep the description/identification distinction in every future claim that touches the filter"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P17-HMAC" not in {p["id"] for p in plan}:
        plan.append({
            "id": "P17-HMAC",
            "title": "Run the keyed-hash family the audit named, with test vectors and plants before the family",
            "buys": "The hash lane covered SHA-256 in counter mode (both orders), SHAKE-128 and mt19937 seeded by the hash; HMAC-SHA256 was never "
                    "in it, and the audit is right that this is an unexamined derivation a puzzle-maker could have used. It is cheap under the "
                    "read-length sieve and it is the only family an outside reader has proposed with a concrete construction.",
            "yields_reading": "maybe", "weight": 2, "hours": 0.4,
            "hours_basis": "measured: the hash lane screened 20 076 keystreams and read every survivor whole in under a minute",
            "optimization": ["reuse lane_852's sieve and stage-2 read rather than writing a second pipeline",
                             "test the generator against a reference HMAC implementation before any family (the audit asks for test vectors)",
                             "screen both roles: as a symbol keystream with repair, and as a step keystream"],
            "evidence": ["analysis/lane_852_hash_keys.py", "analysis/lane_854_audit_response.json"],
            "probe": "Check HMAC-SHA256 output against hmac.new for three keys and confirm a plant reads 12 956/12 956. 10 min.",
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
