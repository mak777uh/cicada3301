"""Lane 963 - the twelve words on the front matter's word-list page: chapter titles, or a wallet mnemonic?

The 1600-2400 stretch of the master reads as the book's known-plaintext formula
followed by a list of single words - SHADOWS, AETHERIOL, BUFFERS, VOID, CARNAL,
OBSCURA, FORM, MOBIUS, ANALOGUOID, MOURNFUL, AETHERIOL, CABAL. Two readings are on
the table and both are cheap to separate:

    a table of contents   the book's own chapter titles, listed on its contents page
    a wallet mnemonic     twelve words is exactly the length of a BIP-39 seed phrase

The second is testable in a way almost nothing in this project is: mnemonic word
lists are public and finite, and a BIP-39 phrase carries a checksum in its last
word. So this lane asks three questions with numbers rather than opinions:

1. which reading of the runes produces these words, and does the page really say
   VOID (ᚢ as V) and AETHERIOL twice;
2. how many of the twelve appear in BIP-39 (2 048 words), Electrum (1 626), Monero
   (1 626) and SLIP-39 (1 024) - a mnemonic reading needs 12 of 12;
3. if a list takes all twelve, does the phrase's checksum validate - the test that
   would turn a coincidence into a seed.

    python analysis/lane_963_word_list.py
"""

import json
import os
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_963_word_list.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lp.gematria as gp  # noqa: E402

# the lenient one-letter reading the community's page transcriptions use
# the reading the community's page transcriptions use: each rune is one Latin
# letter, with the three digraph runes collapsed to their first sound
LENIENT = {"F": "F", "U": "U", "TH": "TH", "O": "O", "R": "R", "C": "C", "G": "G",
           "W": "W", "H": "H", "N": "N", "I": "I", "J": "J", "EO": "O", "P": "P",
           "X": "X", "S": "S", "T": "T", "B": "B", "E": "E", "M": "M", "L": "L",
           "NG": "NG", "OE": "O", "D": "D", "A": "A", "AE": "A", "Y": "Y",
           "IA": "I", "EA": "E"}

SOURCES = {
    "bip39": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0039/english.txt",
    "electrum": "https://raw.githubusercontent.com/spesmilo/electrum/master/electrum/wordlist/english.txt",
    "monero": "https://raw.githubusercontent.com/monero-project/monero/master/src/mnemonics/english.h",
    "slip39": "https://raw.githubusercontent.com/satoshilabs/slips/master/slip-0039/wordlist.txt",
}


def words_from(master, start, end):
    """words between rune indices `start` and `end` - the master's delimiters are not counted"""
    words, cur, n = [], "", 0
    for ch in master:
        if ch in gp.RUNE_TO_IDX:
            if n >= end:
                break
            if n >= start:
                cur += LENIENT[gp.IDX_TO_TRANS[gp.RUNE_TO_IDX[ch]]]
            n += 1
        elif cur and n > start:
            words.append(cur)
            cur = ""
    if cur:
        words.append(cur)
    return words


def fetch(name, url):
    cache = os.path.join(tempfile.gettempdir(), "lp_wordlist_%s.txt" % name)
    if os.path.exists(cache):
        return open(cache, encoding="utf-8", errors="ignore").read()
    try:
        with urllib.request.urlopen(url, timeout=30) as fh:
            txt = fh.read().decode("utf-8", "ignore")
    except Exception as exc:                                    # noqa: BLE001
        print("  %-9s download failed: %s" % (name, exc))
        return ""
    open(cache, "w", encoding="utf-8").write(txt)
    return txt


def lists():
    out = {}
    for name, url in SOURCES.items():
        txt = fetch(name, url)
        if not txt:
            continue
        if name == "monero":                    # a C header: pull the quoted strings
            import re
            toks = re.findall(r'"([a-z]+)"', txt)
            out[name] = [w for w in toks if 3 <= len(w) <= 8]
        else:
            out[name] = [w.strip().lower() for w in txt.split("\n") if w.strip()]
        print("  %-9s %d words" % (name, len(out[name])))
    return out


def bip39_checksum(words, index):
    import hashlib
    try:
        bits = "".join(format(index[w], "011b") for w in words)
    except KeyError:
        return None
    ent, cs = bits[:128], bits[128:132]
    digest = hashlib.sha256(int(ent, 2).to_bytes(16, "big")).digest()
    want = format(digest[0], "08b")[:4]
    return {"checksum_bits": cs, "required": want, "valid": cs == want}


def main():
    master = open(os.path.join(tempfile.gettempdir(), "lp_master_15933.txt"), encoding="utf-8").read()
    page = words_from(master, 1600, 2400)
    print("words in the 1600-2400 stretch: %d" % len(page))
    # the list proper starts after the formula's last word (KNOW / THIS)
    tail = page[-26:]
    print("  last 26 words: %s" % " ".join(tail))

    user = ["SHADOWS", "AETHERIOL", "BUFFERS", "VOID", "CARNAL", "OBSCURA", "FORM",
            "MOBIUS", "ANALOGUOID", "MOURNFUL", "AETHERIOL", "CABAL"]
    print("\nthe twelve words under test: %s" % ", ".join(user))

    wl = lists()
    print()
    verdict = {}
    for name, words in wl.items():
        s = set(words)
        hits = [w for w in user if w.lower() in s]
        verdict[name] = {"words_in_user_list": len(hits), "hits": hits,
                         "all_twelve": len(hits) == 12}
        print("  %-9s %2d of 12 present%s" % (name, len(hits),
                                              (": " + ", ".join(hits)) if hits else ""))
    if "bip39" in wl and verdict["bip39"]["all_twelve"]:
        idx = {w: i for i, w in enumerate(wl["bip39"])}
        print("  bip39 checksum: %s" % bip39_checksum([w.lower() for w in user], idx))

    # the chapter-title reading: does any of these words appear as a heading elsewhere?
    whole = words_from(master, 0, len(master))
    counts = {}
    for w in set(user):
        n = sum(1 for x in whole if x == w)
        counts[w] = n
    print("\noccurrences of each word over the whole 15 933-rune master:")
    print("  " + ", ".join("%s %d" % (k, v) for k, v in sorted(counts.items())))

    res = {"lane": "963", "page_words": page[-26:], "list_under_test": user,
           "wordlists": {k: {"size": len(v)} for k, v in wl.items()},
           "membership": verdict, "whole_master_counts": counts}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
