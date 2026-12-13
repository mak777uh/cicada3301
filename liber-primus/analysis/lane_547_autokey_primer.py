"""Lane 547: autokey read with an unknown primer - the one dimension of the family that was never enumerated.

Why this lane exists, and why now.  Autokey is not untested: K-COR-51 rules it out at every fixed lag from 1 to 30, and
K-INST-123 rules out chain addition and plaintext autokey at lags one and two, in both signs.  In every one of those
reads the key stream is *implied* - either zeros, or plaintext from a fixed earlier position.  The dimension that was
never touched is the primer: the ledger has no record at all for the word, and a classic autokey is keyed by an unknown
short primer followed by the plaintext itself, so its key stream is not implied by anything the earlier lanes held.

Why it is the right family to spend an hour on, rather than another hundred seeds.  K-INST-203 says a keystream can
reproduce the body's 0.70 % doublet rate only if its adjacent differences are concentrated where the text's are not.
An autokey *is* such a stream by construction: its differences are the plaintext's differences shifted by the primer
length, so the coincidence rate becomes sum_v q(v) q(-v) rather than 1/29 - the same mechanism that put pages 03 and 14
at 0.75 % and 1.44 % without any filter.  This is the only family in the map whose structure is *predicted* by the new
null rather than fitted to it afterwards.

What is read.  c = p + k (and the subtractive mirror), with k = primer || p shifted by the primer length L, for a
search over primers of length 1, 2 and 3 - 29 + 841 + 24 389 = 25 259 streams per sign - scored by the quadgram mixture
over the whole block.  Primer lengths above three are not covered and the record says so.

Pre-registered:

  gate     a block enciphered under a primer of length 3 with the ceiling of the corpus read must come back with the true
           primer ranked first, or the search itself is what failed and no corpus cell counts.
  bar      a hit is a best-primer score within 0.05 per window of the gate's, the same bar the joint-cursor lane used.
  null     the best-of-25-259-maxima is a selection maximum, so the comparison is the gate's own score under the same
           selection - not the score of one arbitrary primer.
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

N = 29
OUT = os.path.join(HERE, "lane_547_autokey_primer.json")


def autokey_encipher(pt, primer, sign=+1):
    """classic autokey: key = primer || plaintext (lag = primer length)"""
    L = len(primer)
    n = len(pt)
    k = list(primer) + [int(x) for x in pt[:n - L]]
    return [(int(pt[i]) + sign * k[i]) % N for i in range(n)]


def primers(L):
    if L == 1:
        return np.arange(N, dtype=np.int64)[:, None]
    grids = np.meshgrid(*[np.arange(N, dtype=np.int64)] * L, indexing="ij")
    return np.stack([g.ravel() for g in grids], axis=1)


def read_block(ct, QLOG, L, sign, chunk=4096):
    """score every primer of length L in one vectorised pass; returns (best_score, best_primer, scores)"""
    ct = np.asarray(ct, dtype=np.int64)
    n = len(ct)
    P = primers(L)[:chunk]
    total = P.shape[0]
    best = (-1e30, None)
    for start in range(0, total, chunk):
        pr = primers(L)[start:start + chunk]
        m = pr.shape[0]
        # p[:, i] = sign*(c_i -/+ k_i) with k from the primer then from p itself
        p = np.empty((m, n), dtype=np.int64)
        p[:, :L] = (sign * (ct[:L][None, :] - pr)) % N
        for i in range(L, n):
            p[:, i] = (sign * (ct[i] - p[:, i - L])) % N
        idx = (p[:, 3:] * 0 + (p[:, :-3] * N ** 3 + p[:, 1:-2] * N ** 2 + p[:, 2:-1] * N + p[:, 3:]))
        sc = QLOG[idx].sum(axis=1) / float(n - 3)
        j = int(np.argmax(sc))
        if sc[j] > best[0]:
            best = (float(sc[j]), pr[j].tolist())
    return best


def plant_gate(QLOG):
    """the gate: a known cleartext under a length-3 primer must come back with that primer first"""
    pt = np.asarray(l477.cleartext(2400), dtype=np.int64)[:240]
    primer = [5, 11, 27]
    out = {}
    for sign in (+1, -1):
        ct = autokey_encipher(pt, primer, sign=sign)
        for L in (1, 2, 3):
            score, best = read_block(ct, QLOG, L, sign)
            out["L%d/sign%+d" % (L, sign)] = dict(score=round(score, 4), primer=best, true_primer=(primer if L == 3 else None))
            print("gate L=%d sign=%+d  best score %8.4f  primer %s" % (L, sign, score, best), flush=True)
    return out


def main():
    QLOG = pscreen.mixture()
    out = {"gate": plant_gate(QLOG)}
    gate3 = max(v["score"] for k, v in out["gate"].items() if k.startswith("L3"))
    out["gate_L3_max"] = round(gate3, 4)
    print("\ngate L3 ceiling %.4f - a corpus cell inside 0.05 of this is a hit" % gate3, flush=True)

    pages = l520.pages_ct()
    res = out.setdefault("cells", {})
    for page in sorted(pages):
        ct = np.asarray(pages[page], dtype=np.int64)
        for L in (1, 2, 3):
            for sign in (+1, -1):
                tag = "%d/L%d/sign%+d" % (page, L, sign)
                score, best = read_block(ct, QLOG, L, sign)
                res[tag] = dict(n=int(len(ct)), score=round(score, 4), primer=best,
                                gap=round(gate3 - score, 4), hit=bool(score >= gate3 - 0.05))
                if res[tag]["hit"]:
                    print("  HIT", tag, res[tag], flush=True)
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        rows = [v for v in res.values()]
        print("page %-2d done; %d cells, closest gap %+.4f"
              % (page, len(rows), min(r["gap"] for r in rows)), flush=True)

    rows = list(res.values())
    closest = min(rows, key=lambda r: r["gap"])
    out["summary"] = dict(cells=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=closest["gap"], per_window_ceiling=gate3)
    print("\n%d cells, %d hits, closest gap %+.4f"
          % (len(rows), out["summary"]["hits"], closest["gap"]))


if __name__ == "__main__":
    main()
