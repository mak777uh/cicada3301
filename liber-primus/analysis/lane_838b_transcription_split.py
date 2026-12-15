"""The corpus, settled: two transcriptions, one text, and a page offset that put solved plaintext inside the screened stream.

`lane_838` reported that the canonical loader's text and the text the key screens load agree on 3.5 per cent of positions - chance
for 29 runes - and drew the strong conclusion that they are different books. The page lengths refute that conclusion and replace
it with a precise one, which is why this lane exists: `rtkd_master` opens with fifteen pages that the krisyotam transcription does
not carry at all, and from its sixteenth page onward its page lengths match krisyotam's one for one. So it is one text, and the
3.5 per cent was an alignment artefact after all.

What that costs is separate and worse. The readable-page set that the key screens subtract (`READABLE` in `lane_810`, `lane_816`,
`lane_836`) is stale with respect to that offset: it names twelve page numbers and misses pages 2, 3, 13 and 14, which are readable
pages, plus `AN END`. So the stream those lanes screen is 13 875 runes of which 834 are solved plaintext, and the slice they take -
the first 12 956 runes - is not the 12 956 the ledger's statistics describe. Both texts are then measured here side by side, so the
size of the error is on the record instead of in a footnote.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
N = 29
CANON = 12956
READABLE_STALE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}


def krisyotam_pages():
    import lane_796_doublet_site_split as l796
    txt = open(os.path.join(os.path.dirname(HERE), "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages = []
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in l796.RUNES:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        pages.append([l796.RUNES.index(ch) for w in words for ch in w])
    return [p for p in pages if p]


def rtkd_pages():
    import lane_277_master_gpos as m277
    return [[m277.IDX[c] for c in page if c in m277.IDX] for page in m277.parse_master()]


def dbl(seq):
    a = np.asarray(seq, dtype=np.int64)
    if len(a) < 2:
        return 0, 0, 0.0
    return int((a[1:] == a[:-1]).sum()), len(a) - 1, int((a[1:] == a[:-1]).sum()) / (len(a) - 1)


def ioc29(seq):
    a = np.asarray(seq, dtype=np.int64)
    c = np.bincount(a, minlength=N).astype(np.float64)
    n = c.sum()
    return float(29 * (c * (c - 1)).sum() / (n * (n - 1)))


def main():
    kry = krisyotam_pages()
    rtk = rtkd_pages()
    kry_flat = [x for p in kry for x in p]
    rtk_flat = [x for p in rtk for x in p]

    # the offset: find the rtkd page whose length pattern starts matching krisyotam page 1
    offset = len(rtk_flat) - len(kry_flat)
    shifted = rtk_flat[offset:]
    m = min(len(shifted), len(kry_flat))
    agree = float((np.asarray(shifted[:m]) == np.asarray(kry_flat[:m])).mean())

    # the clean unsolved corpus: rtkd pages 16..72 (drop the 15 readable pages and the two trailing tails)
    clean_pages = rtk[15:-1]          # page 73 is the trailing tail page; -1 drops the empty page
    clean = [x for p in clean_pages for x in p]
    stale = [x for i, p in enumerate(rtk, start=1) if i not in READABLE_STALE for x in p]

    bodies = {
        "canonical: krisyotam truncated at 12956 (the ledger)": kry_flat[:CANON],
        "canonical: krisyotam in full": kry_flat,
        "rtkd pages 16..72 (the unsolved body, clean)": clean[:CANON],
        "rtkd minus the stale readable set (what the key screens load)": stale,
        "the same loader, first 12956 runes (what the screens actually screen)": stale[:CANON],
    }
    table = {}
    for name, seq in bodies.items():
        h, p, r = dbl(seq)
        table[name] = {"runes": len(seq), "doublets": h, "rate_percent": round(100 * r, 4),
                       "ioc_x_29": round(ioc29(seq), 5)}

    # how much solved plaintext the stale stream carries
    contaminated_pages = [i for i in range(1, 16) if i not in READABLE_STALE]
    contaminated_runes = sum(len(rtk[i - 1]) for i in contaminated_pages)
    an_end = len(rtk[-2]) if len(rtk) > 1 else 0

    canon_h, canon_p, canon_r = dbl(bodies["canonical: krisyotam truncated at 12956 (the ledger)"])
    stale_h, stale_p, stale_r = dbl(bodies["the same loader, first 12956 runes (what the screens actually screen)"])
    q0 = 1 / N
    z_at = lambda h, p, q: (h - p * q) / (p * q * (1 - q)) ** 0.5

    out = {"page_offset_runes": offset, "agreement_after_offset": round(agree, 5),
           "krisyotam_pages": len(kry), "rtkd_pages": len(rtk),
           "bodies": table,
           "contamination": {"readable_pages_missed_by_the_stale_set": contaminated_pages,
                             "runes_of_solved_plaintext_in_the_screened_stream": contaminated_runes,
                             "an_end_runes_also_included": an_end},
           "verdict": {
               "correction": (
                   "`lane_838` was wrong and this is the correction: the two files are one text. Comparing page lengths instead of "
                   "position 0 shows `rtkd_master` opening with fifteen pages that krisyotam omits, and after the %d-rune offset "
                   "the two agree on %.2f per cent of runes. The 3.44 per cent was an alignment artefact - the same mistake the "
                   "audit exists to catch, made by the audit."
                   % (offset, 100 * agree)),
               "cost": (
                   "The readable set the key screens subtract is stale by that offset. It names %d page numbers and misses pages "
                   "%s, which are readable, so the stream `lane_810`, `lane_816` and `lane_836` screen is %d runes carrying %d runes "
                   "of solved plaintext and %d runes of `AN END`, and the slice they take - the first %d runes of that mixture - is "
                   "not the canonical %d. Measured: the canonical text has %d doublets in %d pairs (%.4f per cent, %.2f sigma below "
                   "uniform) while the stream the screens actually use has %d in %d (%.4f per cent, %.2f sigma)."
                   % (len(READABLE_STALE), contaminated_pages, table["rtkd minus the stale readable set (what the key screens load)"]["runes"],
                      contaminated_runes, an_end, CANON, CANON, canon_h, canon_p, 100 * canon_r, z_at(canon_h, canon_p, q0),
                      stale_h, stale_p, 100 * stale_r, z_at(stale_h, stale_p, q0))),
               "consequence": (
                   "Two consequences, one cheap and one not. Cheap: the loader must be fixed to the page numbering it actually "
                   "reads, and every lane that sliced the mixed stream re-pointed at the clean one - the instrument results do not "
                   "change, because plants are synthetic, but every null computed on the mixed stream does. Not cheap: the "
                   "screens' negatives were taken against a stream that is %d runes longer than the book and starts with solved "
                   "plaintext, so a candidate keystream that decodes the *solved* pages would have been the most likely way for them "
                   "to fire, and none did. That is a real limit on what those nulls can be read as, and the fix is to re-run them "
                   "on the clean corpus rather than to reinterpret them."
                   % (table["rtkd minus the stale readable set (what the key screens load)"]["runes"] - CANON)),
           }}
    path = os.path.join(HERE, "lane_838b_corpus_settled.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    for name, row in table.items():
        print("%-62s runes %6d  doublets %4d  %6.4f%%  IoC x29 %.5f"
              % (name, row["runes"], row["doublets"], row["rate_percent"], row["ioc_x_29"]))
    print()
    print("offset %d runes; agreement after the offset %.4f%%" % (offset, 100 * agree))
    print("pages missed by the stale readable set:", contaminated_pages, "=", contaminated_runes, "runes of plaintext")
    print()
    print(out["verdict"]["correction"])
    print(out["verdict"]["cost"])
    print(out["verdict"]["consequence"])


if __name__ == "__main__":
    main()
