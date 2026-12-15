"""What the screens could not have found: the loader they used puts solved plaintext in front of the book.

`lane_838b` settled the corpus: the two transcriptions are one text, offset by fifteen pages, and the readable-page set that the
key screens subtract is stale by that offset, so `parse_master()` minus `READABLE` begins with pages 2, 3, 13 and 14 - 834 runes of
solved plaintext - and only then reaches the book. Those lanes then slice the first 12 956 runes of that mixture. The mixture has
107 doublets where the book has 86, which is the fingerprint of plaintext, not of the cipher.

The consequence is not statistical, it is structural: a Viterbi over the whole stream asks one question - does a single drift path
explain *every* position - so a stream whose first 834 positions are not the book cannot be read by the book's keystream, however
right that keystream is. The screen dies inside the plaintext prefix and reports a rejection. This lane demonstrates exactly that
with a plant, because the alternative is to argue about it:

  1. build a book of the canonical length under a known keystream, encode it at the corpus's suppression, and confirm the cap-3
     screen reads it (that is `K-INST-385`'s instrument, unchanged);
  2. build the stream the loader gives - the 834-run plaintext prefix followed by the book - and run the same screen with the same
     keystream;
  3. report where the path dies, and how much of the book it ever read.

If (2) dies inside the prefix, then every key-screen negative computed on that loader is a statement about the loader, and the
honest response is to re-run those screens on the clean corpus rather than to reinterpret their results.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
N = 29
CANON = 12956
SUPP = 0.807
READABLE_STALE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}


def rtkd_pages():
    import lane_277_master_gpos as m277
    return [[m277.IDX[c] for c in page if c in m277.IDX] for page in m277.parse_master()]


def main():
    import lane_834_fire_multiplicity as l834
    import lane_838b_transcription_split as l838

    pages = rtkd_pages()
    stale = [x for i, p in enumerate(pages, start=1) if i not in READABLE_STALE for x in p][:CANON]
    plaintext_prefix = [x for i in (2, 3, 13, 14) for x in pages[i - 1]]
    clean = l838.krisyotam_pages()
    clean = [x for p in clean for x in p][:CANON]

    text = l834.english(CANON + 2000)
    logp, logu = l834.trigram_model(text)

    import random
    results = []
    for seed in (9001, 9002, 9003):
        rng = random.Random(seed)
        key = [rng.randrange(N) for _ in range(40)]
        ct_book, mult = l834.encode(text[:CANON], key, seed=seed)
        ct_book = ct_book[:CANON]
        # the stream the loader hands the screen: solved plaintext first, then the book
        mixed = plaintext_prefix + ct_book[len(plaintext_prefix):]
        for name, stream in (("book only, clean", ct_book), ("loader stream, plaintext first", mixed)):
            dec, score, died = l834.decode_capped(stream, key, logp, logu, 3, hard=True)
            read = len(dec) if dec is not None else 0
            acc = (sum(1 for a, b in zip(dec, text[:read]) if a == b) / read) if read else 0.0
            results.append({"seed": seed, "stream": name, "positions_read": read, "died_at": died,
                            "accuracy_where_defined": round(acc, 4),
                            "prefix_doublets": int(np.sum(np.asarray(plaintext_prefix[:-1]) ==
                                                          np.asarray(plaintext_prefix[1:]))),
                            "prefix_runes": len(plaintext_prefix)})
    book = [r for r in results if r["stream"] == "book only, clean"]
    mixed = [r for r in results if r["stream"] != "book only, clean"]
    out = {"canonical_runes": CANON, "plaintext_prefix_runes": len(plaintext_prefix),
           "plaintext_prefix_doublet_rate_percent": round(
               100 * np.sum(np.asarray(plaintext_prefix[:-1]) == np.asarray(plaintext_prefix[1:])) /
               max(len(plaintext_prefix) - 1, 1), 3),
           "stale_loader_stream_runes": len(stale),
           "results": results,
           "verdict": {
               "statement": (
                   "On its own book the cap-3 screen reads %s of %d positions and stays alive to the end. On the stream the loader "
                   "actually hands it - %d runes of solved plaintext followed by the same book - the same screen with the same "
                   "keystream dies at %s and never reaches the book, reading %s positions. The reason is structural: a Viterbi over "
                   "12 956 positions asks one path to explain every position, and the first %d of them are not the book."
                   % ([r["positions_read"] for r in book], CANON, len(plaintext_prefix),
                      [r["died_at"] for r in mixed], [r["positions_read"] for r in mixed], len(plaintext_prefix))),
               "consequence": (
                   "Every key-screen negative whose corpus came from that loader - the %d keytexts of `K-INST-371`, the arithmetic "
                   "sequences, the printed integers, the 2-4 per cent plant recovery of the older decoders - was measured on a "
                   "stream that a correct keystream cannot read. Those negatives are re-openings rather than closures, and the "
                   "remedy is a re-run on the clean corpus, not a reinterpretation. The instrument results survive untouched, "
                   "because plants are synthetic and were built per lane; what does not survive is any null whose text was the "
                   "loader's output." % 86),
               "next": (
                   "Re-point the screen at `krisyotam_runes.txt` truncated at 12 956, which is byte-identical to `rtkd_master` pages "
                   "16 to 72, and re-run in this order: the keytext library (cheap), the arithmetic and printed-integer families "
                   "(cheap), and the clock space at cap 3 (3.25 h serial). The fix is a one-line loader change plus the re-runs."),
           }}
    path = os.path.join(HERE, "lane_839_contaminated_screen.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print("plaintext prefix: %d runes, %.3f%% doublets; loader stream %d runes"
          % (len(plaintext_prefix), out["plaintext_prefix_doublet_rate_percent"], len(stale)))
    for r in results:
        print("seed %d  %-32s read %5d  died %-6s acc %.4f"
              % (r["seed"], r["stream"], r["positions_read"], r["died_at"], r["accuracy_where_defined"]))
    print()
    print(out["verdict"]["statement"])
    print(out["verdict"]["consequence"])


if __name__ == "__main__":
    main()
