"""Lane 550: the card-shuffling cipher (Pontifex / Solitaire) - the one classic family the map has no record of.

Why this family and why now.  The additive keystream classes this map has closed leave a narrow shape standing:

  K-EX-01  rules out a uniform i.i.d. pad
  K-EX-02  rules out substitution, Vigenere of every period, autokey, chain addition
  K-EX-12  rules out any keystream whose monogram is that of human-language text, at 23 sigma
  K-EX-13  rules out number-theoretic streams
  the 648-cell generator grid rules out six PRNG families with page-derived seeds
  lane 547/548/548c rule out an unknown primer of length 1-3, a block keyed by another block, and the book's own prose

What survives all of that is a keystream with a *near-uniform monogram but non-i.i.d. adjacent differences* - which is
exactly what a deck-driven stream looks like, because its state is a permutation of the deck rather than a counter.  The
classic member of that class is Schneier's Solitaire (Pontifex), a hand cipher designed to be run with cards, and the
ledger has no record for it at all: zero hits for solitaire, pontifex, deck or card-cipher.

What is read.  A 54-card deck keyed by a passphrase with the standard keying pass, then the standard output cycle: move
joker A down one, joker B down two, triple cut, count cut, take the top card's value as a position and output the card
there, skipping joker outputs.  Two documented conversions from card values to the 29-rune alphabet are read, because the
choice is not part of the cipher: (a) reduce (value - 1) mod 29, biased but the common shortcut, and (b) reject values above
29 and take the next card, which is the unbiased reading.  Both signs.  Each page may start anywhere in the stream, so
every offset inside the first 29 output symbols is searched.

Passphrases are the map's own candidate words - the ones the book prints and the ones the corpus already uses as seeds -
because a hand cipher is keyed by a word a person can remember, not by a 32-bit integer.

Pre-registered.  Gate: the map's cleartext enciphered under one passphrase from the list must come back with that
passphrase ranked first, and any passphrase whose plant fails is dropped from the corpus read.  Bar: a hit is a score
within 0.05 per window of the gate's median.  Anything else is a bounded negative over the passphrases listed and the two
conversions, and the bound is printed into the artifact so it cannot be read as "Solitaire is excluded".
"""
import json
import os
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402

N = 29
JOKER_A, JOKER_B = 53, 54
OUT = os.path.join(HERE, "lane_550_solitaire.json")


# ------------------------------------------------------------------ the cipher
def new_deck():
    return list(range(1, 55))          # 1..52 cards, 53 and 54 the two jokers


def _move_down(deck, card, count):
    i = deck.index(card)
    deck.pop(i)
    j = (i + count) % len(deck)
    deck.insert(j if j != 0 else len(deck), card)
    if j == 0:                          # moved past the bottom: it wraps to just above the last card
        pass


def _triple_cut(deck):
    ia, ib = deck.index(JOKER_A), deck.index(JOKER_B)
    first, second = (ia, ib) if ia < ib else (ib, ia)
    return deck[second + 1:] + deck[first:second + 1] + deck[:first]


def _count_cut(deck, count):
    """the canonical cut: take the top `count` cards and place them just above the bottom card.

    The first version of this was written as a rotation, which collapsed every passphrase into one rotation class - the
    keyed decks differed only by a rotation, the triple cut then removed that rotation, and every passphrase produced the
    same keystream shifted by a few symbols.  The gate caught it: seven passphrases scored identically on the plant.
    """
    count = min(count, 53)
    body, bottom = deck[:-1], deck[-1]
    return body[count:] + body[:count] + [bottom]


def key_deck(passphrase):
    deck = new_deck()
    for ch in passphrase.upper():
        if not ch.isalpha():
            continue
        _move_down(deck, JOKER_A, 1)
        _move_down(deck, JOKER_B, 2)
        deck = _triple_cut(deck)
        deck = _count_cut(deck, (ord(ch) - 64) % 54)
    return deck


def keystream(passphrase, n, conversion="mod"):
    """standard output cycle; returns rune indices 0..28"""
    deck = key_deck(passphrase)
    out = []
    guard = 0
    while len(out) < n and guard < 200 * n + 2000:
        guard += 1
        _move_down(deck, JOKER_A, 1)
        _move_down(deck, JOKER_B, 2)
        deck = _triple_cut(deck)
        top = deck[0]
        deck = _count_cut(deck, top if top <= 52 else 53)
        pos = deck[0]
        if pos > 52:                    # a joker on top: no output this cycle
            continue
        card = deck[pos]                # take the card at that position (1-based on the rest of the deck)
        if card > 52:                   # joker in the output position: no output
            continue
        if conversion == "mod":
            out.append((card - 1) % N)
        else:                           # rejection: skip values that do not fall in the alphabet
            if card <= N:
                out.append(card - 1)
    return np.asarray(out, dtype=np.int64)


