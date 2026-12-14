"""Prefix-count word model: the per-letter reward, exposed as an object a beam can call.

lane_724 measured the gap this model opens: on the solved tier 1 the true reading scores -2.88 nats per rune while the same
ciphertext read with every duplication missed scores -6.13 and with a spurious one -6.58. The within-word bigram of lane_721 had
no such gap (0.02 nats), which is why every decoder built on it stalled: the objective, not the search, was flat.

The model is a trie over the 292 514-word lexicon with frequencies as weights. State is the current word prefix; the reward for a
letter is log(count(node + letter) / count(node)). When the letter does not continue the prefix the model may start a new word,
and that is charged, so a decoder cannot escape a bad hypothesis by declaring every rune a one-letter word.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

MAXLEN = 14
BOUNDARY = math.log(0.18)          # charging a word start: 1881 runes of tier 1 hold about 340 words, 1 in 5.5 runes
FLOOR = math.log(1e-9)             # a run of letters that is not a word prefix at all


class Node:
    __slots__ = ("count", "term", "kids")

    def __init__(self):
        self.count = 0.0
        self.term = 0.0
        self.kids = {}


class PrefixModel:
    def __init__(self, vocab, maxlen=MAXLEN, boundary=BOUNDARY):
        self.root = Node()
        self.maxlen = maxlen
        self.boundary = boundary
        for seq, logp in vocab.items():
            w = math.exp(logp)
            node = self.root
            node.count += w
            for k, x in enumerate(seq):
                if k >= maxlen:
                    break
                kid = node.kids.get(x)
                if kid is None:
                    kid = node.kids[x] = Node()
                kid.count += w
                node = kid
            if len(seq) <= maxlen:
                node.term += w              # this run of letters is a whole word, and the model may stop on it

    def node(self, buf):
        node = self.root
        for x in buf:
            kid = node.kids.get(x)
            if kid is None:
                return None
            node = kid
        return node

    def step(self, buf, x):
        """log P(next letter is x | the word so far), from the ratio of word counts on the trie"""
        node = self.node(buf)
        if node is None or node.count <= 0:
            return FLOOR
        kid = node.kids.get(x)
        if kid is None:
            return FLOOR
        return math.log(max(kid.count / node.count, 1e-9))

    def stop(self, buf):
        """log P(the word ends here | the word so far): without it the model can read nonsense and never stop"""
        node = self.node(buf)
        if node is None or node.count <= 0 or node.term <= 0:
            return FLOOR
        return math.log(max(node.term / node.count, 1e-9))


_MODEL = None


def model():
    global _MODEL
    if _MODEL is None:
        import wordscorer as ws
        _MODEL = PrefixModel(ws.vocab())
    return _MODEL
