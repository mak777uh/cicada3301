"""Where exactly does the decode leave the true text, and which score term chose wrong?

Thirteen of nineteen blocks is a decode that is right for eight hundred runes and then wrong, so the useful question is not "how do
I score better" but "what did the beam choose at the first disagreement, and what did it pay for it". Tier 1's plaintext is known,
so the divergence can be located exactly and the alternatives priced: at the first wrong rune, what were the options, what did each
score under the book-trained model, and which option the truth implies.

This is a diagnosis, not a decode: it uses the known plaintext of a tier we have already crossed, to find out what mechanism the
instrument is missing. The answer determines the next fix, and it is much cheaper than guessing at one.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_713_keyword_gate import keyword_cycle  # noqa: E402
from lane_715_book_model import book_logt  # noqa: E402
from lane_716_splice_count import beam_by_splices, hits  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def main():
    meta = com["tiers"]["1"]
    K = keyword_cycle("MARIGOLD")
    C = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    P = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    slots = set(meta["block_hashes_padded"])
    best = beam_by_splices(C, K, max_splices=12)
    # the most blocks, then the closest length to the truth
    used, (score, plain) = max(best.items(), key=lambda kv: (len(hits(kv[1][1], slots)), -abs(len(kv[1][1]) - len(P))))
    print("decode: %d splices, %d runes (truth %d), blocks %d" % (used, len(plain), len(P), len(hits(plain, slots))))

    # first divergence, aligned on the printed index by replaying the decode
    i = j = t = 0
    prev_c = None
    while i < len(C) and t < len(plain) and plain[t] == P[t]:
        c = C[i]
        x1 = (c - K[j]) % N
        x2 = (c - K[(j + 1) % len(K)]) % N
        if x1 == plain[t]:
            j = (j + 1) % len(K)
        elif x2 == plain[t]:
            j = (j + 2) % len(K)
        elif c == 0:
            prev_c = c
            i += 1
            continue
        else:
            break
        prev_c = c
        t += 1
        i += 1
    print("\nfirst divergence at plaintext %d, printed %d, key index %d" % (t, i, j))
    lo = max(0, t - 12)
    print("  truth  ...%s[%s]%s..." % (gp.indices_to_translit(P[lo:t]),
                                       gp.indices_to_translit(P[t:t + 1]),
                                       gp.indices_to_translit(P[t + 1:t + 13])))
    print("  decode ...%s[%s]%s..." % (gp.indices_to_translit(plain[lo:t]),
                                       gp.indices_to_translit(plain[t:t + 1]),
                                       gp.indices_to_translit(plain[t + 1:t + 13])))

    # price the options the beam had at that point
    logt = book_logt()
    a, b, cc = plain[t - 3], plain[t - 2], plain[t - 1]
    base = a * N ** 3 + b * N ** 2 + cc * N
    c = C[i]
    print("\n  printed rune here: %s (%d); previous printed: %s"
          % (gp.IDX_TO_TRANS[C[i]], C[i], gp.IDX_TO_TRANS[C[i - 1]] if i else "-"))
    opts = [("one key symbol", (c - K[j]) % N, (j + 1) % len(K)),
            ("two key symbols", (c - K[(j + 1) % len(K)]) % N, (j + 2) % len(K))]
    if c == 0:
        opts.append(("splice (no key, no plaintext)", -1, j))
    for name, x, j2 in opts:
        if x == -1:
            print("   %-28s -> splice, cost -5.6" % name)
        else:
            print("   %-28s -> %s (%2d)  quadgram score %+.3f  %s"
                  % (name, gp.IDX_TO_TRANS[x], x, logt[base + x], "= TRUTH" if x == P[t] else ""))
    json.dump({"splices": used, "runes": len(plain), "blocks": hits(plain, slots), "divergence": t, "printed": i,
               "key_index": j, "options": [[n, int(x)] for n, x, _ in opts]},
              open(os.path.join(HERE, "lane_718_divergence.json"), "w"), indent=1)
    print("\nwrote lane_718_divergence.json")


if __name__ == "__main__":
    main()
