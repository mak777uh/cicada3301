"""A prefix-count word model, scored per letter: the sharp statistic the bigram was not.

lane_723 measured the within-word bigram's ability to see a missed duplication: AUC 0.42-0.52, mean gain 0.02 nats per rune. That is
blind, and it explains every failed decoder without needing a new one - the search was not the problem, the objective was flat.

What is sharp is the count on a node of the word trie: after a real four-letter prefix, the probability that the next letter is the
one you guessed is a ratio of word counts, so a wrong letter is often an event of probability below 1e-3, and the punishment arrives
on that letter - immediately, which is the property K-INST-289 needed and the word-level score lacked. Backing off by suffix lets
the model run without knowing where the words begin and end: the state is the longest suffix of the run so far that is still a node
of the trie.

This lane is the measurement first. Using the same supervised harness as lane_723 - the published phase of the solved tier 1, 50
true duplications, two error directions - it asks whether this statistic separates. Only if the AUC is near one is a decoder worth
writing, and then the same function becomes its per-rune reward.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_721_word_bigram import bigram  # noqa: E402
from lane_723_separation import cipher, plain, ph, skips, dups_sorted, key  # noqa: E402

N = 29
FLOOR = math.log(1e-6)


class Node:
    __slots__ = ("count", "kids")

    def __init__(self):
        self.count = 0.0
        self.kids = {}


def build_trie(vocab, maxlen=12):
    root = Node()
    for seq, logp in vocab.items():
        w = math.exp(logp)
        node = root
        node.count += w
        for k, x in enumerate(seq):
            if k >= maxlen:
                break
            kid = node.kids.get(x)
            if kid is None:
                kid = node.kids[x] = Node()
            kid.count += w
            node = kid
    return root


def score_path(letters, root, reset_cost=0.0):
    """per-position log P(letter | trie state), where the state falls back to the longest suffix that is a node"""
    logs = []
    buf = []
    nodes = [root]                      # nodes[k] is the node reached by the last k letters of buf
    for x in letters:
        nxt = nodes[-1].kids.get(x) if nodes else None
        if nxt is not None and nodes[-1].count > 0:
            p = max(nxt.count / nodes[-1].count, 1e-6)
            nodes = nodes + [nxt]
            buf = buf + [x]
        else:
            # the letter does not continue the current prefix: treat it as a word start and back off through suffixes
            done = False
            for cut in range(len(buf) - 1, -1, -1):
                node = root
                ok = True
                for y in buf[len(buf) - cut:]:
                    kid = node.kids.get(y)
                    if kid is None:
                        ok = False
                        break
                    node = kid
                if not ok:
                    continue
                kid = node.kids.get(x)
                if kid is not None and node.count > 0:
                    p = max(kid.count / node.count, 1e-6)
                    buf = buf[len(buf) - cut:] + [x]
                    nodes = None
                    done = True
                    break
            if not done:
                p = 1e-6
                buf = [x]
                nodes = None
        logs.append(math.log(p) + reset_cost)
        if nodes is None:
            # rebuild the node stack from buf
            nodes = [root]
            for y in buf:
                kid = nodes[-1].kids.get(y)
                if kid is None:
                    break
                nodes.append(kid)
        if len(buf) > 12:
            buf = buf[-12:]
            nodes = nodes[-13:] if len(nodes) > 13 else nodes
    return logs


def window_delta(sc_alt, sc_truth, L, positions):
    out = []
    for p in positions:
        if p + L > len(sc_truth) or p < 1:
            continue
        out.append(sum(sc_truth[p:p + L]) - sum(sc_alt[p:p + L]))
    return out


def auc(pos, neg):
    pos, neg = np.array(pos, float), np.array(neg, float)
    if not len(pos) or not len(neg):
        return float("nan")
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def alt_path(lag, lead):
    """the same ciphertext read with every duplication missed, or with one spurious duplication at every position"""
    csum = np.cumsum([1 if j in dups_sorted else 0 for j in range(len(plain))])
    out = []
    for j in range(len(plain)):
        base = (ph[j] + skips.get(j, 0)) % 8
        shift = int(csum[j - 1]) if j else 0
        if lag:
            base = (base - shift) % 8
        elif lead:
            base = (base + 1) % 8
        out.append((cipher[j] - key[base]) % N)
    return out


def main():
    import wordscorer as ws
    vocab = ws.vocab()
    root = build_trie(vocab)
    print("trie: %d letters at the root's children" % len(root.kids))
    truth = list(plain)
    miss, extra = alt_path(True, False), alt_path(False, True)
    print("truth head : %s" % gp.indices_to_translit(truth[:48]))
    print("miss  head : %s" % gp.indices_to_translit(miss[:48]))
    st = score_path(truth, root)
    sm = score_path(miss, root)
    se = score_path(extra, root)
    print("truth mean per rune %.3f | missed %.3f | spurious %.3f"
          % (np.mean(st), np.mean(sm), np.mean(se)))
    far = [j for j in range(1, len(truth) - 8) if j not in set(dups_sorted) and not any(0 < j - d <= 3 for d in dups_sorted)]
    table = {}
    for L in (4, 8, 12, 24):
        rows = {}
        for name, sa in (("missed", sm), ("spurious", se)):
            pos, neg = window_delta(sa, st, L, dups_sorted), window_delta(sa, st, L, far)
            rows[name] = {"true_mean": float(np.mean(pos)), "false_mean": float(np.mean(neg)), "auc": auc(pos, neg),
                          "per_rune_true": float(np.mean(pos) / L), "per_rune_false": float(np.mean(neg) / L)}
            print("L=%2d %-8s: true %+8.2f (%+6.3f/rune)  false %+8.2f (%+6.3f/rune)  AUC %.3f"
                  % (L, name, rows[name]["true_mean"], rows[name]["per_rune_true"],
                     rows[name]["false_mean"], rows[name]["per_rune_false"], rows[name]["auc"]), flush=True)
        table["L%d" % L] = rows
    json.dump(table, open(os.path.join(HERE, "lane_724_prefix_separation.json"), "w"), indent=1)
    print("\nwrote lane_724_prefix_separation.json")


if __name__ == "__main__":
    main()
