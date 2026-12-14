"""What spends the 51 extra key symbols: punctuation in the maker's source, tested against the book.

The extras are free of any ciphertext condition, they number 51 over 1 881 runes, and their mean gap is 39 runes - which is
about a sentence. If the maker enciphered his text with its punctuation still in it and then stripped the punctuation from the
plaintext he committed, every mark would have consumed one key symbol and left no visible trace: exactly one extra advance, with
no ciphertext cause, at the end of every sentence. That is a testable claim rather than a guess, because the book is identified
(tier 1 begins at offset 408) and its punctuation is where it always was. The plaintext is aligned to the book by longest
matching blocks - the maker swapped and dropped words, so the alignment is not the identity - and every one of the 51 extras is
then asked one question: does a full stop (or a comma, or a paragraph break) sit at that point of the source?
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_708_key_stream import walk  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
BOOK = os.path.join(ROOT, "data", "wells_time_machine.txt")


def book_with_marks(path=BOOK):
    """rune indices of the book, plus which mark (if any) precedes each rune in the source"""
    txt = open(path, encoding="utf-8", errors="ignore").read()
    a, b = txt.find("*** START OF"), txt.find("*** END OF")
    body = txt[a:b] if a >= 0 and b > a else txt
    up = body.upper()
    runes, before = [], []
    pending = ""
    i = 0
    while i < len(body):
        ch = body[i]
        hit = None
        for t, v in gp._TRANS_SORTED:
            if up.startswith(t, i):
                hit = (v, len(t))
                break
        if hit:
            runes.append(hit[0])
            before.append(pending)
            pending = ""
            i += hit[1]
            continue
        if ch in ".!?;:,%":
            pending = pending or ch
        i += 1
    return runes, before


def main():
    extra, keystream, P = walk()
    S, marks = book_with_marks()
    print("book: %d runes; plaintext %d; extras %d" % (len(S), len(P), len(extra)))

    a = next(i for i in range(len(S) - 20) if S[i:i + 20] == P[:20])
    print("tier 1 starts at book rune %d" % a)
    seg_start = a
    seg_end = min(len(S), seg_start + len(P) + 400)
    p2s = {}
    i, b = 0, seg_start
    while i < len(P) and b < seg_end:
        if S[b] == P[i]:
            p2s[i] = b
            i += 1
            b += 1
            continue
        ahead = next((d for d in range(1, 41) if b + d < len(S) and S[b + d] == P[i]), None)
        if ahead is not None:
            b += ahead                       # the maker dropped runes of the source here
        else:
            i += 1                           # the maker added a rune here
    print("aligned plaintext runes: %d of %d (%.1f %%)" % (len(p2s), len(P), 100.0 * len(p2s) / len(P)))

    def marks_at(t, radius=1):
        """marks found in the source within a few runes of this plaintext position"""
        out = set()
        for d in range(-radius, radius + 1):
            b = p2s.get(t + d)
            if b is not None and b < len(marks) and marks[b]:
                out.add(marks[b])
        return out

    hits = {m: 0 for m in ".!?;:,%"}
    per_extra = []
    for t in extra:
        got = marks_at(t)
        per_extra.append({"t": t, "marks": sorted(got)})
        for m in got:
            hits[m] += 1

    base = {m: 0 for m in ".!?;:,%"}
    for t in range(len(P)):
        for m in marks_at(t):
            base[m] += 1
    print("\nmarks at the 51 extra positions, and how often the same mark appears anywhere in the aligned text:")
    for m in hits:
        expect = 51.0 * base[m] / max(1, len(P))
        print("  %-2s at %2d of 51 extras; present at %4d of %d positions (chance %.1f)"
              % (m, hits[m], base[m], len(P), expect))
    print("\nfirst 12 extras with the marks found near them:")
    for rec in per_extra[:12]:
        print("  t=%4d %s" % (rec["t"], rec["marks"] or "-"))
    out = {"extras": per_extra, "hits": hits, "base": base, "aligned": len(p2s), "book_start": a}
    json.dump(out, open(os.path.join(HERE, "lane_710_punct_test.json"), "w"), indent=1)
    print("\nwrote lane_710_punct_test.json")


if __name__ == "__main__":
    main()
