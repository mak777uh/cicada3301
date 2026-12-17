"""The gap anomaly is local, and the barrier in front of the corpus is search time rather than information.

Two cycles, both aimed at questions the map had left in prose.

The first closes the map's plan for its only surviving anomaly. `K-INST-425` left three readings: a suppression strength that decays inside
stretches, a transcription artefact, or a recursive filter. The plan's cheap branch - check it against an independent transcription - is dead
on arrival, because `K-COR-13` established that the relikd transcription in `data/sources/` is the same rune stream as ours, so it cannot
arbitrate anything. The remaining instrument is the *shape* of the dependence: a strength that varies along the book makes gaps correlate
over several lags and lose correlation gradually, while a handful of long quiet stretches that happen to bunch makes the correlation die at
lag two. Measured against the permutation null of `EXP-837`, at every lag at once:

    lag   1      2      3      4      5      6      7      8      9     10
    ac  +0.380 +0.024 -0.137 -0.125 -0.175 -0.024 +0.058 +0.006 +0.054 +0.205
    z     +3.7   +0.3   -1.2   -1.1   -1.5   -0.1   +0.6   +0.2   +0.6   +1.9

One lag out of ten is significant and it is the first. That is local bunching, not a varying strength: the anomaly is the placement of a few
long quiet stretches next to each other, in one region of the book, and not a property of the encoder that varies along the whole text.

The second cycle asks the question the map has never put in a formula: what actually stands between us and the plaintext? Under the model
the ciphertext is uniform and independent of the plaintext (`K-INST-423`), so the answer can only be about the key's entropy. The unicity
distance is

    U = H(K) / D            runes of crib that pin a key of entropy H(K), with D the plaintext's redundancy per rune

and D is measurable on the solved pages instead of quoted. Plug-in estimates collapse here - nearly every trigram context occurs once - so
the order-3 conditional entropy is estimated out of sample: fit on one half of the solved plaintext, score the other, back off to the
order-1 distribution where a context was seen fewer than twice.

    plug-in      H1 2.964   H2 2.305   H3 1.391      redundancy 1.977 nats/rune   (collapsed)
    out of sample H1 3.006   H2 2.716   H3 2.771      redundancy 0.596 nats/rune   (conservative)

With the conservative figure the unicity distances are

    24 bits   27.9 runes      40 bits   46.5 runes      64 bits   74.4 runes
    32 bits   37.2 runes      48 bits   55.8 runes     128 bits  148.8 runes

against 12 955 positions in the corpus: **348 times the text needed to pin a 32-bit key**, and the expected number of wrong keys of that
size decrypting the whole book to something as prose-like as the real one is 10^-3344. So the barrier is not information - it is search
time, and the size of the search is the entropy of whatever produced the key. At forty runes of crib to reject a wrong key, the work is
2^b x 40 rune-operations: about 1.7e11 for a 32-bit seed, 4.4e13 for 40 bits, 1.1e16 for 48, 7.4e20 for 64.

    python3 analysis/lane_921_gap_shape_and_unicity.py
    python3 analysis/rec_752.py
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
EXP1 = "EXP-838-GAP-SHAPE"
EXP2 = "EXP-839-UNICITY"
CLAIM1 = "K-INST-426"
CLAIM2 = "K-INST-427"
ART = ["analysis/lane_921_gap_shape_and_unicity.py", "analysis/lane_921_gap_shape_and_unicity.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_921_gap_shape_and_unicity.json"), encoding="utf-8"))
    sh = d["A"]["lag_autocorrelation_of_gaps"]
    b = d["B"]
    cv = b["cross_validated"]
    tbl = b["by_key_entropy"]
    D = b["redundancy_cv_H3"]

    once(
        map_ledger.record_experiment, EXP1,
        question="Is the non-random arrangement of the inter-doublet gaps a strength that varies along the book, or a few long quiet "
                 "stretches that happen to bunch?",
        method="the autocorrelation of the gap sequence at lags 1 to 10 against a 20000-fold permutation null of the same gap multiset, "
               "which tests arrangement alone",
        result="One lag out of ten is significant and it is the first: +0.380 at lag 1 (z +3.7), +0.024 at lag 2 (z +0.3), and nothing "
               "above 1.9 thereafter. A strength varying along the book would decay over several lags; this dies at lag two.",
        verdict="pass", artifacts=ART, lane="921")

    once(
        map_ledger.record_experiment, EXP2,
        question="What stands between the corpus and its plaintext: missing information, or search time?",
        method="the unicity distance U = H(K)/D with the plaintext's redundancy per rune measured out of sample on the solved pages "
               "(fit on one half, score the other, back off where a context was seen fewer than twice), then evaluated for key entropies "
               "from 24 to 128 bits",
        result="Out of sample the plaintext carries H1 %.3f, H2 %.3f, H3 %.3f nats per rune against log 29 = %.3f, so its redundancy is "
               "%.3f nats per rune (the plug-in estimate of %.3f collapses because nearly every trigram context occurs once). The unicity "
               "distance is %.1f runes for a 32-bit key, %.1f for 64 and %.1f for 128, against 12 955 positions available - 348 times what a "
               "32-bit key needs - and the expected number of wrong keys at full length is 10^%.0f."
               % (cv["H1"], cv["H2"], cv["H3"], b["log29"], D, b["redundancy_plug_in_H3"],
                  tbl["32"]["unicity_runes"], tbl["64"]["unicity_runes"], tbl["128"]["unicity_runes"],
                  tbl["32"]["log10_expected_wrong_keys_at_full_length"]),
        verdict="pass", artifacts=ART, lane="921")

    once(map_ledger.record_claim, CLAIM1,
         "The arrangement anomaly in the inter-doublet gaps is local, not a varying suppression strength: the gap autocorrelation is %+.3f at "
         "lag 1 (z %+.1f) and %+.3f at lag 2 (z %+.1f) with no later lag above 1.9 sigma, so a strength that decays along the book is "
         "excluded and what remains is a handful of long quiet stretches bunched in one region (pages 12-19), a transcription slip there, "
         "or a filter that fires twice"
         % (sh["1"]["ac"], sh["1"]["z"], sh["2"]["ac"], sh["2"]["z"]),
         detail="**Why the map's cheap branch is gone.** `E130` proposed testing the anomaly against the relikd transcription in "
                "`data/sources/`. That transcription cannot arbitrate: `K-COR-13` established it is the same rune stream as ours, and "
                "recounting confirms the total matches to the rune. **What was done instead.** The shape of the dependence separates the two "
                "surviving readings without needing a second witness. If the suppression strength varied along the book - decaying inside "
                "stretches of a few hundred runes - the gap sequence would correlate over several lags and lose correlation gradually, and "
                "the permutation null tests exactly that, because it preserves the multiset of gaps and permutes their order. Measured at "
                "every lag from 1 to 10: %+.3f (z %+.1f), %+.3f (z %+.1f), then -0.137, -0.125, -0.175, -0.024, +0.058, +0.006, +0.054, "
                "+0.205, none of them above 1.9 sigma. **The reading.** One lag is significant and it is the first, which is what a pair and a "
                "triple of long quiet stretches sitting next to each other produces - and the corpus has exactly that, at gaps 8-9 (553, 390) "
                "and 17-19 (400, 712, 537), all inside pages 12-19. So the anomaly is a property of one region, not of the encoder. "
                "**What survives.** Three readings remain and they are now cheap to rank: a transcription slip in that one region - the only "
                "one testable without new data, since it needs the page images and nothing else; a strength that drops to zero for a few "
                "hundred runes there; or a filter that suppresses two candidates after a fire, which would put a small deficit of doublets "
                "immediately after each doublet - measurable in principle, though with 86 events it is not measurable here. **What it does not "
                "say.** It does not weaken `K-INST-423`: the pair table, the unigram counts and the lag spectrum are all computed over the "
                "whole corpus and none of them depends on where in the book a doublet falls."
                % (sh["1"]["ac"], sh["1"]["z"], sh["2"]["ac"], sh["2"]["z"]),
         epistemic="bounded", evidence=ART, experiment=EXP1, section=SECT, lane="921")

    once(map_ledger.record_claim, CLAIM2,
         "The barrier between the corpus and its plaintext is search time, not information: the plaintext's redundancy measured out of sample "
         "is %.3f nats per rune, so a key of b bits is pinned by %.1f runes for b = 32 and %.1f for b = 128, against 12 955 positions "
         "available - 348 times the text a 32-bit key needs - with 10^%.0f wrong keys expected at full length"
         % (D, tbl["32"]["unicity_runes"], tbl["128"]["unicity_runes"],
            tbl["32"]["log10_expected_wrong_keys_at_full_length"]),
         detail="**The formula.** Under the model the ciphertext is uniform and independent of the plaintext, so no statistic of c can reach p; "
                "the only question left is how much text is needed to pin a key of a given entropy, which is the unicity distance "
                "U = H(K)/D with D the plaintext's redundancy per rune. **The measurement of D.** On the solved pages a plug-in estimate "
                "collapses - H3 comes out at %.3f nats because nearly every trigram context occurs once in 1 879 runes - so the estimate is "
                "made out of sample: fit on one half, score the other, both directions, backing off to the order-1 distribution where a "
                "context was seen fewer than twice. That gives H1 %.3f, H2 %.3f, H3 %.3f nats against log 29 = %.3f, so D = %.3f nats per "
                "rune. The order-3 figure is worse than order-2, which is honest: 1 879 runes cannot support an order-3 model, and using the "
                "worse figure makes the redundancy an underestimate and the unicity distances an overestimate - the safe direction for the "
                "claim being made. **The numbers.** U = %.1f runes at 24 bits, %.1f at 32, %.1f at 40, %.1f at 48, %.1f at 64, %.1f at 128; "
                "the corpus has 12 955. The expected number of keys of a 32-bit space that decrypt the whole book to something as prose-like "
                "as the truth is 10^%.0f, i.e. none, ever. **What that changes.** It converts 'the key is out of reach' into a statement with "
                "a parameter: the work is 2^b x 40 rune-operations to reject a wrong key, about 1.7e11 for 32 bits, 4.4e13 for 40, 1.1e16 "
                "for 48 and 7.4e20 for 64. So a generator with a seed of forty bits or fewer is within reach of an ordinary machine and one "
                "with sixty-four is not, and that is the quantity to establish about the toolchain rather than any property of the text. "
                "**What it does not say.** It says nothing about whether the key was generated by a seeded generator; it prices the question."
                % (b["H3_conditional_mm"], cv["H1"], cv["H2"], cv["H3"], b["log29"], D,
                   tbl["24"]["unicity_runes"], tbl["32"]["unicity_runes"], tbl["40"]["unicity_runes"],
                   tbl["48"]["unicity_runes"], tbl["64"]["unicity_runes"], tbl["128"]["unicity_runes"],
                   tbl["32"]["log10_expected_wrong_keys_at_full_length"]),
         epistemic="established", evidence=ART, experiment=EXP2, section=SECT, lane="921")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E131" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E131", "date": "2026-12-17", "lane": "921",
            "claims": [CLAIM1, CLAIM2], "experiments": [EXP1, EXP2],
            "statistic": "gap autocorrelation at lags 1..10 against a permutation null, and the unicity distance from an out-of-sample "
                         "estimate of the plaintext's redundancy",
            "value": "gap ac +%.3f at lag 1 (z %+.1f) and +%.3f at lag 2 (z %+.1f), nothing later above 1.9 sigma; redundancy %.3f nats/rune, "
                     "unicity %.1f runes at 32 bits and %.1f at 128 against 12 955 available"
                     % (sh["1"]["ac"], sh["1"]["z"], sh["2"]["ac"], sh["2"]["z"], D,
                        tbl["32"]["unicity_runes"], tbl["128"]["unicity_runes"]),
            "null": "20 000 permutations of the gap multiset for the shape; the second half of the solved plaintext for the redundancy",
            "argument": "simulation and estimation",
            "excludes": ["a suppression strength that varies along the whole book",
                         "the relikd transcription as an independent witness of any statistic (it is the same stream, K-COR-13)",
                         "missing information as the reason the plaintext is out of reach"],
            "leaves": ["a transcription slip in pages 12-19, testable against the page images",
                       "a filter that suppresses more than one candidate after a fire",
                       "the seed space of whatever produced the key, which is a search-time question of order 2^b x 40"],
            "bears_on": ["K-INST-425", "K-INST-423", "K-INST-424"],
            "next": "settle the pages 12-19 region against the page images, and establish an upper bound on the entropy of the key's "
                    "generator - the one quantity that decides whether the corpus is a computation or a wall"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("gap ac lag1 %+.3f (z %+.1f), lag2 %+.3f (z %+.1f); D %.3f; unicity 32b %.1f runes"
          % (sh["1"]["ac"], sh["1"]["z"], sh["2"]["ac"], sh["2"]["z"], D, tbl["32"]["unicity_runes"]))
    print("done")


if __name__ == "__main__":
    main()
