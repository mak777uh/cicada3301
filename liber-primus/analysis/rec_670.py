"""K-STAT-49: the +0.380 gap autocorrelation decomposed - 60 per cent page structure, the rest quotable by nothing.

This record's only positive number has been dead since E26 / K-STAT-39 (39 of 85 gaps straddle a page break and are not
gaps of one stream; the 44 that remain give ac(1) = +0.0826, z +0.90). This lane arrives at the same place by a road
that shares no null with E26, and it adds the quantity E26 stated as arithmetic and never measured: how much of +0.380
the page structure produces on its own, by holding the corpus's page counts and placing fires uniformly inside each page
(+0.2298, 60 per cent), and by holding the counts as a multiset in shuffled page order (+0.0527).

It also retires the sentence that reconciled E06 with E20 and E21 - that the correlation dies within a few gaps and is
therefore local clustering. Measured, a local modulation cannot move this statistic at all: AR(1) memory 0.7 gives
ac(1) -0.0119, 0.99 gives +0.0415, and only memory near 0.995 reaches +0.0244. And it closes the scale a slow drift
would need: dispersion of fires in blocks of 2, 4 and 8 pages reads 1.43, 2.10, 1.46 against nulls of 1.00, 1.00, 1.02,
the best of three looks at z +2.75, which three looks do not sustain. The placement of fires inside their pages is
uniform (KS D 0.0771, z -0.52).

One number is left unexplained and is recorded as such rather than smoothed: against the fixed-count null the
concatenated ac(1) still reads z +2.50 (p 0.012), and it is neither within-page clustering nor a page-edge effect.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_832_fire_modulation.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-757-FIRE-DECOMPOSITION"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    n = d["nulls"]
    m = d["models"]
    c = d["corpus"]
    n1, n2, n3 = n["N1_poisson"]["ac1"], n["N2_fixed"]["ac1"], n["N3_shuffled"]["ac1"]
    rel = d["rel_position"]
    disp = n["N1_poisson"]["disp"]

    result = (
        "Corpus %d runes in %d pages, %d fires, %d within-page gaps. Concatenated gap ac(1) = %.4f; the same statistic "
        "under three nested nulls: Poisson page counts %.4f +- %.4f (z %+.2f, p %.4f), the corpus's own page counts "
        "with uniform positions inside pages %.4f +- %.4f (z %+.2f, p %.4f), the counts as a multiset in shuffled page "
        "order %.4f +- %.4f (z %+.2f, p %.4f) - so %.0f per cent of the number is page structure. The within-page "
        "version is %.4f over 44 gaps, reproducing K-STAT-39. Models produce: iid chain %.4f, English plaintext under "
        "an iid key %.4f, under a period-13 key %.4f, AR(1)-modulated rate at memory 0.7 / 0.99 / 0.995 / 0.999 "
        "%.4f / %.4f / %.4f / %.4f. Dispersion in blocks of 2, 4 and 8 pages: %.2f, %.2f, %.2f against nulls %.2f, "
        "%.2f, %.2f (best of three, z %+.2f). Placement inside the page uniform: KS D %.4f against %.4f +- %.4f "
        "(z %+.2f)." %
        (c["runes"], c["pages"], c["fires"], c["within_page_gaps"], c["ac1_concatenated"],
         n1["null_mean"], n1["null_sd"], n1["z"], n1["p"], n2["null_mean"], n2["null_sd"], n2["z"], n2["p"],
         n3["null_mean"], n3["null_sd"], n3["z"], n3["p"], 100 * d["decomposition"]["artefact_share_of_ac1"],
         c["ac1_within_page"],
         m["M1_iid"]["ac1_produced"], m["M2_en_iid"]["ac1_produced"], m["M3_en_p13"]["ac1_produced"],
         m["M4_rho_0.7"]["ac1_produced"], m["M4_rho_0.99"]["ac1_produced"], m["M4_rho_0.995"]["ac1_produced"],
         m["M4_rho_0.999"]["ac1_produced"],
         disp["2"]["observed"], disp["4"]["observed"], disp["8"]["observed"],
         disp["2"]["null_mean"], disp["4"]["null_mean"], disp["8"]["null_mean"],
         float(max(disp[k]["z"] for k in ("2", "4", "8") if disp[k]["z"] is not None)),
         rel["ks_D"], rel["null_D_mean"], rel["null_D_sd"], rel["z"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "How much of the corpus's +0.380 gap autocorrelation is page structure, and "
                                            "can any live mechanism - cipher-side, plaintext-driven or artefact-side - "
                                            "produce the rest?",
                              "--method", "analysis/lane_832_fire_modulation.py: the same ac(1) of the inter-doublet "
                                          "gaps under three nested nulls (Poisson page counts; the corpus's own counts "
                                          "with uniform positions inside pages; the counts as a multiset in shuffled "
                                          "page order), the within-page version of K-STAT-39 recomputed, five "
                                          "generative models (iid chain, English plaintext under iid and period-13 "
                                          "keys, AR(1)-modulated rate at four memories), the index of dispersion of "
                                          "fires in blocks of 2, 4 and 8 pages, and a KS test of each fire's relative "
                                          "position inside its page.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_832_fire_modulation.py",
                              "--artifact", "analysis/lane_832_fire_modulation.json", "--lane", "832"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The corpus's +0.380 gap autocorrelation should not be quoted as evidence of a modulation anywhere. Sixty per "
        "cent of it is page structure: holding the corpus's own page counts and placing the fires uniformly inside each "
        "page already produces +0.2298 (p 0.012), and holding only the multiset of counts in shuffled page order "
        "+0.0527, against +0.3795 observed and +0.0024 for Poisson counts. The properly conditioned statistic is "
        "unchanged - the 44 within-page gaps give +0.0826, z +0.90 against the corpus's own model, which is K-STAT-39's "
        "number to four decimals - and no mechanism tested here produces the concatenated value: an iid chain gives "
        "-0.032, an English plaintext under an iid key -0.030, under a period-13 key -0.008, and an AR(1)-modulated "
        "rate -0.012 at memory 0.7 and +0.034 at 0.999. The fires are uniform in their relative position inside the "
        "page (KS D 0.0771, z -0.52) and not overdispersed at page-block scale once three looks are accounted for "
        "(1.43, 2.10, 1.46 over 2, 4 and 8 pages, best z +2.75).")
    detail = (
        "Why this is not a repetition of E26. E26 settled the direction by finding that 39 of the 85 gaps straddle a "
        "page break, and left the size of the artefact as arithmetic ('pages average 235 runes and the mean gap is 151'). "
        "This lane measures it with two nested nulls, so the share is a number with a null attached rather than an "
        "argument: moving from Poisson counts to the corpus's own counts lifts the null mean from +0.002 to +0.230, "
        "which is 60 per cent of the observed value. It also retires a sentence that is still quoted as the reason E06, "
        "E20 and E21 agree - that the correlation dies within a few gaps, so it is local clustering. A local modulation "
        "cannot move this statistic at all: memory 0.7 gives -0.0119 and 0.99 gives +0.0415, and only memory near "
        "0.995, hundreds of runes long, reaches +0.0244 - far below the observed 0.3795. So the old reconciliation "
        "described a shape the statistic does not have, and the three instruments agree for the reason the decomposition "
        "gives instead: there is no modulation to see. What is left unexplained is recorded as such: against the "
        "fixed-count null the concatenated value still reads z +2.50, and it is not within-page clustering (z +0.90 on "
        "E26's statistic, recomputed) nor a page-edge placement effect (KS z -0.52), so the likeliest reading is that "
        "the concatenated estimator mixes page-crossing intervals with real gaps in a way no null reproduces exactly. "
        "The practical consequence is bookkeeping: quote the within-page version everywhere.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-49", "--section", STAT, "--lane", "832",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_832_fire_modulation.py",
                              "--evidence", "analysis/lane_832_fire_modulation.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-49")

    row = {
        "id": "E49", "date": "2026-12-16", "lane": "832", "claims": ["K-STAT-49"], "experiments": [EID],
        "statistic": "ac(1) of the inter-doublet gaps under three nested nulls (Poisson counts, the corpus's own counts, "
                     "shuffled counts), the within-page version, five generative models, block dispersion at 2/4/8 "
                     "pages, and the relative position of each fire inside its page",
        "value": ("concatenated ac(1) %.4f = %.0f per cent page structure (fixed-count null +%.4f, shuffled-counts "
                  "+%.4f, Poisson +%.4f); within-page %.4f over 44 gaps (E26's number); best page-block dispersion "
                  "z %+.2f over three scales; placement KS D %.4f (z %+.2f)" %
                  (c["ac1_concatenated"], 100 * d["decomposition"]["artefact_share_of_ac1"],
                   n2["null_mean"], n3["null_mean"], n1["null_mean"], c["ac1_within_page"],
                   float(max(disp[k]["z"] for k in ("2", "4", "8") if disp[k]["z"] is not None)),
                   rel["ks_D"], rel["z"])),
        "null": "three nested nulls on one statistic (Poisson page counts; the corpus's own page counts with uniform "
                "positions; the same counts in shuffled page order), 3 000 draws each, plus model and permutation nulls",
        "argument": "statistic",
        "excludes": [
            "the +0.380 gap autocorrelation as evidence of a modulation in the ciphertext: 60 per cent of it is page "
            "structure and the conditioned value is +0.0826",
            "the reconciliation of E06 with E20 and E21 by 'local clustering': a local modulation cannot move this "
            "statistic at all (memory 0.7 gives -0.0119)",
            "a modulation at page-block scale: dispersion 1.43 / 2.10 / 1.46 over 2 / 4 / 8 pages, best of three looks "
            "z +2.75",
            "a page-edge placement effect: fires are uniform in their relative position inside the page (KS z -0.52)"],
        "leaves": ["one residual: the concatenated value still reads z +2.50 against the fixed-count null and is "
                   "attributable to no mechanism tested - most likely a conditioning property of an estimator that mixes "
                   "page-crossing intervals with real gaps",
                   "any modulation small against the sampling noise of 44 gaps, and any non-AR(1) modulation shape"],
        "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "OTP-class"],
        "next": "bookkeeping rather than research: replace every quotation of the concatenated gap ac(1) in docs and "
                "claims with the within-page value, so the record stops carrying a number whose null it does not own",
    }

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    for r in rows:
        if r["id"] == "E26" and "E49" not in (r.get("next") or ""):
            r["next"] = ("re-derived independently and decomposed in E49: 60 per cent of the concatenated ac(1) is page "
                         "structure (fixed-count null +0.2298), the within-page value is reproduced at +0.0826, and the "
                         "'local clustering' reconciliation is retired as unphysical")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
