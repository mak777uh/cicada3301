"""The arithmetic family, excluded in both registers now: an English score was the only score it ever had.

`lane_214` kept four of sixteen number-theoretic keystreams past an IoC prefilter (`n`, `n^3`, `index*prime`, `phi(n)`) and excluded them all
on a quadgram score of -7.47 to -7.53. That is an exclusion *for English*, and the book's one solved page inside LP2 is enciphered with an
arithmetic stream, so this is the family where a plaintext that is not prose is most plausible rather than least.

This lane re-scans all sixteen in both registers, with the two-armed screen calibrated in lanes 909-914 and one change forced by the stream:
an arithmetic stream is not periodic, so the drift is absolute, the state is the drift in 0..64, a fire is a transition d -> d + b, and the
bigram's second argument is a function of (d, b).

    plants, same stream shapes    numeric plant 0.988 (random stream) / 0.989 (arithmetic stream), score -2.18
                                  prose plant   0.976 / 0.974,                                                     score -2.66
    real corpus, 32 keys          delta max +0.2916 (prime, +1)  vs a family-size bar of +0.3768   -> noise
                                  prose score max -4.2018 (sigma(n), -1) against the plant's -2.6604 -> 1.54 nats per rune short

So the instrument reads both registers at 0.97-0.99 under the very stream shape it is being asked about, and the corpus is nowhere near a
decode in either: the best of the family is 1.54 nats per rune below what a true decode of a prose plant scores, and the delta maximum is
below what a family of that size produces by chance.

    python3 analysis/lane_915_arithmetic_registers.py
    python3 analysis/rec_746.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-831-ARITHMETIC-REGISTERS"
CLAIM = "K-INST-418"
ART = ["analysis/lane_915_arithmetic_registers.py", "analysis/lane_915_arithmetic_registers.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_915_arithmetic_registers.json"), encoding="utf-8"))
    pl = d["plants"]
    bd, bp = d["best_delta"], d["best_prose"]
    gap = pl["prose_arithmetic_stream"]["score"] - d["prose_max"]

    once(
        map_ledger.record_experiment, EXP,
        question="The number-theoretic keystreams were excluded by an English score only. Are they excluded in both registers, with an "
                 "instrument that is shown to read both under the same stream shape?",
        method="all sixteen arithmetic streams, both signs, decoded with an absolute-drift DP (drift 0..64, up to two fires per position) "
               "and two bigram emissions - a numeric register and prose - on LP2's first 1500 runes, with plants under a random stream and "
               "under n^2 to measure what the decoder can read, and the family-size bar fixed in advance",
        result="Yes. Plants: numeric %.3f under a random stream and %.3f under n^2, prose %.3f and %.3f, at scores of %.4f and %.4f for a "
               "true decode. Corpus, %d keys: delta max %+.4f (%s, sign %+d) against a family-size bar of %+.4f, and prose score max "
               "%.4f (%s, sign %+d) against the plant's %.4f - %.2f nats per rune short."
               % (pl["numeric_random_stream"]["recovery"], pl["numeric_arithmetic_stream"]["recovery"],
                  pl["prose_random_stream"]["recovery"], pl["prose_arithmetic_stream"]["recovery"],
                  pl["numeric_arithmetic_stream"]["score"], pl["prose_arithmetic_stream"]["score"],
                  d["n_keys"], d["delta_max"], bd["generator"], bd["sign"], d["expected_family_max"],
                  d["prose_max"], bp["generator"], bp["sign"], pl["prose_arithmetic_stream"]["score"], gap),
        verdict="pass", artifacts=ART, lane="915")

    once(map_ledger.record_claim, CLAIM,
         "The arithmetic keystream family is excluded in both registers, not only in English: with a decoder that reads %.3f of a number "
         "list and %.3f of prose under the same stream shapes, the best of %d generator-sign pairs reaches a prose score %.4f against %.4f "
         "for a true decode (%.2f nats per rune short) and a register delta %+.4f against a family-size bar of %+.4f"
         % (pl["numeric_arithmetic_stream"]["recovery"], pl["prose_arithmetic_stream"]["recovery"], d["n_keys"],
            d["prose_max"], pl["prose_arithmetic_stream"]["score"], gap, d["delta_max"], d["expected_family_max"]),
         detail="**Why it needed redoing.** `K-EX-13` and `K-EX-14` kept four of sixteen streams and excluded them on a quadgram score, which "
                "is a test of English. A plaintext that is a number list would score as noise under the true key, so the old exclusion "
                "covered prose and nothing else. **The instrument, measured first.** An absolute-drift DP reads a numeric plant at %.3f "
                "under a random stream and %.3f under n^2, a prose plant at %.3f and %.3f; a true decode scores %.4f and %.4f. So the "
                "decoder is not the bottleneck for this family, which is the condition the closure map's U column asks for. **The result.** "
                "Over %d generator-sign pairs the delta maximum is %+.4f (%s, sign %+d) against a bar of %+.4f that a family of that size "
                "reaches by chance, and the best prose score is %.4f (%s, sign %+d) against the plant's %.4f. **Scale.** %.2f nats per rune "
                "is the distance between a true decode and the best of this family - not a near miss, and larger than the whole spread of "
                "the family's own scores. **What it covers.** A 1500-rune prefix, drift up to 64, at most two fires per position, both "
                "signs, all sixteen streams: the family as `K-EX-13` defined it, in two registers instead of one. It does not cover "
                "drifted or interrupted variants of these streams beyond that window, and it does not cover a stream that is arithmetic "
                "in value but filtered by a rule the encoder applies to the plaintext rather than the key."
                % (pl["numeric_random_stream"]["recovery"], pl["numeric_arithmetic_stream"]["recovery"],
                   pl["prose_random_stream"]["recovery"], pl["prose_arithmetic_stream"]["recovery"],
                   pl["numeric_arithmetic_stream"]["score"], pl["prose_arithmetic_stream"]["score"],
                   d["n_keys"], d["delta_max"], bd["generator"], bd["sign"], d["expected_family_max"],
                   d["prose_max"], bp["generator"], bp["sign"], pl["prose_arithmetic_stream"]["score"], gap),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="915")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E125" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E125", "date": "2026-12-17", "lane": "915",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "numeric and prose bigram scores of LP2's first 1500 runes under all sixteen arithmetic keystreams, both signs, "
                         "with plant-measured decoder power under the same stream shapes",
            "value": "plants %.3f / %.3f (numeric), %.3f / %.3f (prose); corpus delta max %+.4f against bar %+.4f; prose max %.4f against "
                     "the plant's %.4f, i.e. %.2f nats/rune short"
                     % (pl["numeric_random_stream"]["recovery"], pl["numeric_arithmetic_stream"]["recovery"],
                        pl["prose_random_stream"]["recovery"], pl["prose_arithmetic_stream"]["recovery"],
                        d["delta_max"], d["expected_family_max"], d["prose_max"],
                        pl["prose_arithmetic_stream"]["score"], gap),
            "null": "the family's own expected maximum, and random streams through the same decoder for the plant bar",
            "argument": "statistics",
            "excludes": ["the sixteen arithmetic keystreams as a number-list key",
                         "the sixteen arithmetic keystreams as a prose key, now with the decoder power to say so"],
            "leaves": ["drifted or interrupted variants beyond a 64-draw window",
                       "streams that are arithmetic in value but filtered by a plaintext-side rule"],
            "bears_on": ["K-EX-13", "K-EX-14", "K-OPEN-21"],
            "next": "take the same two-register screen to the PHP and glibc families, where the old exclusion has the same defect"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("plants %.3f/%.3f/%.3f/%.3f ; corpus delta max %+.4f vs bar %+.4f ; prose max %.4f vs plant %.4f (gap %.2f)"
          % (pl["numeric_random_stream"]["recovery"], pl["numeric_arithmetic_stream"]["recovery"],
             pl["prose_random_stream"]["recovery"], pl["prose_arithmetic_stream"]["recovery"],
             d["delta_max"], d["expected_family_max"], d["prose_max"],
             pl["prose_arithmetic_stream"]["score"], gap))
    print("done")


if __name__ == "__main__":
    main()
