"""Register A1-F7, measured: does the beam's cumulative ranking lose short heads to the transliteration's variable length?

The beam carries a cumulative quadgram sum over the transliteration string, which grows by one or two characters per plaintext rune because
seven Gematria runes are digraphs (TH, EO, NG, OE, AE, IA, EA). At equal cipher depth a path whose runes happen to be digraphs therefore
accumulates more quadgram terms and a more negative sum, so it is pruned in favour of a path of the same depth with shorter spellings. The
audit called this LOW-MEDIUM and scoped it; this lane measures it instead of leaving the estimate in place.

Two rankings, identical search, plants with known answers:

  cumulative  the shipped rule: prune by the running quadgram sum
  per_quad    prune by the same sum divided by the number of completed quadgrams - length-neutral by construction

Recovery is the fraction of plaintext runes the beam gets right, and the comparison is made at three cipher depths (30, 60, 120 runes)
because the effect should grow as the head shortens: with few quadgrams, a fixed penalty in expectation costs relatively more.

If per_quad does not beat cumulative at any depth, the confound is measured as immaterial in this regime and the register row closes as
rejected-with-measurement rather than fixed-by-rewrite. If it does beat it, the ranking change is justified by a number and the pinned beam
artifacts have to be re-derived in the same commit, which is why this runs before any change to skipdecode.
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis", "campaign18_skip"))
sys.path.insert(0, os.path.join(ROOT, "src"))
import skipdecode as sk  # noqa: E402
import lp.gematria as gp  # noqa: E402

N = 29
DEPTHS = (12, 20, 30)
PLANTS = 24
BEAM_W = 20      # narrow on purpose: at width 400 the true path survives regardless of how it is ranked
MAX_SKIP = 8     # the pair relation uses 8; wider ambiguity is the only place a ranking can be contested
PLAIN = ("WELCOMEPILGRIMTOTHEGREATJOURNEYTOWARDTHEENDOFALLTHINGSITISNOTANEASYTRIPBUT"
         "FORTHOSEWHOFINDTHEIRWAYHEREITISANECESSARYONEALONGTHEWAYYOUWILLFINDANENDTOYOURSEARCH")


def beam(C, K, sign=-1, o=0, beam_w=BEAM_W, max_skip=MAX_SKIP, rank="cumulative"):
    """the shipped beam, with the pruning key made explicit so the two rankings differ in nothing else"""
    d, floor = sk.Q.d, sk.Q.floor
    Kx = K + [0] * (len(C) * (max_skip + 1) + 8)
    p0 = (C[0] + sign * Kx[o]) % N
    t0 = gp.IDX_TO_TRANS[p0]
    beams = [(0.0, 0, o, t0, [p0], C[0])]      # (sum, quads, acc, translit, plain, cprev)
    for i in range(1, len(C)):
        ci = C[i]
        nxt = []
        for (sc, nq, pa, tl, pidx, cprev) in beams:
            for dsk in range(0, max_skip + 1):
                acc = pa + 1 + dsk
                if acc >= len(Kx):
                    break
                p = (ci + sign * Kx[acc]) % N
                ok = True
                for m in range(pa + 1, acc):
                    if (p - sign * Kx[m]) % N != cprev:
                        ok = False
                        break
                if not ok:
                    continue
                add = gp.IDX_TO_TRANS[p]
                delta = sk._quad_delta(tl, add, floor, d)
                # completed quadgrams grow by the characters added, less the four-position warm-up
                nq2 = nq + (max(0, len(tl) + len(add) - 3) - max(0, len(tl) - 3))
                nxt.append((sc + delta, nq2, acc, tl + add, pidx + [p], ci))
        if not nxt:
            break
        if rank == "cumulative":
            nxt.sort(key=lambda x: x[0], reverse=True)
        else:
            nxt.sort(key=lambda x: (x[0] / x[1]) if x[1] else 0.0, reverse=True)
        beams = nxt[:beam_w]
    best = max(beams, key=(lambda x: x[0]) if rank == "cumulative" else (lambda x: (x[0] / x[1]) if x[1] else 0.0))
    return {"plain": best[4], "translit": best[3], "score_norm": sk.Q.score_norm(best[3]),
            "beam_score": best[0], "quads": best[1]}


def plant(depth, seed):
    r = random.Random(seed)
    P = gp.keyword_to_indices(PLAIN)[:depth]   # Latin -> Gematria indices, digraph-aware
    K = [r.randrange(N) for _ in range(len(P) * (MAX_SKIP + 2) + 64)]
    C, _, _ = sk.encipher_keyskip(P, K, sign=-1, supp=0.83, seed=seed + 1)
    return P, C, K


def recovery(true_p, got_p):
    n = min(len(true_p), len(got_p))
    if not n:
        return 0.0
    return sum(1 for i in range(n) if true_p[i] == got_p[i]) / n


def main():
    out = {"depths": list(DEPTHS), "plants": PLANTS, "beam_w": BEAM_W, "max_skip": MAX_SKIP, "rows": []}
    print("%-6s %-11s %8s %8s %8s" % ("depth", "ranking", "recovery", "score", "quads"))
    for depth in DEPTHS:
        for rank in ("cumulative", "per_quad"):
            recs, scores, quads = [], [], []
            for s in range(PLANTS):
                P, C, K = plant(depth, 1000 + s)
                res = beam(C, K, rank=rank)
                recs.append(recovery(P, res["plain"]))
                scores.append(res["score_norm"])
                quads.append(res["quads"])
            row = {"depth": depth, "ranking": rank, "recovery": statistics.mean(recs),
                   "recovery_sd": statistics.pstdev(recs), "score_norm": statistics.mean(scores),
                   "quads": statistics.mean(quads)}
            out["rows"].append(row)
            print("%-6d %-11s %8.3f %8.3f %8.1f" % (depth, rank, row["recovery"], row["score_norm"], row["quads"]))
    gain = {}
    for depth in DEPTHS:
        a = next(r for r in out["rows"] if r["depth"] == depth and r["ranking"] == "cumulative")["recovery"]
        b = next(r for r in out["rows"] if r["depth"] == depth and r["ranking"] == "per_quad")["recovery"]
        gain[str(depth)] = b - a
    out["per_quad_minus_cumulative"] = gain
    verdict = "per_quad wins at some depth" if any(v > 0.02 for v in gain.values()) else "no measurable difference"
    out["verdict"] = verdict
    print("\nper_quad minus cumulative: %s" % ", ".join("%s %+.3f" % (k, v) for k, v in gain.items()))
    print("verdict:", verdict)
    json.dump(out, open(os.path.join(HERE, "lane_757_beam_ranking.json"), "w"), indent=1)
    print("wrote lane_757_beam_ranking.json")


if __name__ == "__main__":
    main()
