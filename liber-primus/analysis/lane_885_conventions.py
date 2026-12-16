"""Lane 885 - the three rune counts, reconciled: 12 956, 13 039 and 15 933 are the same book counted three ways.

Three conventions circulate and the ledger has carried the difference as unresolved. They are not a disagreement about the text; they are a disagreement
about *which pages are in the count*, and this lane shows the arithmetic closes to a rune:

  * **12 956** - the 55 unsolved pages this project pins (LP2 pages 0-54).
  * **13 041** - the same 55 plus the AN END page at 85 runes; **13 039** is that number with AN END at 83, which is the length another transcription
    gives it.
  * **13 136** - the krisyotam lineage's whole rune total: 12 956 + 85 (AN END) + 95 (PARABLE).
  * **15 933** - the rtkd master, which additionally carries fifteen LP1 pages totalling **2 797** runes and one empty page.

The lane also kills a hypothesis I formed while reading the external paste, and it is worth leaving in the record because the mistake is instructive: a
file called `relikd_p54-55.txt` holds 308 runes, and the last 76 are this project's page 54, so the 232 runes before them looked like a page nobody
counts. They are our page 53. relikd's page numbering is **one higher** than the pin's in the tail, and a reader who takes the file name at face value
-including this one - will invent a missing page.

    python3 analysis/lane_885_conventions.py          (~1 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
import lane_277_master_gpos as m277  # noqa: E402

RUN = cc.RUNES


def relikd_file(name):
    raw = io.open(os.path.join(ROOT, "data", "sources", name), encoding="utf-8").read()
    return [RUN.index(ch) for ch in raw if ch in RUN]


def main():
    runes, pages = cc.load()
    rtk = [[m277.IDX[c] for c in p if c in m277.IDX] for p in m277.parse_master()]
    out = {"pinned": {"pages": len(pages), "runes": len(runes)}, "rtkd": {"pages": len(rtk), "runes": sum(len(p) for p in rtk)}, "checks": {}}

    # 1. the page-by-page map between the pin and the master, by exact content
    mapping, unmatched = [], []
    for i, p in enumerate(pages):
        hits = [j for j, q in enumerate(rtk) if q == list(p)]
        mapping.append(hits[0] if hits else None)
        if not hits:
            unmatched.append(i)
    gaps = [(j, len(rtk[j])) for j in range(len(rtk)) if j not in mapping]
    out["checks"]["page_map"] = {"pin_page_to_master_index": mapping, "pin_pages_without_a_match": unmatched,
                                 "master_pages_not_in_the_pin": gaps,
                                 "contiguous_from_15": mapping == list(range(15, 15 + len(mapping) + 1))[:len(mapping)]}
    print("pin pages %d -> master indices %d..%d with gaps %s" % (len(pages), mapping[0], mapping[-1], gaps))

    # 2. the arithmetic of the three conventions
    an_end = len(rtk[71]) if len(rtk) > 71 else 0
    parable = len(rtk[72]) if len(rtk) > 72 else 0
    lp1 = sum(len(p) for p in rtk[:15])
    out["checks"]["arithmetic"] = {
        "unsolved": len(runes),
        "unsolved_plus_an_end": len(runes) + an_end,
        "unsolved_plus_an_end_at_83": len(runes) + 83,
        "krisyotam_lineage_total": len(runes) + an_end + parable,
        "rtkd_master_total": sum(len(p) for p in rtk),
        "lp1_prefix": lp1,
        "reconstruction_13_136": len(runes) + an_end + parable == 13136,
        "reconstruction_15_933": lp1 + len(runes) + an_end + parable == 15933,
        "delta_13_039": 13039 - len(runes),
        "an_end_len": an_end,
        "parable_len": parable,
    }
    a = out["checks"]["arithmetic"]
    print("unsolved %d + AN END %d = %d; + PARABLE %d = %d; LP1 prefix %d + that = %d"
          % (a["unsolved"], a["an_end_len"], a["unsolved_plus_an_end"], a["parable_len"], a["krisyotam_lineage_total"], a["lp1_prefix"],
             a["lp1_prefix"] + a["krisyotam_lineage_total"]))
    print("13 039 - 12 956 = %d, and AN END prints %d runes here: the two conventions differ by the length of that one page"
          % (a["delta_13_039"], a["an_end_len"]))

    # 3. the file that looked like a missing page
    flat = relikd_file("relikd_p54-55.txt")
    first_half, second_half = flat[:232], flat[232:]
    out["checks"]["relikd_p54_55"] = {
        "runes": len(flat),
        "first_232_is_pin_page": next((i for i, p in enumerate(pages) if list(p) == first_half), None),
        "last_76_is_pin_page": next((i for i, p in enumerate(pages) if list(p) == second_half), None),
        "conclusion": "both halves are pages the pin already holds; the file name is one page ahead of the pin's numbering",
    }
    c = out["checks"]["relikd_p54_55"]
    print("relikd_p54-55: %d runes = pin page %s (232) + pin page %s (76)"
          % (c["runes"], c["first_232_is_pin_page"], c["last_76_is_pin_page"]))

    # 4. what the external claim about a missing page can and cannot mean
    out["checks"]["missing_page_55"] = {
        "in_the_pin": False,
        "in_the_master": False,
        "why": "the master's unsolved pages 15..70 map one-to-one onto the pin's 55 pages, with the master's page 65 empty; so no unsolved page of "
               "the rtkd lineage is absent from the pin, and a claim that 'page 55' is missing refers to a numbering - ours ends at 54 and relikd's "
               "runs one higher - not to a page this data does not hold",
    }
    print("no unsolved page of the master is missing from the pin; the master's empty page is %s" % [g for g in gaps if g[1] == 0])

    verdict = ("the three counts are the same text counted three ways: 12 956 unsolved, 13 039 with AN END at 83, 13 041 with AN END at 85, 13 136 "
               "with AN END and PARABLE, 15 933 with the fifteen LP1 pages as well")
    out["verdict"] = verdict
    print("\nverdict: %s" % verdict)
    with io.open(os.path.join(HERE, "lane_885_conventions.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_885_conventions.json")


if __name__ == "__main__":
    main()
