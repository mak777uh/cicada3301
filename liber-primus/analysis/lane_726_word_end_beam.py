"""The gate with a proper word distribution: letters by trie ratio, word ends by terminal mass.

lane_725 showed why a prefix ratio alone is not enough. With no probability of *stopping*, the beam found a reading that scored
better than the truth (-2.500 against -2.876 per rune) by cutting the nonsense into one- and two-letter fragments: every fragment
started well, none had to be a word. The model was exploitable, and the beam exploited it.

The fix is the terminal mass, which the same trie already holds: P(stop | prefix) = frequency of words equal to the prefix over
frequency of words with that prefix. Adding that move makes the model a distribution over finite words, so continuing into nonsense
is now bought at the price of never being allowed to end. Duplicates stay free, interrupters cost log(8/1889), and the committed
block hashes judge.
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
    states = {(0, 0, ()): (0.0, 0)}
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
                    s2, st, val = sc + SPLICE_COST, (j2, u2, buf), (None, False)
                else:
                    lp = pm.step(buf, x)
                    s2, st, val = sc + lp, (j2, u2, (buf + (x,))[-14:]), (x, False)
                cur = new.get(st)
                if cur is None or cur[0] < s2:
                    back.append((nid, val))
                    new[st] = (s2, len(back) - 1)
            if buf:                                                            # end the word: costs the terminal mass
                s2 = sc + pm.stop(buf)
                st = (j, used, ())
                cur = new.get(st)
                if cur is None or cur[0] < s2:
                    back.append((nid, (None, True)))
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
        if val is not None and val[0] is not None:
            out.append(val[0])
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
    json.dump(out, open(os.path.join(HERE, "lane_726_word_end_beam.json"), "w"), indent=1)
    print("\nwrote lane_726_word_end_beam.json")


if __name__ == "__main__":
    main()
