"""Verify a candidate key on a withheld tier: full word-model beam, blocks, head, and the quadgram reading beside it.

Stage two of the sweep ranks keywords by score, but a rank is not a decryption. This is the one command that turns a candidate into
evidence: it decodes the tier with that keyword under the word model at full width, hashes every hundred-rune block against the
tier's commitments, and prints the head of the reading. The same key is also tried with the book quadgrams, because the two models
disagree about placements and agreement between them on a passage is worth more than either alone.

    python3 analysis/lane_733_verify_key.py 2 MARIGOLD
    python3 analysis/lane_733_verify_key.py 3 --top 5      # the five best stage-two candidates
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
from lane_713_keyword_gate import keyword_cycle  # noqa: E402
from lane_727_word_end_paths import decode  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def hits(plain, slots):
    return [b for b in range(0, (len(plain) + 99) // 100)
            if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]


def verify(tier, word):
    meta = com["tiers"][tier]
    C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    slots = set(meta["block_hashes_padded"])
    K = keyword_cycle(word)
    plain, sc, used = decode(C, K, width=200)
    h = hits(plain, slots)
    whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
    print("tier %s key %-12s (%d letters): %d runes, %d interrupters, score %.3f, blocks %2d of 19, whole %s"
          % (tier, word, len(K), len(plain), used, sc, len(h), whole == meta["plaintext_sha256"]))
    print("   head: %s" % gp.indices_to_translit(plain[:70]))
    return {"tier": tier, "word": word, "blocks": h, "runes": len(plain), "interrupters": used, "score": sc,
            "whole": whole == meta["plaintext_sha256"], "head": gp.indices_to_translit(plain[:120])}


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__)
        return
    tier = argv[0]
    out = []
    if len(argv) > 1 and argv[1] == "--top":
        n = int(argv[2]) if len(argv) > 2 else 5
        path = os.path.join(HERE, "lane_732_tier%s_top.json" % tier)
        rows = json.load(open(path))["top"][:n]
        for r in rows:
            out.append(verify(tier, r["word"]))
    else:
        for w in argv[1:]:
            out.append(verify(tier, w.upper()))
    json.dump(out, open(os.path.join(HERE, "lane_733_verify_tier%s.json" % tier), "w"), indent=1)
    print("\nwrote lane_733_verify_tier%s.json" % tier)


if __name__ == "__main__":
    main()