# ------------------------------------------------------------------ the read
def score_stream(ct, ks, offsets=29):
    """best quadgram score over the first `offsets` starting points of a sequential keystream, both signs"""
    QLOG = pscreen.mixture()
    n = len(ct)
    best = (-1e30, None, None)
    if len(ks) < n + offsets:
        return best
    wins = sliding_window_view(ks, n)[:offsets]
    for sign in (+1, -1):
        p = (sign * (ct[None, :] - wins)) % N
        idx = p[:, :-3] * N ** 3 + p[:, 1:-2] * N ** 2 + p[:, 2:-1] * N + p[:, 3:]
        sc = QLOG[idx].sum(axis=1) / float(n - 3)
        j = int(np.argmax(sc))
        if sc[j] > best[0]:
            best = (float(sc[j]), j, sign)
    return best


PASSPHRASES = [
    "DIVINITY", "CIRCUMFERENCE", "CICADA", "CICADA3301", "THREETHOUSANDTHREEHUNDREDANDONE", "INSTAR",
    "EMERGENCE", "WISDOM", "THEPRIMES", "PARABLE", "SACRED", "WELCOME", "PILGRIM", "BOOKOFTHETRUTH",
    "THELOSS OFDIVINITY", "KNOWLEDGEFINDYOURTRUTH", "EXPERIENCEYOURDEATH", "SELFRELIANCE",
    "LIBERPRIMUS", "SOLITAIRE", "PONTIFEX",
]


def main():
    QLOG = pscreen.mixture()
    pt = np.asarray(l477.cleartext(2400), dtype=np.int64)[:240]
    out = {"family": "Pontifex/Solitaire over a 54-card deck, 29-rune alphabet", "passphrases": PASSPHRASES,
           "gate": {}, "cells": {}, "coverage": "passphrases listed above, two conversions, both signs, 29 stream offsets"}
    maxn = max(len(v) for v in l520.pages_ct().values())
    need = maxn + 40

    # gate: encipher the known cleartext under a passphrase, then rank every passphrase by score
    gate_pass = "DIVINITY"
    for conv in ("mod", "reject"):
        ks = keystream(gate_pass, len(pt) + 40, conv)
        rec = ks[:len(pt)]
        ct = (pt + rec) % N
        ranked = []
        for cand in PASSPHRASES:
            kk = keystream(cand, len(pt) + 40, conv)
            s = score_stream(ct, kk, offsets=4)
            if s[1] is not None:
                ranked.append((s[0], cand))
        ranked.sort(reverse=True)
        true_first = ranked[0][1] == gate_pass
        out["gate"][conv] = dict(true_rank=[c for _, c in ranked].index(gate_pass) + 1, top=[(round(s, 4), c) for s, c in ranked[:3]],
                                 passed=bool(true_first))
        print("gate %-6s: true passphrase rank %d of %d, top %s" % (conv, out["gate"][conv]["true_rank"], len(ranked),
                                                                   out["gate"][conv]["top"]), flush=True)
    if not all(v["passed"] for v in out["gate"].values()):
        print("\ngate failed - no corpus read is recorded")
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        return 1

    ceiling = float(np.median([v["top"][0][0] for v in out["gate"].values()]))
    out["ceiling"] = round(ceiling, 4)
    out["bar"] = round(ceiling - 0.05, 4)
    print("\nceiling %.4f, bar %.4f\n" % (ceiling, ceiling - 0.05), flush=True)

    streams = {}
    for conv in ("mod", "reject"):
        for p in PASSPHRASES:
            streams[(conv, p)] = keystream(p, need, conv)
    print("keystreams built: %d" % len(streams), flush=True)

    pages = l520.pages_ct()
    best_overall = (-1e30, None)
    for page in sorted(pages):
        ct = np.asarray(pages[page], dtype=np.int64)
        best = (-1e30, None)
        for (conv, p), ks in streams.items():
            s = score_stream(ct, ks)
            if s[1] is not None and s[0] > best[0]:
                best = (s[0], dict(passphrase=p, conversion=conv, offset=s[1], sign=s[2]))
        if best[1] is None:
            continue
        out["cells"][str(page)] = dict(n=int(len(ct)), score=round(best[0], 4), gap=round(ceiling - best[0], 4),
                                       hit=bool(best[0] >= ceiling - 0.05), **best[1])
        if best[0] > best_overall[0]:
            best_overall = (best[0], page)
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        print("page %-2d n=%-3d best %8.4f gap %+.4f (%s/%s off %d sign %+d)"
              % (page, len(ct), best[0], ceiling - best[0], best[1]["passphrase"], best[1]["conversion"],
                 best[1]["offset"], best[1]["sign"]), flush=True)

    rows = list(out["cells"].values())
    out["summary"] = dict(blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=round(min(r["gap"] for r in rows), 4), best_block=best_overall[1],
                          ceiling=round(ceiling, 4), cells=len(rows) * len(streams) * 2 * 29)
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d blocks, %d hits, closest gap %+.4f, %d cells"
          % (len(rows), out["summary"]["hits"], out["summary"]["closest_gap"], out["summary"]["cells"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
