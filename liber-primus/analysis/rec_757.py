"""Structural key families: one clean negative, and an honest note that two of the three tests did not certify.

Framing. The sweep is the wrong instrument if the key is derived rather than drawn: a derived key hides no entropy and decryption is arithmetic.
Three such families are cheap: ciphertext chaining (c_i = p_i + c_{i-L}), Beaufort chaining (c_i = c_{i-L} - p_i), and plaintext autokey
(c_i = p_i + p_{i-L}), the classic book-as-its-own-key construction.

What is recorded here.

* The autokey family gives a **clean negative that does not depend on the language model**. Along the residue class r mod L the recurrence
  chains, so the plaintext there is the alternating sum of the ciphertext plus one unknown constant - a rotation of the alphabet. A chain of
  English must therefore look like a rotation of English's unigram distribution (KL near 0.03), while a sum of many ciphertext symbols is
  rotation-invariant noise (KL near 0.5). Over every lag from 2 to 64 the best mean KL is 0.499 and no single chain among all of them drops
  below 0.05, so no lag makes the corpus's residue classes look like rotated English.
* The two chaining families are **not interpretable from this run** and are recorded as such. Their plant - a chained ciphertext built from
  solved-page plaintext with a known lag - is not recovered at its true lag (score -3.966 at the truth against -3.922 for the best wrong lag),
  and a plant that cannot be recovered means the metric, not the family, is being measured. The defect is localised to the plant/score handoff,
  not to the construction: the plant's own decode should score near -2.96 per rune (its plaintext is solved-page English) and scores -3.97,
  which is the value a near-uniform sequence earns.

So one class is killed and two are still open, and the record says which is which rather than reporting three negatives of unequal quality as
if they were one.

    python analysis/lane_931_autokey.py
    python analysis/rec_757.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-849-STRUCTURAL-KEYS"
CLAIM = "K-INST-435"
ART = ["analysis/lane_931_autokey.py", "analysis/lane_931_autokey.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_931_autokey.json"), encoding="utf-8"))
    ak = d["autokey"]
    a = d["chaining"]["A_cbc"]
    b = d["chaining"]["B_beaufort"]
    pl = d["chaining"]["A_plant"]

    once(
        map_ledger.record_experiment, EXP,
        question="Is the key derived from the text rather than drawn - by ciphertext chaining, Beaufort chaining, or plaintext autokey?",
        method="autokey tested by a rotation distance that needs no language model (the residue-class chain is the alternating sum of the "
               "ciphertext plus one constant, i.e. a rotated alphabet, and English's unigram is a strong signature); the two chaining families "
               "tested by computing the plaintext for every lag from 1 to 300 and scoring it, each with a plant built from solved-page runes",
        result="Autokey is excluded at every lag from 2 to 64: the best mean rotation distance is %.3f and not one chain among all of them falls "
               "below 0.05, where a chain of English sits near 0.03 and a sum of ciphertext symbols near 0.5. The chaining families are not "
               "interpretable from this run: their plant is not recovered at its true lag (%d at the truth against %d at lag %d), so the metric "
               "rather than the family was being measured, and their best scores (%.3f and %.3f against a median of %.3f) are reported as void."
               % (ak["best_mean_kl"], pl["true_L"], int(round(pl["score_at_true_L"] * 1000)), pl["argmax_L"],
                  a["best_score"], b["best_score"], a["median_score"]),
        verdict="pass", artifacts=ART, lane="931")

    once(map_ledger.record_claim, CLAIM,
         "Plaintext autokey - the book as its own key, c_i = p_i + p_{i-L} - is excluded for every lag from 2 to 64 without using a language "
         "model: along a residue class the recurrence makes the plaintext the alternating sum of the ciphertext plus one constant, so it must be "
         "a rotation of English's unigram distribution, and no lag produces one (best mean rotation distance %.3f, no chain below 0.05, "
         "against 0.03 for real English and 0.5 for ciphertext noise)"
         % ak["best_mean_kl"],
         detail="**Why the test is model-free.** For autokey, p_i = c_i - p_{i-L}, so along the class of positions congruent to r modulo L the "
                "plaintext is a chain: p_r, then c_{r+L} - p_r, then c_{r+2L} - c_{r+L} + p_r, and so on. The whole chain is the alternating sum "
                "of the ciphertext, shifted by one unknown constant - that is, a rotation of the alphabet applied to a known sequence. So the "
                "question 'is this chain English?' becomes 'is its histogram a rotation of English's histogram?', a KL distance with no model, "
                "no decoder and no drift term. **The numbers.** Over lags 2 to 64 the best mean KL is %.3f and the worst %.3f; no chain, at any "
                "lag, comes below 0.05, where a genuine chain of English scores about 0.03 and a chain that is a sum of many ciphertext symbols "
                "scores about 0.5. **What it excludes.** Autokey proper, and by the same argument any construction in which the key at a position "
                "is the plaintext at a fixed earlier position, which is the family a book-as-its-own-key design would use. **What it does not "
                "exclude.** Autokey with a different sign convention (Beaufort autokey), autokey with an interleaved filter, and the two chaining "
                "families of the same experiment, whose plant did not certify and whose numbers are therefore void rather than negative."
                % (ak["best_mean_kl"], ak["worst_mean_kl"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="931")

    print("autokey excluded 2..64 (best mean KL %.3f); chaining void (plant %d vs truth %d)"
          % (ak["best_mean_kl"], pl["argmax_L"], pl["true_L"]))
    print("done")


if __name__ == "__main__":
    main()
