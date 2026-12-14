"""The gate again, now with a reward that is sharp per letter: prefix-count word model inside the beam.

Every earlier decoder in this thread ranked trajectories by a statistic that barely noticed a phase error - quadgrams at about two
nats a rune, within-word bigrams at 0.02. The prefix-count model of analysis/prefixmodel.py opens a 3.2-nat gap between the true
reading and the same ciphertext read with one duplication missed, so the same beam that reached 13 of 19 committed blocks with
quadgrams is re-run with this reward, and the duplicates stay free (nothing in the instrument fixes them: EXP-624 and EXP-625
excluded every condition on them).

Same judge as always: the committed block hashes of tier 1, then the withheld tiers 2 and 3 as a bonus if the model carries over.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_713_keyword_gate import keyword_cycle, SPLICE_COST  # noqa: E402
from prefixmodel import model  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def decode(C, K, width=400, max_splices=40):
    pm = model()
    p = len(K)
    states = {(0, 0, ()): (0.0, -1)}
    back = [(-1, None)]
    for c in C:
        new = {}
        for (j, used, buf), (sc, nid) in states.items():
            moves = [((c - K[j]) % N, (j + 1) % p, used)]
            moves.append(((c - K[(j + 1) % p]) % N, (j + 2) % p, used))       # one duplicated key symbol, free
            if c == 0 and used < max_splices:
                moves.append((-1, j, used + 1))
            for x, j2, u2 in moves:
                if x == -1:
                    s2, st, val = sc + SPLICE_COST, (j2, u2, buf), None
                else:
                    lp, buf2 = pm.step(buf, x)
                    s2, st, val = sc + lp, (j2, u2, buf2), x
                cur = new.get(st)
                if cur is None or cur[0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return None, -1e18, 0
    best = max(states.items(), key=lambda kv: kv[1][0])
    out, nid = [], best[1][1]
    while nid > 0:
        parent, val = back[nid]
        if val is not None:
            out.append(val)
        nid = parent
    return out[::-1], best[1][0] / max(1, len(C)), best[0][1]


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    out = {}
    for tier in ("1", "2", "3"):
        meta = com["tiers"][tier]
        C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
        slots = set(meta["block_hashes_padded"])
        plain, sc, used = decode(C, K)
        if plain is None:
            print("tier %s: beam died" % tier)
            continue
        h = hits(plain, slots)
        whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        print("tier %s: %d printed -> %d plaintext runes, %d interrupters, score %.3f, blocks %2d of 19, whole %s"
              % (tier, len(C), len(plain), used, sc, len(h), whole == meta["plaintext_sha256"]))
        print("   head: %s" % gp.indices_to_translit(plain[:70]), flush=True)
        out["tier%s" % tier] = {"runes": len(plain), "blocks": h, "interrupters": used, "score": sc,
                                "whole": whole == meta["plaintext_sha256"],
                                "head": gp.indices_to_translit(plain[:120])}
    json.dump(out, open(os.path.join(HERE, "lane_725_prefix_beam.json"), "w"), indent=1)
    print("\nwrote lane_725_prefix_beam.json")


if __name__ == "__main__":
    main()
