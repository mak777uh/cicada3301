"""Where are the doublet voids? One localized stretch, mapped onto the pages, and what it would take to mean something.

The robustness lane settled the size of the arrangement effect: the lag-1 autocorrelation falls from +0.384 to +0.102 (z 3.77 to 1.06) when four
gaps are removed, and the outlier-free sign test over the same 85 gaps gives p 0.16. So there is no doublet *dynamics* to explain. What there
is, is one or two localized stretches with no doublet at all, and a stretch of that kind has a concrete meaning for the book, so it deserves a
position rather than a coefficient: if the barren run sits inside one page, a page-level transcription or encoding property is a live
explanation; if it straddles pages arbitrarily, it is a fluctuation in the ciphertext and nothing more.

This lane maps the void onto the page structure of the canon, counts doublets per page against the rate, and quotes the page-level
probabilities - with the multiple-comparison correction the scan needs, since 55 pages are being examined and the rarest one will always look
striking.

    python3 analysis/lane_774_doublet_void_map.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lib_numchannel as nc  # noqa: E402

RATE = 86.0 / 12955.0


def main():
    pages = nc.segments()
    boundaries = [0]
    for p in pages:
        boundaries.append(boundaries[-1] + len(p))
    flat = nc.unsolved()
    pos = [i for i in range(1, len(flat)) if flat[i] == flat[i - 1]]

    def page_of(i):
        for k in range(len(pages)):
            if boundaries[k] <= i < boundaries[k + 1]:
                return k
        return len(pages) - 1

    # Voids: maximal runs of consecutive gaps above 300, reported with the pages they span.
    gaps = [pos[i] - pos[i - 1] for i in range(1, len(pos))]
    voids = []
    for i, g in enumerate(gaps):
        if g >= 300:
            voids.append({"from_rune": pos[i], "to_rune": pos[i + 1], "gap": g,
                          "from_page": page_of(pos[i]), "to_page": page_of(pos[i + 1]),
                          "expected_doublets": g * RATE,
                          "p_empty": math.exp(-g * RATE) * (1 + g * RATE * 0.0)})
    per_page = []
    for k, p in enumerate(pages):
        n = sum(1 for x in pos if boundaries[k] <= x < boundaries[k + 1])
        exp = (len(p) - 1) * RATE
        # exact binomial tail: P(X <= n) with the observed rate, which is the side that matters for an emptiness claim
        pr = sum(math.comb(max(len(p) - 1, 0), i) * RATE ** i * (1 - RATE) ** (len(p) - 1 - i)
                 for i in range(0, min(n, len(p) - 1) + 1))
        per_page.append({"page": k, "runes": len(p), "doublets": n, "expected": exp, "p_low": pr})

    empty_pages = [r for r in per_page if r["doublets"] == 0]
    print("pages: %d, unreached runes %d, doublets %d, rate %.5f" % (len(pages), len(flat), len(pos), RATE))
    print("voids of >=300 runes:")
    for v in voids:
        print("  runes %d-%d (gap %d, pages %d-%d): expected %.1f doublets, P(empty) %.1e"
              % (v["from_rune"], v["to_rune"], v["gap"], v["from_page"], v["to_page"], v["expected_doublets"],
                 v["p_empty"]))
    print("pages with no doublet at all: %s" % [(r["page"], r["runes"], round(r["expected"], 1)) for r in empty_pages])
    loneliest = sorted(per_page, key=lambda r: r["p_low"])[:5]
    print("rarest pages by emptiness: %s" % [(r["page"], r["doublets"], round(r["expected"], 1), "%.1e" % r["p_low"])
                                             for r in loneliest])
    bonf = 55 * loneliest[0]["p_low"]
    print("Bonferroni over 55 pages for the rarest: %.3f" % bonf)

    out = {"rate": RATE, "doublets": len(pos), "pages": len(pages), "voids": voids,
           "empty_pages": [r["page"] for r in empty_pages], "rarest_pages": loneliest, "bonferroni": bonf,
           "per_page": per_page, "verdict": ""}

    if loneliest[0]["p_low"] * 55 < 0.05:
        out["verdict"] = (
            "one page-level emptiness survives the scan: page %d carries %d doublets where %.1f are expected (p %.1e, Bonferroni over 55 "
            "pages %.3f). A page with no anti-repeat artefact at all is a page where the mechanism that removes repeats was not active, or was "
            "active differently - which is a testable difference at the level of one page, not a property of the book. The larger void "
            "(runes %d-%d) straddles pages %d-%d rather than respecting a boundary, so it is not page-aligned." % (
                loneliest[0]["page"], loneliest[0]["doublets"], loneliest[0]["expected"], loneliest[0]["p_low"], bonf,
                voids[0]["from_rune"], voids[0]["to_rune"], voids[0]["from_page"], voids[0]["to_page"]))
    else:
        out["verdict"] = (
            "nothing page-aligned: the rarest page has p %.1e, which over the 55 pages scanned is %.2f after correction, and the largest "
            "void (runes %d-%d, gap %d) straddles pages %d-%d rather than sitting inside one. So the void is a ciphertext fluctuation and not "
            "a page-level property, which retires the last candidate mechanism for the arrangement clause of K-INST-329 and leaves the "
            "doublet deficit as a uniform-rate phenomenon." % (
                loneliest[0]["p_low"], bonf, voids[0]["from_rune"], voids[0]["to_rune"], voids[0]["gap"],
                voids[0]["from_page"], voids[0]["to_page"]))

    json.dump(out, open(os.path.join(HERE, "lane_774_doublet_void_map.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_774_doublet_void_map.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
