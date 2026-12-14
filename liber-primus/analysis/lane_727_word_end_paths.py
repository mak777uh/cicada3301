"""The gate with a proper word distribution, carrying paths instead of backpointers.

Same model as lane_726 - letters by trie ratio, word ends by terminal mass, duplicates free, interrupters at log(8/1889) - but the
search carries the plaintext path inside the state rather than reconstructing it from a linked list. The linked list in this
decoder lost letters whenever a path was extended across a beam merge, and an instrument that silently drops a quarter of the text
is not a result, it is a defect (lane_726's readings are void for that reason and are kept in the tree only as that).

The judge is the committed block hashes. Tier 1 first; the withheld tiers only if this decoder earns it.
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


def decode(C, K, width=300, max_splices=40):
    """one printed rune per step, so the number of letters is printed minus interrupters; ending a word is a decision taken
    after a letter, not in place of one - charging it as a step of its own silently ate the text (lane_726)"""
    pm = model()
    p = len(K)
    states = {(0, 0, ()): (0.0, ())}

    def push(new, st, sc, path):
        cur = new.get(st)
        if cur is None or cur[0] < sc:
            new[st] = (sc, path)

    for c in C:
        new = {}
        for (j, used, buf), (sc, path) in states.items():
            moves = [((c - K[j]) % N, (j + 1) % p, used), ((c - K[(j + 1) % p]) % N, (j + 2) % p, used)]
            if c == 0 and used < max_splices:
                moves.append((-1, j, used + 1))
            for x, j2, u2 in moves:
                if x == -1:
                    push(new, (j2, u2, buf), sc + SPLICE_COST, path)
                    if buf:
                        push(new, (j2, u2, ()), sc + SPLICE_COST + pm.stop(buf), path)
                else:
                    s2 = sc + pm.step(buf, x)
                    buf2 = (buf + (x,))[-14:]
                    push(new, (j2, u2, buf2), s2, path + (x,))
                    push(new, (j2, u2, ()), s2 + pm.stop(buf2), path + (x,))      # the same letter, ending its word
        if len(new) > width:
            new = dict(sorted(new.items(), key=lambda kv: -kv[1][0])[:width])
        states = new
        if not states:
            return None, -1e18, 0
    best = max(states.items(), key=lambda kv: kv[1][0])
    path = best[1][1]
    return list(path), best[1][0] / max(1, len(C)), best[0][1]


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def main():
    K = keyword_cycle("MARIGOLD")
    out = {}
    for tier in ("1",):
        meta = com["tiers"][tier]
        C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
        slots = set(meta["block_hashes_padded"])
        plain, sc, used = decode(C, K)
        h = hits(plain, slots)
        whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        print("tier %s: %d printed -> %d plaintext runes, %d interrupters, score %.3f, blocks %2d of 19, whole %s"
              % (tier, len(C), len(plain), used, sc, len(h), whole == meta["plaintext_sha256"]))
        print("   head: %s" % gp.indices_to_translit(plain[:80]), flush=True)
        out["tier%s" % tier] = {"runes": len(plain), "printed": len(C), "blocks": h, "interrupters": used,
                                "score": sc, "whole": whole == meta["plaintext_sha256"],
                                "head": gp.indices_to_translit(plain[:120])}
        open(os.path.join(HERE, "lane_727_tier%s_read.txt" % tier), "w", encoding="utf-8").write(
            gp.indices_to_runes(plain))
    json.dump(out, open(os.path.join(HERE, "lane_727_word_end_paths.json"), "w"), indent=1)
    print("\nwrote lane_727_word_end_paths.json and lane_727_tier1_read.txt")


if __name__ == "__main__":
    main()
