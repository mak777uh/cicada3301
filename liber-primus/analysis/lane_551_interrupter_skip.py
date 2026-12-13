"""Lane 551: the interrupter question turned on the body, which is where it has never been asked.

On the solved pages the F rune is written literally and consumes no keystream: `K-COR-73` records that 03.jpg is a
Vigenere under DIVINITY with seven interrupters out of 394 runes, and `EXP-364-SKIPRULE` asks what those interrupters are
doing there.  Every read of the *body* in this map, however, treats F as an ordinary rune: `lane_520_families.pages_ct()`
takes `IDX[c] for c in page`, so the keystream advances on F like on any other symbol.

The gap that opens is not rhetorical.  F is 3.55 % of the body's runes, so if the body pages share the convention of the
solved ones, a decoder that advances the stream on F loses one position every 28 runes and about ten positions across a
270-rune page - which would make every generator, periodic, library and autokey null in this map a statement about a
cipher that was never used.  The ledger's interrupter work (`EXP-216-INTERRUPTERS`, `K-EX-14`, `EXP-218-BEAM`) applies the
mechanism to the *arithmetic* streams only.

So this lane asks the question in the form that decides it, and asks it before reading anything:

  arm 1  sensitivity   a plant enciphered under the skip convention, with F inserted at a real page's own F positions,
                       decoded by the *current* instrument.  If this arm recovers, F-inclusion is harmless and no existing
                       null moves.  If it collapses, every null in the map is conditional on a convention the book's own
                       solved pages contradict.
  arm 2  the read      if arm 1 collapses, the same corpus read with F excluded from the keystream: six families, the
                       same seeds, both variants, judged against a skip-aware plant.

Pre-registered: arm 2 runs only if arm 1's recovery at non-F positions falls below 0.90.  Otherwise the row closes on arm 1
alone and says so.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402
from lane_519b_stream import decode_stream2  # noqa: E402

N = 29
F = 0                      # the interrupter rune, index 0 in the Gematria
OUT = os.path.join(HERE, "lane_551_interrupter_skip.json")


def f_mask(page_ct):
    return [1 if v == F else 0 for v in page_ct]


def insert_f(ct, mask):
    """re-insert the interrupters at their recorded positions"""
    out, j = [], 0
    for m in mask:
        if m:
            out.append(F)
        else:
            out.append(int(ct[j]))
            j += 1
    return np.asarray(out, dtype=np.int64)


def strip_f(ct):
    return np.asarray([v for v in ct if v != F], dtype=np.int64), [1 if v == F else 0 for v in ct]


def recovery_at(a, b, keep):
    """agreement over the positions `keep` says are enciphered (True) - the F positions are excluded from the count"""
    hits = tot = 0
    for i, k in enumerate(keep):
        if not k:
            continue
        tot += 1
        hits += int(a[i] == b[i])
    return hits / float(max(1, tot))


def main():
    QLOG = pscreen.mixture()
    pages = l520.pages_ct()
    page = 45
    ct_page = np.asarray(pages[page], dtype=np.int64)
    core, mask = strip_f(ct_page)
    n_core = len(core)
    keep = [not m for m in mask]
    out = {"page": page, "n_full": int(len(ct_page)), "n_core": int(n_core),
           "f_share": round(1 - n_core / float(len(ct_page)), 4)}

    pt_all = np.asarray(l477.cleartext(2400), dtype=np.int64)
    pt = pt_all[:n_core]

    # arm 1: a body built the way the solved pages say, decoded by the current instrument
    for family in ("mt19937", "glibc"):
        stream = np.asarray(l520.family_stream(family, 0, n_core + 64), dtype=np.int64)
        ct_core = (pt + stream[:n_core]) % N                     # skip convention: F consumes nothing
        ct_full = insert_f(ct_core, mask)
        # the current instrument, which advances the stream on F
        text_cur, score_cur, nr_cur = decode_stream2(ct_full, stream, QLOG)
        pt_full = insert_f(pt, mask)                              # the same text, with its interrupter positions marked
        rec_cur = recovery_at(text_cur, pt_full, keep) if len(text_cur) == len(ct_full) else None
        # and the skip-aware read of the same object
        text_skip, score_skip, nr_skip = decode_stream2(ct_core, stream, QLOG)
        rec_skip = float(np.mean(text_skip == pt)) if len(text_skip) == n_core else None
        out["arm1_" + family] = dict(recovery_current_instrument=round(rec_cur, 4) if rec_cur is not None else None,
                                     repairs_current=int(nr_cur),
                                     per_window_current=round(float(score_cur) / max(1, len(ct_full) - 3), 4),
                                     recovery_skip_aware=round(rec_skip, 4) if rec_skip is not None else None,
                                     per_window_skip=round(float(score_skip) / max(1, n_core - 3), 4))
        print("arm1 %-8s: current instrument recovers %.4f (per window %.4f) | skip-aware %.4f (per window %.4f)"
              % (family, rec_cur, out["arm1_" + family]["per_window_current"], rec_skip,
                 out["arm1_" + family]["per_window_skip"]), flush=True)

    worst = min(v["recovery_current_instrument"] for k, v in out.items() if k.startswith("arm1_"))
    out["arm1_recovery_min"] = worst
    out["arm2_required"] = bool(worst < 0.90)
    print("\narm1 minimum recovery %.4f -> arm 2 %s" % (worst, "runs" if out["arm2_required"] else "is not required"),
          flush=True)

    if not out["arm2_required"]:
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        print("F-inclusion is harmless on this plant; the existing nulls stand. Wrote", OUT)
        return 0

    # arm 2: the corpus read with F excluded from the keystream, six families, seeds 0-2, both variants
    out["cells"] = {}
    plant = {}
    for family in ("glibc", "mt19937", "py27", "java", "drand48", "ansi"):
        for variant in ("raw", "redraw"):
            st = np.asarray(l520.family_stream(family, 3301, n_core + 64, variant), dtype=np.int64)
            ct_core = (pt + st[:n_core]) % N
            _, sc, _ = decode_stream2(ct_core, st, QLOG)
            plant["%s/%s" % (family, variant)] = float(sc) / max(1, n_core - 3)
    ceiling = max(plant.values())
    out["plant_skip"] = {k: round(v, 4) for k, v in plant.items()}
    out["ceiling"] = round(ceiling, 4)
    print("plant ceiling under the skip convention: %.4f\n" % ceiling, flush=True)

    for page2 in sorted(pages):
        core2, mask2 = strip_f(np.asarray(pages[page2], dtype=np.int64))
        if len(core2) < 40:
            continue
        best = (-1e30, None)
        for name in plant:
            family, variant = name.split("/")
            st = np.asarray(l520.family_stream(family, 3301, len(core2) + 64, variant), dtype=np.int64)
            _, sc, nr = decode_stream2(core2, st, QLOG)
            w = float(sc) / max(1, len(core2) - 3)
            if w > best[0]:
                best = (w, dict(family=family, variant=variant, repairs=int(nr)))
        out["cells"][str(page2)] = dict(n_core=int(len(core2)), score=round(best[0], 4),
                                        gap=round(ceiling - best[0], 4), hit=bool(best[0] >= ceiling - 0.05), **best[1])
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        print("page %-2d core %-3d best %8.4f gap %+.4f (%s/%s)" % (page2, len(core2), best[0], ceiling - best[0],
                                                                   best[1]["family"], best[1]["variant"]), flush=True)

    rows = list(out["cells"].values())
    out["summary"] = dict(blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=round(min(r["gap"] for r in rows), 4), ceiling=round(ceiling, 4))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d blocks, %d hits, closest gap %+.4f" % (len(rows), out["summary"]["hits"], out["summary"]["closest_gap"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
