"""Four structural key families, all certified and all excluded: chaining both signs, autokey both signs.

The previous run left two families uninterpretable because their plant could not be recovered. The plant was at fault, and the fault was
ordinary: the chained ciphertext was built with a vector expression whose right-hand side read uninitialised memory beyond the seed, so the
plant was not what it claimed to be. Built sequentially, the plant recovers exactly at its true lag - -2.964 per rune against -3.963 for the
best wrong lag, a full nat of separation - and the tests are then worth reading.

    family                                  range    best value   verdict
    A  ciphertext chaining  c_i = p_i + c_{i-L}   1..300   -3.959      excluded
    B  Beaufort chaining    c_i = c_{i-L} - p_i   1..300   -3.964      excluded
    C  plaintext autokey    c_i = p_i + p_{i-L}    2..64   KL 0.499    excluded
    D  Beaufort autokey     c_i = p_{i-L} - p_i    2..64   KL 0.506    excluded

A genuine chain of English scores -2.964 on the same scale, and a genuine autokey chain shows a rotation distance near 0.03, so every one of
the four negatives has an order-of-magnitude margin rather than a hair.

Why these four and not others: they are the constructions in which the key is *derived* from the text, so they hide no entropy and would make
decryption arithmetic rather than search. That is the frame the sweep cannot reach, and it is now four families emptier.

    python analysis/lane_931_autokey.py
    python analysis/rec_758.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-850-STRUCTURAL-CHAINING"
CLAIM = "K-INST-436"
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
    a, b, pl, ak = d["chaining"]["A_cbc"], d["chaining"]["B_beaufort"], d["chaining"]["A_plant"], d["autokey"]

    once(
        map_ledger.record_experiment, EXP,
        question="Is the key derived from the text by chaining - ciphertext chaining or its Beaufort form - at any lag?",
        method="for every lag from 1 to 300 the plaintext is computed rather than searched (p_i = c_i - c_{i-L} and p_i = c_{i-L} - c_i) and "
               "scored under the English unigram, with a plant built sequentially from solved-page runes at a known lag; the autokey families "
               "are tested by the rotation distance along residue classes, which needs no language model",
        result="The plant recovers at its true lag with %.3f per rune against %.3f for the best wrong lag - a full nat - so the tests have "
               "power. A: best lag %d at %.3f against a median of %.3f. B: best lag %d at %.3f. Both are at the value a uniform sequence earns, "
               "not the %.3f a chain of English earns. Autokey: best mean rotation distance %.3f; Beaufort autokey %.3f, against 0.03 for "
               "English. All four families excluded."
               % (pl["score_at_true_L"], pl["best_other"], a["best_L"], a["best_score"], a["median_score"],
                  b["best_L"], b["best_score"], pl["score_at_true_L"], ak["best_mean_kl"], ak["beaufort_best_mean_kl"]),
        verdict="pass", artifacts=ART, lane="932")

    once(map_ledger.record_claim, CLAIM,
         "Four structural key families are excluded, each with a certified control: ciphertext chaining (best %.3f per rune over lags 1..300), "
         "Beaufort chaining (%.3f), plaintext autokey (rotation distance %.3f over lags 2..64) and Beaufort autokey (%.3f), against -2.964 and "
         "0.03 for genuine constructions - so no construction in which the key is derived from a fixed earlier position of the text describes "
         "the corpus"
         % (a["best_score"], b["best_score"], ak["best_mean_kl"], ak["beaufort_best_mean_kl"]),
         detail="**Why these families matter more than another sweep.** If the key is derived from the text, its entropy is zero and decryption "
                "is arithmetic; a sweep can never reach that, because a sweep assumes the key is drawn. Four derivations are cheap to test and "
                "none had been tested here. **The chaining tests.** For c_i = p_i + c_{i-L} the plaintext is p_i = c_i - c_{i-L}, computed for "
                "every lag, so the test costs nothing and needs no search. The plant - a chained ciphertext built sequentially from solved-page "
                "runes at lag 37 - recovers at exactly 37 with %.3f per rune against %.3f for the best wrong lag, so the instrument separates a "
                "true chain from noise by a full nat. On the corpus the best lag out of 300 reaches %.3f and the median is %.3f, which is what a "
                "uniform sequence earns; Beaufort chaining gives %.3f. **The autokey tests.** Along the residues modulo L the autokey recurrence "
                "chains, so the plaintext there is the alternating sum of the ciphertext plus one constant - a rotation of the alphabet. A chain "
                "of English therefore has to look like a rotation of English's unigram distribution, at rotation distance near 0.03, while a sum "
                "of ciphertext symbols is rotation-invariant with distance near 0.5. Over every lag from 2 to 64 the best mean distance is %.3f "
                "and no single chain among thousands falls below 0.05; the Beaufort sign is the same story at %.3f. **What the four together "
                "exclude.** Every construction of the form key at i = text at i - L, in both signs, including the book-as-its-own-key design the "
                "map kept circling. **What they do not exclude.** A derivation with a varying lag (page- or word-anchored), a derivation through "
                "the filter (a fire shifts the index, which would break a fixed-lag chain by exactly the fire count), and any key drawn from "
                "outside the corpus."
                % (pl["score_at_true_L"], pl["best_other"], a["best_score"], a["median_score"], b["best_score"],
                   ak["best_mean_kl"], ak["beaufort_best_mean_kl"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="932")

    # narrow the earlier autokey row so it points at the wider one instead of standing alone
    rows = [json.loads(l) for l in io.open(LEDGER, encoding="utf-8") if l.strip()]
    for r in rows:
        if r["id"] == "K-INST-435" and "K-INST-436" not in r.get("text", ""):
            r["text"] = r["text"] + " Extended by K-INST-436: the Beaufort sign is excluded as well (best mean rotation distance %.3f), and the " \
                                    "chaining families that were void in that run are now certified and excluded." % ak["beaufort_best_mean_kl"]
    with io.open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in erows:
        if e["id"] == "E135":
            e["claims"] = sorted(set(e["claims"] + [CLAIM]))
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = ("autokey excluded at every lag 2..64 by rotation distance (best mean KL %.3f, Beaufort %.3f, English 0.03); chaining "
                          "excluded at every lag 1..300 (best %.3f and %.3f against 0.964 for a genuine chain), plant certified at its true lag "
                          "with a full nat of separation"
                          % (ak["best_mean_kl"], ak["beaufort_best_mean_kl"], a["best_score"], b["best_score"]))
            e["leaves"] = ["a derivation with a varying lag: page-anchored, word-anchored, or shifted by the fire count",
                           "a derivation through the filter, where a fire moves the index by one",
                           "the key's provenance outside the corpus"]
            e["next"] = ("test the varying-lag derivations next: the filter's fire count is known in aggregate (374 +- 20) and a fire-shifted "
                         "chain is the one form of self-key the drift does not kill")
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for r in erows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("A %.3f B %.3f | autokey %.3f beaufort %.3f | plant %.3f vs %.3f"
          % (a["best_score"], b["best_score"], ak["best_mean_kl"], ak["beaufort_best_mean_kl"],
             pl["score_at_true_L"], pl["best_other"]))
    print("done")


if __name__ == "__main__":
    main()
