"""Six structural index maps, all at the uniform value: reversal, cyclic shifts, pages, transposition.

Follows `K-INST-437`. The remaining self-key class is a derivation whose index map is structural rather than positional - the key read from the
same text through the book's reversal, its pages, or a transposition. Each is arithmetic, so each is cheap and each is decisive:

    map                     range tested        best on the corpus     reference
    reverse                 both signs          -3.989                uniform -3.995, English -2.965
    cyclic shift            12 955 shifts       -3.948 (s = 2492/10464)
    previous page           both signs          -4.008
    page-reset chain        L = 1..60           -3.966 at L = 1, median -3.993
    transposition, width W  W = 2..60           -4.466

Nothing reaches the English value. The certification is split honestly: for the page-reset map, which is forward and therefore encodable, a
plant is built from solved-page plaintext and decodes at -2.965 exactly; for the self-referential maps a plant cannot be built at all, because
c_i = p_i + c_sigma(i) is a linear system over Z_29 that is invertible only when the index permutation's cycles admit it - so those families
rest on the metric, which is certified by the same plant. Word-anchored indexing was not tested as a decode in this run and is left open rather
than reported as negative.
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
EXP = "EXP-852-INDEX-MAPS"
CLAIM = "K-INST-438"
ART = ["analysis/lane_933_structural_index_maps.py", "analysis/lane_933_structural_index_maps.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_933_structural_index_maps.json"), encoding="utf-8"))
    f = d["families"]
    pl = f["plants"]

    once(
        map_ledger.record_experiment, EXP,
        question="Is the key the same text read through a structural index map - reversed, cyclically shifted, page-anchored, or transposed?",
        method="for each map the plaintext is computed by arithmetic (p_i = c_i - c_map(i)) in both signs and scored under the English "
               "unigram; 12 955 cyclic shifts, 60 page-reset lags, 59 transposition widths, and the reversal; the page-reset family carries a "
               "plant built by the same rule, and the metric is certified by that plant for every family",
        result="Every map sits at the uniform value: reverse %.3f and %.3f, best cyclic shift %.3f out of 12 955, previous page %.3f, "
               "page-reset chain %.3f at its best lag of 60, transposition %.3f. The page-reset plant decodes at %.3f, which is exactly the "
               "English reference, so the instrument separates a true map from noise by a full nat."
               % (f["reverse"]["1"]["corpus"], f["reverse"]["-1"]["corpus"], f["cyclic_shift"]["best"]["1"]["score"],
                  f["previous_page"]["1"]["corpus"], f["page_reset_chain"]["best"], f["transposition"]["best"],
                  pl["page_reset_plant"]),
        verdict="pass", artifacts=ART, lane="933")

    once(map_ledger.record_claim, CLAIM,
         "No structural index map makes the corpus read as English: reversal %.3f, the best of 12 955 cyclic shifts %.3f, previous page "
         "%.3f, the best page-reset chain %.3f and the best transposition %.3f, against -2.965 for a certified chain of English and -3.995 for "
         "uniform - so the key is not the same text read through the book's own reversal, its pages, or a transposition"
         % (f["reverse"]["1"]["corpus"], f["cyclic_shift"]["best"]["1"]["score"], f["previous_page"]["1"]["corpus"],
            f["page_reset_chain"]["best"], f["transposition"]["best"]),
         detail="**What was tested and how.** Six index maps, each giving the plaintext by arithmetic rather than by search: reversal of the "
                "whole corpus in both signs; every cyclic shift of the corpus in both signs, 12 955 of them; the text of the page above, "
                "aligned at its head; a chaining that resets at every page head, for lags 1 to 60; and the column-major read of the text at "
                "every width from 2 to 60. **The certification.** A forward map can be planted, and the page-reset one is: built from "
                "solved-page plaintext it decodes at %.3f, which is the English reference to three decimals, while uniform sequences score "
                "%.3f. A self-referential map cannot be planted at all - c_i = p_i + c_sigma(i) is a linear system over Z_29, invertible only "
                "when the index permutation's cycles admit a solution - so those four families rest on the metric that the plant certifies, and "
                "the record says so instead of implying a control they do not have. **The numbers.** Every family lands in the band a uniform "
                "sequence occupies: the highest of all is the best of the 12 955 cyclic shifts at %.3f, and a maximum over thirteen thousand "
                "draws of a noise statistic is expected to sit above the mean, so even that is not a candidate. **What it excludes.** The key "
                "being the corpus itself under reversal, translation, page alignment or transposition. **What it leaves.** Word-anchored "
                "indexing, which this run measured the shape of (13 000 words, mean length %.2f) but did not decode; a derivation from the "
                "plaintext, whose certification would need a crib; and a key from outside the corpus."
                % (pl["page_reset_plant"], pl["uniform_reference"], f["cyclic_shift"]["best"]["1"]["score"],
                   f["words"]["mean_len"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="933")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in erows:
        if e["id"] == "E135":
            e["claims"] = sorted(set(e["claims"] + [CLAIM]))
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = (e["value"] + "; six structural index maps all at the uniform value (best %.3f of 12 955 cyclic shifts, plant "
                                     "certified at -2.965)" % f["cyclic_shift"]["best"]["1"]["score"])
            e["leaves"] = ["word-anchored indexing, whose word lengths are measured but whose decode was not run",
                           "a derivation from the plaintext, whose certification needs a crib",
                           "the key's provenance outside the corpus"]
            e["next"] = ("run the word-anchored decode, the only structural map left untested, and then take stock: the internal surface is "
                         "down to derivations that would need a crib to certify")
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for r in erows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("index maps: best %.3f, plant %.3f, uniform %.3f"
          % (f["cyclic_shift"]["best"]["1"]["score"], pl["page_reset_plant"], pl["uniform_reference"]))
    print("done")


if __name__ == "__main__":
    main()
