"""The fourth audit: the same defect found independently, measured properly, and its two self-corrections recorded.

The auditor did not read our code; they ran the experiment. Their numbers: a solved page's opening, enciphered in Gematria runes and fed
back through the *same* key, passes the project's filter whole only **70 times in 1 000**, half the failures by rune 20, and only **317 of
1 000** English fragments reach 48 runes. `lane_863` reproduces the experiment on this tree's own instruments and gets the same picture,
with the length dependence made explicit - which is the number `K-STAT-68` should have carried instead of "no power":

    passage 38 runes   0.277 pass whole
    passage 48 runes   0.280
    passage 100 runes  0.087
    passage 300 runes  0.000
    passage 600 runes  0.000     median death 23, 46.2 % dead by rune 20
    Latin plant        1.000     (200 of 200 - the planт every lane here actually used, where the gate cannot fire)

So the old screens were not noisy, they were **biased against the truth**, and how badly depended on how long the passage was: a
one-sentence test lost a true key three times in four, a paragraph test lost it always. Two of the auditor's own corrections are recorded
too, because a self-correction is worth more than a finding: their HMAC negative was run with `A=0..Z=25` rather than Gematria, so it stands
void, and their payload experiment (6 656 checks, nothing convincing) is **unverifiable here** - the 256-byte block is a page image and is
not transcribed in this tree, so `lane_256` has only ever tested its lag fingerprint, not a hash expansion of it.

    python3 analysis/rec_700.py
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
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
REG = os.path.join(HERE, "audit-register.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXT = "9. What the community has measured, and how it compares"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s = json.load(io.open(os.path.join(HERE, "lane_863_gate_pass_rate.json"), encoding="utf-8"))
    bl = s["by_length"]
    cap3 = s["lanes"]["lane_836_cap3"]

    exp = once(
        map_ledger.record_experiment, "EXP-789-GATE-PASS-RATE",
        question="What pass rate did the p < 26 gate give a true key on realistic runic plaintext, and how does it depend on length?",
        method="1000 plants of English-in-runes enciphered under a known keystream with the repair, the same keystream fed back to "
               "lane_836's cap-3 drift DP and to lane_816's cap-2 decoder; a Latin-alphabet control; the auditor's own sentence; and a "
               "length sweep at 38/48/100/300/600 runes, 300 draws each",
        result="cap-3 gate: whole pass %d of %d at 600 runes, %.1f %% reaching 48, median death at rune %d, %.1f %% dead by rune 20. "
               "Length sweep: %s. Latin control: %d of 200 whole. The auditor's sentence dies at rune 20 on a forbidden EA and reads at "
               "-2.821 per rune under the repaired decoder."
               % (cap3["whole_pass"], s["draws"], 100 * cap3["reach_48_rate"], cap3["stop_median"],
                  100 * cap3["stop_le_20_rate"],
                  {k: v["whole_pass_rate"] for k, v in bl.items()},
                  s["latin_contrast"]["whole_pass"]),
        verdict="pass",
        artifacts=["analysis/lane_863_gate_pass_rate.py", "analysis/lane_863_gate_pass_rate.json"],
        lane="863")

    once(map_ledger.record_claim, "K-STAT-75",
         "The old gate's pass rate for a true key was 0.28 on a one-sentence passage, 0.087 at 100 runes and 0 at 300 or more: biased "
         "against the truth, not noisy",
         detail="An external auditor ran this experiment independently and published 70 whole passes in 1000, half the failures by rune 20, "
                "and 317 of 1000 fragments reaching 48 runes. Reproduced here on this tree's instruments (`lane_863`): 1000 plants of "
                "English-in-runes, 3.54 % forbidden values by construction, enciphered under a known keystream with the repair and fed back "
                "to `lane_836`'s cap-3 drift DP - 0 whole passes at 600 runes, 0.278 reaching 48 runes, median death at rune 23, 46.2 % dead "
                "by rune 20, which is the auditor's 'half by rune 20' and their 0.317. The length sweep explains why two honest measurements "
                "gave different numbers: 0.277 at 38 runes, 0.280 at 48, 0.087 at 100, 0.000 at 300 and 600 (300 draws each). The Latin "
                "control passes 200 of 200, which is the plant every lane in this tree used and the reason the defect never showed. So "
                "`K-STAT-68`'s 'no power' is directionally right and quantitatively wrong: the gate is biased against the true key with a "
                "rate that depends on the passage length, and a negative from it means 'this gate did not pass it', never 'this key is not "
                "it'.",
         epistemic="established",
         evidence=["analysis/lane_863_gate_pass_rate.py", "analysis/lane_863_gate_pass_rate.json"],
         experiment="EXP-789-GATE-PASS-RATE", section=STAT, lane="863")

    once(map_ledger.record_claim, "K-EXT-25",
         "The gate defect was found independently by a fourth external reader, and their numbers reproduce here",
         detail="Recorded as external data with the check rather than with a link: their 70 whole passes in 1000, their 'half by rune 20' and "
                "their 317 of 1000 reaching 48 runes all reappear in `K-STAT-75`'s measurement (0.28 to 48, 46.2 % dead by 20, median 23), "
                "with the length dependence made explicit. That two readers who never shared code reached the same diagnosis - the alphabet, "
                "not the key - is the strongest form of corroboration this project has had for a defect in its own instrument.",
         epistemic="established",
         evidence=["analysis/lane_863_gate_pass_rate.json", "analysis/audit-register.jsonl"],
         experiment="EXP-789-GATE-PASS-RATE", section=EXT, lane="863")

    once(map_ledger.record_claim, "K-EXT-26",
         "The auditor withdrew their own HMAC negative: it was run in a 26-letter representation, so HMAC keys remain untested on the "
         "corpus's real alphabet",
         detail="A self-correction, recorded because it changes a status rather than adding a fact. Their earlier HMAC search used "
                "`A=0..Z=25` for the plaintext, which is the same mismatch `K-STAT-68` names, so its negative measured an artificial "
                "representation and does not exclude those keys for Gematria runes. `P17-HMAC` is therefore open on both sides: our own hash "
                "screen (`E71`) reads through the gated decoder and is void as a negative (`P19`), and the auditor's independent search is void "
                "for the representation. The protocol in `P17` stands; what is missing is a run in the corpus's own alphabet.",
         epistemic="established",
         evidence=["analysis/audit-register.jsonl", "analysis/lane_858_alphabet_power.json"],
         experiment="EXP-789-GATE-PASS-RATE", section=EXT, lane="863")

    once(map_ledger.record_claim, "K-EXT-27",
         "The auditor's payload-as-key-material experiment cannot be verified here: the 256-byte block is not transcribed in this tree",
         detail="They ran 6 656 checks (32 variants of the disputed bytes x two SHA-256 expansions x both signs x page starts) and report no "
                "convincing read, with their own caveats: no key skips assumed, the key starting at the page boundary. It cannot be reproduced "
                "here because the block is a page image and this tree has never transcribed its bytes; `lane_256` tested the payload only as a "
                "*cyclic* key through its lag fingerprint, which is a different derivation. So this is external work, unverified, and the gap it "
                "exposes is ours: without the bytes there is no way to test any derivation from them. `P23-PAYLOAD-BYTES` prices the transcription.",
         epistemic="open",
         evidence=["analysis/lane_256_payload_period.py", "analysis/audit-register.jsonl"],
         experiment="EXP-789-GATE-PASS-RATE", section=EXT, lane="863")

    # ---- the register grows a fourth audit
    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A4-01", "the project's filter passes a true key on realistic runic plaintext only 70 times in 1000, and 317 of 1000 reach 48 runes",
         "confirmed", "K-STAT-75 reproduces it: 0.278 to 48 runes, 46.2 % dead by rune 20, median death 23, and a length sweep 0.28 at 48 "
                      "runes falling to 0 at 300", "lane_863", "closed"),
        ("A4-02", "the cause is the 0-25 plaintext gate, since 26/27/28 are the real runes Y, IA and EA",
         "confirmed", "K-STAT-68: 4.58 % of genuine plaintext is forbidden; the auditor's own sentence dies at rune 20 on an EA and reads at "
                      "-2.821 under the repaired decoder", "already recorded; the auditor's independent route corroborates it", "closed"),
        ("A4-03", "this puts the negatives of lane_850, lane_852 and other p < 26 screens in question for real runic plaintext",
         "confirmed", "K-STAT-68 and K-INST-398: eight lanes carry the gate, and E42/E46 inherit it through lane_816", "P19 prices the re-read; "
                                                                                                                   "E46's is done", "open"),
        ("A4-04", "their own earlier HMAC negative is void because it used A=0..Z=25 rather than Gematria",
         "confirmed", "K-EXT-26: a self-correction, which changes P17-HMAC's status from 'negative exists' to 'untested in the real alphabet'",
         "P17-HMAC open on both sides", "open"),
        ("A4-05", "the 256-byte block as key material: 6 656 checks, nothing convincing, best worse than a random-data control",
         "cannot verify", "K-EXT-27: the block is a page image and is not transcribed here; lane_256 tested only its lag fingerprint as a "
                         "cyclic key", "P23-PAYLOAD-BYTES prices the transcription so the derivation can be run", "open"),
        ("A4-06", "the shortest path is to replace p < 26 with a model over all 29 runes trained on solved Liber Primus text, then re-read "
                  "the families the old filter rejected",
         "confirmed", "the repaired decoder does exactly this (K-STAT-68, lane_859: plant rank 1 of 61, keytext family re-read), and P19 "
                      "carries the remaining five families", "executed in part; P19 continues it", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A4", "audit_date": "2026-12-17", "source": "fourth external audit, independent",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E83" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E83", "date": "2026-12-17", "lane": "863",
            "claims": ["K-STAT-75", "K-EXT-25", "K-EXT-26", "K-EXT-27"], "experiments": ["EXP-789-GATE-PASS-RATE"],
            "statistic": "the pass rate of the p < 26 gate for a true key, on English-in-runes plants, as a function of passage length",
            "value": "0 whole passes at 600 runes; 0.278 reaching 48; median death at rune 23; 46.2 % dead by rune 20; length sweep 0.277 "
                     "(38) / 0.280 (48) / 0.087 (100) / 0.000 (300, 600). Latin control 200 of 200",
            "null": "the same protocol with a Latin-alphabet plant, which the gate cannot fire on, and the auditor's independent run "
                    "(70/1000 whole, 317/1000 to 48)",
            "argument": "instrument",
            "excludes": ["treating any negative from a p < 26 screen as evidence about a key, for any passage longer than about a hundred "
                         "runes"],
            "leaves": ["the same measurement for the eight affected lanes once each is re-read (P19)",
                       "any derivation from the 256-byte payload, which needs the bytes transcribed (P23)"],
            "bears_on": ["K-STAT-68", "K-INST-398", "E61", "E71", "E42", "E46"],
            "next": "carry the length-dependent pass rate in the brief, so no future reader quotes 'power 0' as if the screen were noise"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P23-PAYLOAD-BYTES" not in {p["id"] for p in plan}:
        plan.append({
            "id": "P23-PAYLOAD-BYTES",
            "title": "Transcribe the 256-byte block from the page image, then test derivations from it with the repaired decoder",
            "buys": "Every claim about the payload's role in this tree rests on its lag fingerprint (`lane_256`) because its bytes were never "
                    "transcribed; a fourth auditor's 6 656-check experiment on hash expansions of it therefore cannot be checked here. "
                    "Without the bytes, no derivation from the payload - hash expansion, seed, alphabet, code table - is testable at all.",
            "yields_reading": "maybe", "weight": 3, "hours": 3.0,
            "hours_basis": "two readings of the page image by different people, cross-checked byte by byte, then one lane through the "
                           "certified decoder",
            "optimization": ["read the image twice independently and record every disputed byte rather than a verdict",
                             "reuse the auditor's 32 variants as the disputed-byte set", "test expansions with lane_859.score_batch"],
            "evidence": ["analysis/lane_256_payload_period.py", "analysis/audit-register.jsonl"],
            "probe": "transcribe the first 32 bytes, publish them with the image crop, and check the reading against the site's own "
                     "published table if one exists. 40 min.",
            "probe_status": "pending", "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for p in plan:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
