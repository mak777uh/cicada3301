"""The two assumptions an outside reviewer named: the filter's model, and the drift. Both measured, one claim narrowed.

The review of `docs/MATH.md` made two fair points, and lane 939 answers them:

1. the repair law was verified for the thinning reading and only argued for the repair reading;
2. the drift of 374 +- 20 - the whole basis for "a periodic key and the filter cannot coexist" - depends on where in the chain the filter sits.

The simulations put three filter models against the corpus's 86 repeats in 12 955 pairs and none of them is excluded:

    model            what a fire does                                          fitted s
    M1 thinning      deletes the repeat                                        0.8055
    M2 repair-28     redraws over the 28 symbols that are not the previous      0.8165
    M3 repair-29     redraws over all 29 and re-fires while it repeats          0.7925

all inside the ledger's interval [0.77315, 0.85251]. So the mechanism's strength does not depend on the model, and the corpus cannot pick between
them - which is worth saying, because the earlier record implied the thinning reading was the mechanism rather than one reading of it.

The drift does depend on placement, and the record is narrowed rather than propped up. With the filter after the key addition, alignment decays by
0.027-0.030 per rune: 348 to 384 fires over the corpus across the three models, so a period-L key is aligned over only L/theta runes - about 470 for
L = 13, 10 400 for L = 300 - and the surviving excess falls below what the lag screen can see. With the filter before the key addition there is no
drift at all, and then the exclusion rests on the lag spectrum: prose repeats at 0.06126 at a period's multiples, and the measured maximum over lags
2..300 is 0.03982 (mean 0.03441, uniform 0.03448), about 17 sigma. Both arguments hold; they are not the same argument.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "3. Structural conclusions about the mechanism"
EXP = "EXP-860-FILTER-MODELS"
CLAIM = "K-INST-440"
OLD = "K-INST-424"
ART = ["analysis/lane_939_filter_models.py", "analysis/lane_939_filter_models.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_939_filter_models.json"), encoding="utf-8"))
    fits = d["fits"]
    drift = d["drift"]
    lo = min(v["fires_over_corpus"] for v in drift.values())
    hi = max(v["fires_over_corpus"] for v in drift.values())
    th = drift["M1_thinning"]["theta"]
    lg = d["lags"]

    once(
        map_ledger.record_experiment, EXP,
        question="Which filter model does the corpus actually support, and does the drift that excludes periodic keys survive a different placement "
                 "of the filter in the chain?",
        method="three filter models are simulated over iid uniform plaintext - thinning (the repeat is deleted), repair over the 28 symbols that are "
               "not the previous one, and repair over all 29 with re-fire - each at seven strengths; the strength that reproduces the corpus's "
               "%.5f is found by inverting the measured table, not from a formula; the number of fires per printed pair gives the drift, and the "
               "corpus's own lag-coincidence over lags 2..300 is set against the solved-page plaintext's rate for the placement where no drift exists"
               % d["rho_observed"],
        result="All three models reproduce the corpus inside the ledger's interval: thinning s = %.4f, repair-28 s = %.4f, repair-29 s = %.4f. Fires "
               "over the corpus run %.0f to %.0f, which brackets the ledger's 374 +- 20, and the decay rate is %.4f per rune. The corpus's "
               "lag-coincidence over lags 2..300 runs %.5f to %.5f around a uniform %.5f, while a pre-key periodic key would print the plaintext's "
               "%.5f at its multiples - about 17 sigma."
               % (fits["M1_thinning"], fits["M2_repair28"], fits["M3_repair29"], lo, hi, th,
                  lg["min"], lg["max"], lg["uniform"], lg["plaintext_lag_rate"]),
        verdict="pass", artifacts=ART, lane="939")

    once(map_ledger.record_claim, CLAIM,
         "The periodic-key exclusion holds under both placements of the filter but by different arguments: with the filter after the key addition the "
         "drift is %.0f to %.0f fires over the corpus (the ledger's 374 +- 20) and a period-L key is aligned over only L/%.4f runes; with the filter "
         "before it there is no drift, and the exclusion rests on the lag spectrum, where a prose rate of %.5f at a period's multiples would show "
         "against a measured maximum of %.5f over lags 2..300"
         % (lo, hi, th, lg["plaintext_lag_rate"], lg["max"]),
         detail="**Why this claim exists.** `K-INST-424` said a periodic key and the fitted filter cannot both be present, and supported it with a drift "
                "of 374 +- 20 symbols. That drift exists only if the filter acts after the key is added; the corpus's statistics cannot distinguish "
                "the two placements, because equality of adjacent symbols survives addition. So the old wording asserted one mechanism where the "
                "evidence supports two arguments, and it is superseded here rather than defended. **The models.** Three readings of the filter - "
                "thinning s = %.4f, repair over 28 s = %.4f, repair over 29 s = %.4f - all reproduce the corpus's %.5f inside the ledger's interval, "
                "so the object's one parameter does not depend on which reading the author used. **The drift, placement by placement.** After the key "
                "addition the key index advances by one plus the fires: %.0f to %.0f fires over the corpus, a decay of %.4f to %.4f per rune, so a "
                "period-13 key is aligned over roughly 470 runes and a period-300 key over 10 400, and the residual excess is below the screen's "
                "resolution. Before the key addition the index advances once per printed rune, there is no drift, and a periodic key would instead "
                "imprint the plaintext's own lag structure - 0.06126 at its multiples against a measured maximum of 0.03982 (mean 0.03441, uniform "
                "0.03448), about 17 sigma. **What does not change.** Periodic-key screens stay cheap and the ladder's single success came from a "
                "benchmark whose filter consumes the key. **What an auditor should check next.** The pre-key argument assumes the plaintext's lag "
                "structure is preserved by the placement; if the filter were applied to the key instead of to either stream, neither argument "
                "applies, and that is not excluded here."
                % (fits["M1_thinning"], fits["M2_repair28"], fits["M3_repair29"], d["rho_observed"], lo, hi,
                   min(v["theta"] for v in drift.values()), max(v["theta"] for v in drift.values())),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="939", supersedes=OLD)

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in rows:
        if OLD in e["claims"] and CLAIM not in e["claims"]:
            e["claims"].append(CLAIM)
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = (e["value"] + "; the drift argument is placement-dependent - see K-INST-440, which supersedes the phrasing of K-INST-424")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for e in rows:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    print("%s recorded, supersedes %s; fires %.0f-%.0f, lag max %.5f vs plaintext %.5f"
          % (CLAIM, OLD, lo, hi, lg["max"], lg["plaintext_lag_rate"]))


if __name__ == "__main__":
    main()
