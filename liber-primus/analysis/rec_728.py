"""The 27x27 claim from outside, audited: its arithmetic is exact on this corpus and its evidence is not yet evidence.

A repository published on 2026-12-16 claims the first plaintext of LP2 pages 0-2 by laying the runes in a 27-wide grid and reading five-rune blocks with three-rune keys
(outer runes kept, centre replaced by its totient, key rotated by a Mobius signature). Its opening reads "AS I GO, THE WEATHER TURNS COLD ... DIE". This tree has a
duty to test that rather than admire or dismiss it, and there are two separate questions in it.

**Is the arithmetic real on our corpus?** Yes, exactly. Their worked block is row 14, columns 14-18 with the key X-I-X rotated to X-X-I; canonical offset
(14-1)*27 + (14-1) = **364** holds **NG P EO O E**, and 21-14, 13-14, 12-10, 3-14, 18-14 give **W, EA, TH, E, R** - WEATHER, rune for rune. So the grid is this
transcription and the modular arithmetic is right. That is worth stating plainly, because a claim of this kind is usually dismissed on arithmetic it gets right.

**Is a block that reads as English evidence of a reading?** No, and the count says so. Each block is found by choosing a five-rune window, a three-rune key, whether to
apply the totient, and one of three rotations: **1.8 x 10^8** triples per block. Of all five-rune strings, **20 356** are English words (a rate of 9.9 x 10^-4,
confirmed by sampling 200 000 random triples from the real corpus at 1.06 x 10^-3). Multiplying: the expected number of dictionary-word fits **per block is about
1.9 x 10^5**. Under that space a five-letter English word is not a find, it is a near-certainty - and the same holds for a sentence assembled block by block, because
each block's window and key are chosen after the word is known.

So the claim's auditable content is not its 39 illustrations but its *prediction chain*: the same author publishes documents titled "predicting next key signature",
"predicting axis and reading direction", "predicting next key center parity". A rule that fixes the window and the key **before** the word is looked at can be tested,
and the test is the one this tree applies to everything: does the rule predict on the real corpus and fail on a null of the same statistics? That is the next file, and
until it exists the honest verdict on the claim is "not falsified, not established".

    python3 analysis/rec_728.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
EXP = "EXP-814-C27-CLAIM-AUDIT"
ART = ["analysis/lane_893_c27_claim.py", "analysis/lane_893_c27_claim.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_893_c27_claim.json"), encoding="utf-8"))
    sp = d["space"]
    hits = d["sampled"]["expected_hits_over_space"]

    once(
        map_ledger.record_experiment, EXP,
        question="The 27x27 grid claim for LP2 pages 0-2: is its arithmetic right on this corpus, and does a five-rune block that reads as English constitute evidence?",
        method="their worked block recomputed on the canonical stream at the cell coordinates they give, with the totient and the Mobius rotation as specified; then the "
               "size of the per-block choice space counted exactly, the number of five-rune English words in the rune alphabet counted from the project's dictionaries, "
               "and the resulting hit rate verified by sampling 200 000 random (window, key) pairs from the real corpus",
        result="The arithmetic is exact: offset %d holds %s, and with the rotated key %s it decodes to %s. The evidence is not yet evidence: %d windows x %d keys x %d "
               "rotations = %.3e triples per block, a five-rune word rate of %.3e (sampled %.3e), so about %.0f dictionary-word fits per block are expected. A block "
               "reading as English is therefore a property of the search until the window and the key are fixed by a rule before the word is looked at."
               % (d["example"]["offset"], d["example"]["ciphertext"], d["example"]["key"], d["example"]["letters"],
                  sp["windows"], sp["keys"], sp["rotations"], sp["triples"], sp["p_a_random_triple_spells_a_word"],
                  d["sampled"]["rate"], hits),
        verdict="pass", artifacts=ART, lane="893")

    once(map_ledger.record_claim, "K-EXT-38",
         "the 27x27 claim for LP2's first pages is arithmetically exact on this corpus - its worked block decodes to WEATHER rune for rune at offset 364 - but its "
         "illustrations are not evidence: with %.3e (window, key, rotation) triples per block and a five-rune word rate of %.3e, about %.0f dictionary-word fits per "
         "block are expected, so the claim's auditable content is its prediction chain and nothing else" % (sp["triples"], d["sampled"]["rate"], hits),
         detail="**What is verified.** Their grid is this transcription, not a private one: offset (14-1)*27 + (14-1) = **%d** in the canonical stream holds "
                "**NG P EO O E** (21, 13, 12, 3, 18), and with the key X-I-X rotated left by p = 2 to X-X-I the subtractions give **7, 28, 2, 18, 4** = "
                "**W, EA, TH, E, R** = WEATHER. The totient substitution (22 -> 10) and the Mobius-driven rotation are both applied as the claim describes. So the "
                "claim is not a transcription error and not an arithmetic error, and this tree records that plainly. **Why it is not yet a reading.** Every block is "
                "produced by choosing a five-rune window (any start cell, either direction, %d in a 27x27 grid), a three-rune key (%d), and one of three rotations: "
                "**%.3e** triples. Of the %d possible five-rune strings, **%d** are English words, a rate of **%.3e**, and sampling 200 000 random triples from the real "
                "corpus confirms it (**%.3e**). The expected number of dictionary-word fits per block is therefore about **%.0f**. Under that space a block reading as "
                "English is a near-certainty, and a sentence assembled block by block is not better, because each block's window and key are chosen after its word is "
                "known. **What would settle it.** Their own series of documents is titled around *prediction* - next key signature, axis and reading direction, next key "
                "centre parity, next ciphertext row parity. A rule that fixes the window and the key before the word is looked at is testable exactly the way this "
                "ledger tests everything: predict on the real corpus, and predict the same way on a null stream with LP2's own statistics. If the predictions hold on "
                "the first and collapse on the second, the claim is a breakthrough and this ledger's OTP-class verdict is due for a restatement. Until that test "
                "exists, the verdict is: not falsified, not established."
                % (d["example"]["offset"], sp["windows"], sp["keys"], sp["triples"], 29 ** 5, d["five_rune_words"],
                   sp["p_a_random_triple_spells_a_word"], d["sampled"]["rate"], hits),
         epistemic="bounded", evidence=ART, experiment=EXP, section=EXT, lane="893")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A20-01", "the 27x27 claim's arithmetic is wrong or its grid is a private transcription",
         "**no: both check out exactly on this corpus**",
         "K-EXT-38: canonical offset 364 holds NG P EO O E and the claim's key X-X-I yields W EA TH E R = WEATHER; the totient and the Mobius rotation are as described",
         "credit the arithmetic and audit the choices - the illustration is not the claim", "closed"),
        ("A20-02", "a five-rune block of LP2 that decodes to an English word under a three-rune key is evidence of a reading",
         "**no: about %.0f dictionary-word fits per block are expected from the choice space**" % hits,
         "K-EXT-38: %d windows x %d keys x %d rotations = %.3e triples; five-rune word rate %.3e, sampled %.3e"
         % (sp["windows"], sp["keys"], sp["rotations"], sp["triples"], sp["p_a_random_triple_spells_a_word"], d["sampled"]["rate"]),
         "the only testable part is the prediction chain: apply their rule to fix window and key before the word, on the real corpus and on a null", "open"),
        ("A20-03", "the prediction documents ('next key signature', 'axis and reading direction') are descriptions of choices already made",
         "**unresolved: not read yet**",
         "not measured: twelve documents in Start-reading-here/ describe prediction rules, and this pass audited the arithmetic and the freedom space only",
         "next pass reads those twelve and extracts one rule that can be run mechanically on the corpus and on a null", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A20", "audit_date": "2026-12-17",
                     "source": "twenty-third pass, an outside claim tested on its own arithmetic",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E110" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E110", "date": "2026-12-17", "lane": "893",
            "claims": ["K-EXT-38"], "experiments": [EXP],
            "statistic": "an outside claim recomputed on the canonical stream at its own coordinates, plus an exact count of its per-block choice space and an "
                         "empirical measure of the five-rune English-word rate",
            "value": "worked block exact (offset 364, NG P EO O E, key X-X-I, WEATHER); %.3e triples per block; five-rune word rate %.3e (sampled %.3e); about %.0f "
                     "expected dictionary-word fits per block" % (sp["triples"], sp["p_a_random_triple_spells_a_word"], d["sampled"]["rate"], hits),
            "null": "200 000 random (window, key) pairs drawn from the real corpus, and the count of five-rune English words in the project's dictionaries against the "
                    "29^5 string space",
            "argument": "statistics",
            "excludes": ["the reading of a single decoded block as evidence of a decryption",
                         "the reading of the claim as an arithmetic or transcription error"],
            "leaves": ["the claim's prediction chain as the only auditable content",
                       "a null test of that chain, which would either establish the claim or close it"],
            "bears_on": ["K-EXT-32", "K-EXT-34", "K-COR-92"],
            "next": "read the twelve prediction documents, extract one mechanically runnable rule, and run it on the corpus and on a matched null"})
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
