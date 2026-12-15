"""Lane 827 - the solved pages as a known-plaintext window on the doublet law.

K-OPEN-09 has said since 2026-12-11 that the solved pages are the only place in this book where plaintext and
ciphertext are both known, that they are therefore the best direct test of whatever mechanism suppresses adjacent
equalities, and that the route is named and not attempted. This lane attempts the first half of it: what the
printed ciphertext of the solved pages looks like on its own, before any interrupter decision is made.

The reason it matters is a rule this project's own source states and the map has never priced: `src/lp/solve.py`
documents the interrupter rule as *null runes* - only F (index 0) is ever a null, not every F is one, and a null F
is removed from the plaintext and does **not** advance the keystream. If that rule is what the solved pages do,
then the book has a mechanism that inserts a fixed symbol between ciphertext symbols, and the question this lane
asks is the obvious one: what does that mechanism do to the count of adjacent equal pairs?

Measured here, per solved page and pooled:
  runes printed, F count, adjacent equal pairs, and the same count after deleting the F runes;
  the iid expectation 1/29 per adjacent pair, and the corpus's own rate 86 / 12 901 = 0.667 per cent for comparison.

    python3 analysis/lane_827_solved_pages_doublets.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

from lp import corpus as C          # noqa: E402
from lp import gematria as gp       # noqa: E402

CORPUS_RATE = 86 / 12901            # the unsolved pages, as recorded on the map
IID = 1 / 29


def count(seq, a, b):
    return sum(1 for x, y in zip(seq, seq[1:]) if x == y)


def main():
    pages = C.parse()
    rows = []
    tot = {"runes": 0, "f": 0, "pairs": 0, "doublets": 0, "pairs_noF": 0, "doublets_noF": 0}
    for p in pages:
        # A section is a *solved* page only when it documents a key. A section whose key note is "?" carries
        # an "Outguessing the image yields 58,2kB garbage output" note, which is not a plaintext: those are the
        # unsolved pages, and counting them as solved was the mistake this lane had to make once to find the
        # contrast that matters - the book contains both groups, so it is its own control.
        key_note = (p.get("key_note") or "").strip()
        if not key_note or key_note.startswith("?"):
            continue
        idx = [gp.RUNE_TO_IDX[c] for c in p["runes"] if c in gp.RUNE_TO_IDX]
        if not idx:
            continue
        noF = [x for x in idx if x != gp.INTERRUPTER]
        pairs = max(0, len(idx) - 1)
        d = count(idx, 0, 0)
        pairs_noF = max(0, len(noF) - 1)
        d_noF = count(noF, 0, 0)
        rows.append({"page": p["label"], "runes": len(idx), "F": sum(1 for x in idx if x == gp.INTERRUPTER),
                     "pairs": pairs, "doublets": d, "rate_pct": round(100 * d / pairs, 3) if pairs else None,
                     "pairs_noF": pairs_noF, "doublets_noF": d_noF,
                     "rate_noF_pct": round(100 * d_noF / pairs_noF, 3) if pairs_noF else None,
                     "plaintext_chars": len("".join(ch for ch in (p.get("plaintext") or "") if ch.isalpha())),
                     "key_note": key_note[:80]})
        tot["runes"] += len(idx)
        tot["f"] += rows[-1]["F"]
        tot["pairs"] += pairs
        tot["doublets"] += d
        tot["pairs_noF"] += pairs_noF
        tot["doublets_noF"] += d_noF

    print(f"{'page':>10} {'runes':>6} {'F':>4} {'pairs':>6} {'dbl':>4} {'%':>7} {'pairs_noF':>9} {'dbl_noF':>7} {'%':>7}")
    for r in rows:
        print(f"{r['page']:>10} {r['runes']:6d} {r['F']:4d} {r['pairs']:6d} {r['doublets']:4d} "
              f"{str(r['rate_pct']):>7} {r['pairs_noF']:9d} {r['doublets_noF']:7d} {str(r['rate_noF_pct']):>7}")
    def zscore(d, n):
        if not n:
            return 0.0
        p0 = IID
        return (d - n * p0) / (n * p0 * (1 - p0)) ** 0.5

    # the book's own contrast: additive keys reach the iid rate, substitution keys stay near English
    additive = [r for r in rows if r["key_note"].startswith("6, 19, 28")]      # 03.jpg, Vigenere DIVINITY
    subst = [r for r in rows if r not in additive]
    a_d, a_n = sum(r["doublets"] for r in additive), sum(r["pairs"] for r in additive)
    s_d, s_n = sum(r["doublets"] for r in subst), sum(r["pairs"] for r in subst)
    print()
    print(f"pooled solved: {tot['runes']} runes, {tot['f']} F, {tot['doublets']}/{tot['pairs']} = "
          f"{100*tot['doublets']/max(tot['pairs'],1):.3f} per cent (iid {100*IID:.2f}, unsolved corpus "
          f"{100*CORPUS_RATE:.3f})")
    print(f"  varying additive key (03.jpg DIVINITY): {a_d}/{a_n} = {100*a_d/max(a_n,1):.3f} per cent, z {zscore(a_d,a_n):+.2f}")
    print(f"  substitution or fixed shift (the rest):  {s_d}/{s_n} = {100*s_d/max(s_n,1):.3f} per cent, z {zscore(s_d,s_n):+.2f}")
    print(f"without the F runes: {tot['doublets_noF']}/{tot['pairs_noF']} = "
          f"{100*tot['doublets_noF']/max(tot['pairs_noF'],1):.3f} per cent")

    out = {"pages": rows, "pooled": tot,
           "pooled_rate_pct": round(100 * tot["doublets"] / max(tot["pairs"], 1), 3),
           "pooled_rate_noF_pct": round(100 * tot["doublets_noF"] / max(tot["pairs_noF"], 1), 3),
           "iid_pct": round(100 * IID, 3), "unsolved_corpus_pct": round(100 * CORPUS_RATE, 3),
           "solved_pages": len(rows),
           "additive_key": {"doublets": a_d, "pairs": a_n, "pct": round(100 * a_d / max(a_n, 1), 3),
                            "z_vs_iid": round(zscore(a_d, a_n), 2)},
           "substitution_key": {"doublets": s_d, "pairs": s_n, "pct": round(100 * s_d / max(s_n, 1), 3),
                                "z_vs_iid": round(zscore(s_d, s_n), 2)}}
    p = os.path.join(HERE, "lane_827_solved_pages_doublets.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print("wrote", p)


if __name__ == "__main__":
    main()
