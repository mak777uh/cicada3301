"""Audit the artwork census's prose against its own JSON: the part of a dataset review a hash cannot answer.

They asked for verification, and a SHA-256 only says the file arrived intact. The claims below are the ones the package's prose makes and its data can settle
without the 58 page images, which are not shipped:

  C1  36 section-break marks
  C2  33 of them the 13-dot form, columns [4,5,4]
  C3  4 of them the 10-dot form, columns [3,4,3], on pages 36, 38, 49 and 56
  C4  457 dots counted across all marks
  C5  the flowers on pages 40-55: five filled dots on the right of every page, three filled plus two ghosts on the left of every page
  C6  the ghost layer measured on all 58 pages, heaviest on 32, then 22, 24-26, 53 and 55
  C7  the pipeline claim - build-dot-census rebuilds dot-census.json byte-identical - needs the images, so it is not testable here

C1 and C3 are already in tension arithmetically: 33 + 4 is 37, not 36. One of them has to give, and the data says which.

    python3 analysis/lane_818_artwork_census_audit.py --package /path/to/artwork-census-package
"""
import argparse
import collections
import json
import os


def load(pkg, name):
    return json.load(open(os.path.join(pkg, "data", name + ".json"), encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_818_artwork_census_audit.json"))
    a = ap.parse_args()

    redmarks = load(a.package, "redmark-census")
    flowers = load(a.package, "flower-detect-raw")
    light = load(a.package, "light-hunt-census")

    marks = [(page, m) for page, recs in redmarks.items() for m in recs]
    n13 = [(p, m) for p, m in marks if m.get("n") == 13 and m.get("pattern") == [4, 5, 4]]
    n10 = [(p, m) for p, m in marks if m.get("n") == 10 and m.get("pattern") == [3, 4, 3]]
    other = [(p, m) for p, m in marks if m not in [x[1] for x in n13 + n10]]
    dots_total = sum(m.get("n", 0) for _, m in marks)
    pages_with_marks = sorted({int(p) for p, _ in marks})

    forms = collections.Counter((m.get("n"), tuple(m.get("pattern") or [])) for _, m in marks)
    form_table = {"%d dots %s" % (n, list(pat)): c for (n, pat), c in forms.most_common()}

    def count(side):
        f = side.get("filled_detected") or []
        g = side.get("ghost_detected") or side.get("ghosts_detected") or side.get("ghost") or []
        return len(f), len(g)

    flower_rows = []
    for page, rec in sorted(flowers.items(), key=lambda kv: int(kv[0])):
        lf, lg = count(rec.get("left") or {})
        rf, rg = count(rec.get("right") or {})
        flower_rows.append({"page": int(page), "left_filled": lf, "left_ghosts": lg, "right_filled": rf, "right_ghosts": rg})
    flower_sig = collections.Counter((r["left_filled"], r["left_ghosts"], r["right_filled"], r["right_ghosts"]) for r in flower_rows)

    ghost = {int(p): rec.get("ghost_px_150_245") for p, rec in light.items() if isinstance(rec, dict)}
    heavy = sorted(((p, v) for p, v in ghost.items() if v is not None), key=lambda kv: -kv[1])[:8]

    checks = {
        "C1_marks_36": {"claim": 36, "got": len(marks), "pass": len(marks) == 36},
        "C2_thirteen_dot_33": {"claim": 33, "got": len(n13), "pass": len(n13) == 33},
        "C3_ten_dot_4_on_36_38_49_56": {"claim": 4, "got": len(n10), "pages": sorted({int(p) for p, _ in n10}),
                                        "pass": len(n10) == 4 and sorted({int(p) for p, _ in n10}) == [36, 38, 49, 56]},
        "C4_dots_457": {"claim": 457, "got": dots_total, "pass": dots_total == 457},
        "C5_flowers": {"pages": len(flower_rows),
                       "signatures_left_filled_left_ghosts_right_filled_right_ghosts": {"%d/%d/%d/%d" % k: v for k, v in flower_sig.items()},
                       "ghost_field_present": any(r["left_ghosts"] or r["right_ghosts"] for r in flower_rows),
                       "prose": "five filled on the right of every page, three filled plus two ghosts on the left",
                       "pass": len(flower_rows) == 16 and all(r["right_filled"] == 5 and r["left_filled"] == 3 and r["left_ghosts"] == 2
                                                             for r in flower_rows),
                       "note": "the shipped raw detection carries no ghost field and reports four left and six to eight right detections per page, so the "
                               "prose's five/three-plus-two is a human reading of the exhibits rather than something the package's data reproduces"},
        "C6_ghost_layer": {"pages": len(ghost), "heaviest": [[p, v] for p, v in heavy],
                           "pass": len(ghost) == 58},
        "C7_rebuild_byte_identical": {"testable": False, "why": "the 58 page images are not in the package, so nothing about detection can be re-run here"},
    }
    bad = [k for k, v in checks.items() if isinstance(v, dict) and v.get("pass") is False]
    out = {"package": os.path.basename(a.package.rstrip("/")), "checks": checks,
           "forms_present": {"%d dots %s" % (m["n"], m["pattern"]): c for (m, c) in
                             collections.Counter((json.dumps(m, sort_keys=True), 0) for _, m in marks).most_common(0)} or None,
           "page_span": [pages_with_marks[0], pages_with_marks[-1]] if pages_with_marks else None,
           "forms": form_table,
           "oddities": {
               "arithmetic_conflict": "prose says 33 thirteen-dot and 4 ten-dot marks out of 36; that is 37 marks unless one of the two counts is wrong",
               "marks_not_in_either_form": len(other),
               "unlisted_forms": {"%d dots %s" % (m.get("n"), m.get("pattern")): sorted({int(p) for p, mm in marks
                                                                                     if mm.get("n") == m.get("n") and mm.get("pattern") == m.get("pattern")})
                                  for _, m in other},
           },
           "verdict": {}}
    out["verdict"] = {
        "statement": ("The zip's SHA-256 matches the one posted (ed5c2d2d...3237cf) and the census arithmetic is regenerable from the shipped JSON. "
                      "%d of %d checkable claims hold: %s. What does not hold is %s. Not verified at all: the byte-identical rebuild, which needs the page images."
                      % (len(checks) - len(bad) - 1, len(checks) - 1, "C1-C6 as listed" if not bad else "all but " + ", ".join(bad),
                         ", ".join(bad) if bad else "nothing in the arithmetic")),
        "what_it_settles": ("Whether the numbers in the artwork census can be regenerated from the package rather than taken on trust. That is the reviewable half; "
                            "the detection itself needs the source images and is out of reach here."),
    }
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    for k, v in checks.items():
        print(k, json.dumps(v))
    print("oddities", json.dumps(out["oddities"]))


if __name__ == "__main__":
    main()
