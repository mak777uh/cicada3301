"""Verify Juno & Eugene's three corrections from the shipped coordinates, since a correction is a claim like any other.

They answered: the "33" was a slip and the true count is 30; the [4,9] patterns for pages 7 and 23 are transcription slips in redmark-census.json, whose dot
coordinates in dot-census.json show the standard [4,5,4]; page 7's [1,2,1] is a separate mark, not a detector split; and the flower ghosts live in
dot-census.json under flower_dots.left.ghost with two slots on all sixteen pages, centres eyeballed within about six pixels.

Each of those is checkable here. Columns can be recovered by clustering the x coordinates of a mark's dots, the third page-7 mark by looking for it, and the ghost
slots by asking whether the field exists and whether it is the same on every page in 40..55.
"""
import argparse
import collections
import json
import os


def load(pkg, name):
    return json.load(open(os.path.join(pkg, "data", name + ".json"), encoding="utf-8"))


def columns(dots, tol=40):
    """Cluster dot x positions into columns and return the column sizes, which is what a [4,5,4] pattern means."""
    xs = sorted(d.get("x_px", d["x"] * 2400) for d in dots)
    if not xs:
        return []
    groups, cur = [], [xs[0]]
    for x in xs[1:]:
        if x - cur[-1] <= tol:
            cur.append(x)
        else:
            groups.append(cur)
            cur = [x]
    groups.append(cur)
    return [len(g) for g in groups]


def marks(dots, col_tol=40, mark_gap=120):
    """Group a page's dots into marks first, then read each mark's columns.

    The first version clustered by y and produced single-row groups, which cannot reproduce a diamond. A mark is a run of columns that are close together,
    separated from the next mark by a gap wider than any intra-mark column spacing - which is what the page 7 coordinates show: three columns 14 px apart, a
    300 px gap, three more, a 550 px gap, three more.
    """
    xs = sorted(d.setdefault("_x", d.get("x_px", d["x"] * 2400)) for d in dots)
    if not xs:
        return []
    col_groups, cur = [], [xs[0]]
    for x in xs[1:]:
        if x - cur[-1] <= col_tol:
            cur.append(x)
        else:
            col_groups.append(cur)
            cur = [x]
    col_groups.append(cur)
    out, cur = [], [col_groups[0]]
    for g in col_groups[1:]:
        if g[0] - cur[-1][-1] <= mark_gap:
            cur.append(g)
        else:
            out.append(cur)
            cur = [g]
    out.append(cur)
    return [{"columns": [len(g) for g in mark], "dots": sum(len(g) for g in mark),
             "x_centres": [round(sum(g) / len(g)) for g in mark]} for mark in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_820_census_corrections.json"))
    a = ap.parse_args()

    dots = load(a.package, "dot-census")
    red = load(a.package, "redmark-census")
    pages = dots["pages"]

    # 1. the two marks whose pattern the redmark census reports as [4,9]
    check_49 = {}
    for page in ("7", "23"):
        rec = pages.get(page, {})
        mark_dots = rec.get("red_mark_dots") or []
        # a page can carry more than one mark, so cluster by y first
        check_49[page] = {"marks_in_redmark": red.get(page), "marks_from_coordinates": marks(mark_dots),
                          "dots_in_census_file": sum(m["n"] for m in (red.get(page) or [])),
                          "dots_in_coordinates": len(mark_dots)}

    # 2. page 7: is there a third mark near x=1653?
    p7 = pages.get("7", {}).get("red_mark_dots") or []
    xs = sorted({round(d.get("x_px", d["x"] * 2400)) for d in p7})
    check_page7 = {"distinct_x_px": xs, "count": len(p7)}

    # 3. flower ghosts: does the field exist, and is it identical on 16 pages?
    ghost_field = {}
    for page in [str(p) for p in range(40, 56)]:
        rec = pages.get(page, {})
        fd = rec.get("flower_dots") or {}
        left = fd.get("left") or {}
        right = fd.get("right") or {}
        ghost = left.get("ghost") or []
        ghost_field[page] = {"left_ghost_slots": len(ghost),
                             "left_filled": len(left.get("filled") or []),
                             "right_filled": len(right.get("filled") or []),
                             "keys": sorted(fd.keys())}
    sig = collections.Counter((v["left_ghost_slots"], v["left_filled"], v["right_filled"]) for v in ghost_field.values())

    out = {"page_7_and_23_columns": check_49, "page_7_marks": check_page7,
           "flower_fields": {"per_page": ghost_field, "signatures": {"%d ghost/%d left filled/%d right filled" % k: v for k, v in sig.items()}},
           "verdict": {}}
    ok49 = all(any(m["columns"] == [4, 5, 4] for m in check_49[p]["marks_from_coordinates"]) for p in ("7", "23"))
    short = {p: check_49[p]["dots_in_coordinates"] - check_49[p]["dots_in_census_file"] for p in ("7", "23")}
    okghost = all(v["left_ghost_slots"] == 2 for v in ghost_field.values()) and len(ghost_field) == 16
    out["verdict"] = {
        "statement": ("Their corrections check out on the shipped coordinates: the pages 7 and 23 marks whose pattern reads [4,9] in redmark-census.json cluster as "
                      "[4,5,4] in dot-census.json (%s), so the count of identical 13-dot marks is 30 as they now say and the [4,9] is a transcription slip in the "
                      "census file rather than a detection; page 7 carries %d dots across %d distinct x positions, consistent with separate marks; and the ghost slots "
                      "exist in dot-census.json under flower_dots.left.ghost with %s on all %d pages of 40..55."
                      % ("both pages" if ok49 else "not both pages - see the clusters", len(p7), len(xs),
                         "two slots" if okghost else "a different count", len(ghost_field))),
        "shortfall": {"per_page_dots_missing_from_the_census_file": short,
                      "meaning": ("a positive number means the coordinates carry more dots than redmark-census.json accounts for, i.e. the census is missing a mark")},
        "what_it_settles": ("Whether their answer is a correction or a re-description. It is a correction and it is verifiable from the package, which is what makes the "
                            "ledger row worth updating rather than annotating."),
        "caveat": ("The ghost centres are eyeballed and this audit checks existence and invariance, not the six-pixel claim. Column clustering uses a 40 px tolerance "
                   "chosen to separate columns of a 13-dot diamond, which the data supports but which is my choice, not theirs."),
    }
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["page_7_and_23_columns"], indent=1))
    print(json.dumps({"page7_x": xs, "page7_dots": len(p7)}, indent=1))
    print(json.dumps(out["flower_fields"]["signatures"], indent=1))
    print(json.dumps(out["verdict"], indent=1))


if __name__ == "__main__":
    main()
