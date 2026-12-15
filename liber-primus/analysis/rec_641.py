"""Three rows that looked contradictory, reconciled as one length scale - and the map's thin family gets its first direct evidence.

E06 said the gaps are autocorrelated (+0.384). E20 found no change point, E21 found no rhythm. They are consistent if and only if the
correlation is short-ranged, and this measures that: the autocorrelation function of the gaps at lags 1 to 12, against 400 memory-one chains
at the corpus's own rate and page structure.

Result: ac(1) = +0.380, z = +3.76; only lag 1 is beyond two sigma; the function is inside one sigma by lag 2; lags 2 to 12 are all null. So the
doublet events clump with a memory of one event and then forget - which is why a change point (mean shift over long segments) and a
periodogram (sinusoids) both came back empty, and which is a different object from either.

Why it matters beyond bookkeeping: a memory-one site process produces memoryless gaps, and this is beyond that. Something makes two doublets
more likely to arrive close together than a constant-rate repair would, which is the signature of a strength that depends on the local text
rather than on a fixed probability - the first direct evidence the map has for its thinnest surviving family (autokey / plaintext-modulated).
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SEC = "2. Statistics of the corpus and what they exclude"

EXPS = [
    dict(id="EXP-721-GAP-SPECTRUM", lane="801",
         question="Does the doublet-rate drift have a period, which a change point could not see because a rhythm is not a step?",
         method="Lomb-Scargle periodogram of the 85 inter-doublet gaps against their site positions, 1500 frequencies up to a 6000-site period, "
                "compared with the maximum peak of 400 memory-one chains at q = 86/12901 cut into the corpus's own page lengths.",
         result="Corpus peak 0.0814 at a period of 4 sites against a null of 0.0830 +- 0.0154 (null max 0.1745): z = -0.10. No rhythm. The "
                "page-level doubling rates (mean 0.00665, sd 0.00559 over 55 pages) are the coarse view of the same question and add nothing "
                "beyond the per-window spread already recorded.",
         verdict="pass", artifact="analysis/lane_801_gap_spectrum.py"),
    dict(id="EXP-722-GAP-ACF", lane="802",
         question="Is the gap autocorrelation short-ranged, which would make the change point's and the periodogram's nulls consistent with it, "
                  "or long-ranged, which would put their negatives in doubt?",
         method="Autocorrelation of the 85 gaps at lags 1 to 12, against 400 memory-one chains at the corpus's own rate and page structure; "
                "reported with a per-lag z so the decay is a measurement rather than an impression.",
         result="ac(1) = +0.380 (z +3.76); lag 1 is the only lag beyond two sigma; the function is inside one sigma from lag 2 and lags 2-12 are "
                "all null. The correlation has a memory of one event. It also reproduces the December figure (+0.384) against a different null, "
                "so the number is not an artefact of the original rejection-sampler calibration.",
         verdict="pass", artifact="analysis/lane_802_gap_acf.py"),
]

CLAIMS = [
    dict(id="K-STAT-35", section=SEC, lane="801", epistemic="bounded",
         text="The doublet-rate drift is not periodic: the highest peak in the Lomb-Scargle periodogram of the 85 inter-doublet gaps is 0.0814 "
              "against a maximum-peak null of 0.0830 +- 0.0154 from 400 memory-one chains at the corpus's own rate and page lengths (z = -0.10, "
              "null maximum 0.1745). With E20's change point also null, the drift cannot be given a location or a period.",
         detail="Why bounded. The null is calibrated and the frequency range is stated, but a periodogram over 85 unevenly spaced events has "
                "little power for a slow modulation with an amplitude below the noise, and that limit is not measured here the way E20's was. "
                "What it settles: no sinusoidal component, so the drift is not a clock, a page cycle or a book-length wave. What it does not "
                "settle: everything about a non-sinusoidal slow modulation - which is now the only shape left for it, and it is why the next "
                "statistic was the autocorrelation function rather than another transform. related: EXP-721, K-STAT-34, K-STAT-36.",
         evidence=["analysis/lane_801_gap_spectrum.py", "analysis/lane_801_gap_spectrum.json", "docs/ELEPHANT-MAP.md"],
         exp="EXP-721-GAP-SPECTRUM"),

    dict(id="K-STAT-36", section=SEC, lane="802", epistemic="established",
         text="The doublets clump with a memory of exactly one event: the autocorrelation of the 85 inter-doublet gaps is +0.380 at lag 1 "
              "(z = +3.76 against 400 memory-one chains at the corpus's own rate), no other lag up to 12 is beyond two sigma, and the function is "
              "inside one sigma from lag 2. The site process is memory-one, but the event process is not memoryless - which a constant-rate "
              "repair cannot produce.",
         detail="Why established. A calibrated null of 400 chains, a per-lag z, and the same figure reproduced against a different null than the "
                "December measurement used (+0.384 against a rejection sampler, +0.380 here), so it is not a calibration artefact. It also "
                "reconciles the map's three drift rows: a memory that dies within one event is invisible to a change point and to a periodogram, "
                "which is exactly what those two found. What it settles: the residual anomaly is local clustering, not a regime, a rhythm or a "
                "slow wave, and a fixed-strength repair does not produce it. What it does not settle: the cause. A strength that depends on the "
                "local text would produce it, and so would a repair whose fire probability varies per event for any other reason; nothing here "
                "distinguishes a plaintext-modulated strength from a fluctuating one. related: EXP-722, K-STAT-34, K-STAT-35, K-STAT-21.",
         evidence=["analysis/lane_802_gap_acf.py", "analysis/lane_802_gap_acf.json", "docs/ELEPHANT-MAP.md"],
         exp="EXP-722-GAP-ACF"),
]

ROWS = [
    {"id": "E21", "date": "2026-12-15", "lane": "801", "claims": ["K-STAT-35"], "experiments": ["EXP-721-GAP-SPECTRUM"],
     "statistic": "Lomb-Scargle periodogram of the inter-doublet gaps, maximum peak",
     "value": "corpus peak 0.0814 at a period of 4 sites; null 0.0830 +- 0.0154 (max 0.1745): z = -0.10",
     "null": "400 memory-one chains at q = 86/12901 cut into the corpus's own page lengths, each taking its own maximum peak",
     "argument": "statistic",
     "excludes": ["a sinusoidal component in the drift, at any period from 4 to 6000 sites - so no clock, no page cycle, no book-length wave"],
     "leaves": "a non-sinusoidal slow modulation, which is the only shape left for the drift and the reason the next statistic was the autocorrelation function",
     "bears_on": ["V-DELETE", "V-SILENT", "autokey"],
     "next": "done in E22: the autocorrelation function, which needs no period and finds the memory where the periodogram could not"},
    {"id": "E22", "date": "2026-12-15", "lane": "802", "claims": ["K-STAT-36"], "experiments": ["EXP-722-GAP-ACF"],
     "statistic": "autocorrelation of the inter-doublet gaps at lags 1 to 12",
     "value": "ac(1) = +0.380, z = +3.76; only lag 1 beyond two sigma; inside one sigma from lag 2; lags 2-12 null",
     "null": "400 memory-one chains at the corpus's own rate and page structure, per-lag z",
     "argument": "statistic",
     "excludes": ["a constant-strength repair as the complete event model (its gaps are memoryless, and these are not)",
                  "a long-ranged correlation, which would have made E20's and E21's negatives suspect"],
     "leaves": "a strength that varies per event - the signature of the thinnest surviving family, and the first direct evidence it has",
     "bears_on": ["autokey", "V-DELETE", "V-SILENT"],
     "next": "distinguish a plaintext-modulated strength from a merely fluctuating one: if the strength follows the local text, it should track "
             "a property of the *plaintext candidate* under a fixed key, which is testable on a plant and not on the corpus"},
]


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % c["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    for nr in ROWS:
        if nr["id"] not in have:
            rows.append(nr)
    for r in rows:
        if r["id"] == "E06":
            r["next"] = ("answered in E20, E21 and E22: no boundary, no period, and a memory of one event. The drift is local clustering, "
                         "and what remains is deciding whether the strength follows the text")
            r["leaves"] = ("short gap follows short gap over one event and then forgets - measurable, calibrated, and different from a regime, a "
                           "rhythm or a slow wave")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
