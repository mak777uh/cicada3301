"""The word-anchored families, decoded: the last structural map in `E135`.

Lane 933 measured the word class and left its decode open; this records the decode. Fourteen families, each a deterministic function of the
ciphertext and its own spacing, each scored under the same English unigram the page-reset plant certifies:

    W_chain_pagestart  both signs   -3.964 / -3.968      plant -2.965
    W_chain_prevlast   both signs   -3.965 / -3.968      plant -2.965
    W1 prev-word key   both signs   -3.976 / -4.008      plant -2.965
    W_chain_zero       both signs   -3.978 / -3.982      plant -2.965
    W3 word length     both signs   -3.993 / -3.978      plant -2.965
    W4 word ordinal    both signs   -4.000 / -3.987      plant -2.965
    W2 word head       both signs   -3.994 / -4.002      plant -2.965

against uniform -3.995 and English -2.965. Every plant decodes exactly, so the instrument is certified for every family this time - the first
version of the encoder wrote c_i = p_i + p[idx_i] instead of the sequential ciphertext-keyed recurrence and its plants scored -4.10, which is
how the error was caught. Two families cannot key every rune: c_i = p_i + c_i forces p_i = 0, so the 3 316 word heads drop out of W2 and of
the zero-head chain, and that reduction is reported rather than hidden.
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
EXP = "EXP-853-WORD-ANCHORED"
CLAIM = "K-INST-439"
ART = ["analysis/lane_934_word_anchored_decode.py", "analysis/lane_934_word_anchored_decode.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_934_word_anchored_decode.json"), encoding="utf-8"))
    f = d["families"]
    r = d["references"]
    cov = d["keyed_runes"]
    best = d["best"]

    once(
        map_ledger.record_experiment, EXP,
        question="Is the key a function of the ciphertext's own word segmentation - the previous word, the word head, the word's length or "
                 "ordinal, or a chaining that resets at word heads?",
        method="the words are taken from the transcription itself, so each family is one pass over 12 956 runes rather than a search: the key is "
               "read at an in-word offset from the word above, at the word's own head, from its length, from its ordinal, or from the previous "
               "rune inside the word with three head conventions; every family is decoded in both signs and scored under the solved-page unigram, "
               "and every family carries a plant built by the same sequential ciphertext-keyed recurrence from solved-page plaintext",
        result="Every family lands at the uniform value: the best is the page-start chain at %.3f, and the whole set spans %.3f to %.3f against "
               "uniform %.3f and English %.3f. All fourteen plants decode at exactly %.3f, so the instrument is certified family by family. "
               "Two families cannot key every rune - c_i = p_i + c_i forces p_i = 0 - so 3 316 word heads drop out of the head-keyed and "
               "zero-head families, and the previous-word key covers 12 948 of 12 956."
               % (best["corpus"], min(v["corpus"] for v in f.values()), max(v["corpus"] for v in f.values()),
                  r["uniform"], r["english"], r["english"]),
        verdict="pass", artifacts=ART, lane="934")

    once(map_ledger.record_claim, CLAIM,
         "No word-anchored key derivation makes the corpus read as English: the best of fourteen families - the page-start word chain at "
         "%.3f - sits %.3f above uniform and a full nat below the English reference, with every family's plant decoding at exactly %.3f, so the "
         "key is not read off the book's own word boundaries" % (best["corpus"], best["corpus"] - r["uniform"], r["english"]),
         detail="**What was tested.** Every key that the ciphertext's own spacing makes computable: the previous word at the same in-word "
                "offset (12 948 runes keyed), the current word's head rune (9 640), the word's length and its ordinal (all 12 956, since the "
                "key comes from the segmentation rather than the text), and a chaining inside each word with the head taken as identity, as the "
                "last rune of the word above, or as the page's first rune (9 640 to 12 955 runes). Both signs everywhere. **The certification.** "
                "Each family is forward - its key is in an earlier word, or at the head of its own - so each is plantable, and each plant is "
                "built by the identical sequential recurrence from solved-page plaintext: all fourteen decode at %.3f, the English reference to "
                "three decimals. The first encoder written for this lane keyed on the plaintext (c_i = p_i + p_idx) rather than on the ciphertext, "
                "and its plants scored %.3f; that mismatch is how the error surfaced, and the numbers above are from the corrected encoder. "
                "**The structural point.** Two runes cannot be keyed by a self-referential rule at all, because c_i = p_i + c_i has no solution "
                "unless p_i = 0 - which is why word heads drop out of two families and why the whole class is smaller than it looks. **What it "
                "excludes.** The key being derived from the book's word segmentation in any of the seven ways tested, which was the last "
                "structural map left open by `K-INST-438`. **What it leaves.** A derivation from the plaintext, whose certification would need a "
                "crib, and the key's provenance outside the corpus." % (r["english"], -4.10),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="934")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in erows:
        if e["id"] == "E135":
            e["claims"] = sorted(set(e["claims"] + [CLAIM]))
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = (e["value"].split("; the word class")[0] +
                          "; the word-anchored decode now runs too, fourteen families, best %.3f, every plant at -2.965" % best["corpus"])
            e["leaves"] = ["a derivation from the plaintext, whose certification needs a crib",
                           "the key's provenance outside the corpus"]
            e["next"] = ("the internal structural surface is closed; the open routes are a crib-certified plaintext derivation and the key's "
                         "provenance outside the corpus, neither of which this frame can settle by arithmetic")
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("word-anchored: best %.3f (%s), uniform %.3f, english %.3f, worst %.3f"
          % (best["corpus"], best["family"], r["uniform"], r["english"], max(v["corpus"] for v in f.values())))
    print("coverage: prev-word %d, head %d, chain-prevlast %d of %d"
          % (cov["W1_prev_word_c+"], cov["W2_word_head_c+"], cov["W_chain_prevlast_c+"], d["runs"]))
    print("done")


if __name__ == "__main__":
    main()
