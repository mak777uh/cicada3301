"""Lane 959 - the book's last unsolved page, which this ledger had filed as plaintext.

`K-EXT-61` records that "the master's 180-rune tail is plain English in runes".
Half of it is not. The 180 runes split at a clean boundary: the first 85 are
ciphertext-class runes - all 29 symbols, two adjacent repeats where the uniform
expectation is 2.9, IoC 0.942 against the corpus's 1.000 - wrapping the book's
five-line hex block, and only the 95 after them are the PARABLE page's English
("PARABLE. LIKE THE INSTAR TUNNELLING TO THE SURFACE. WE MUST SHED OUR OWN
CIRCUMFERENCES ...").

Two errors were hiding in this, and both are ours.

1. **A boundary counted as a text.** The 2 797 + 12 956 + 180 bookkeeping put
   everything past the corpus into one "suffix" and read it once, from its
   English end. The 85 runes before the hex block were never scored separately,
   so a whole page of ciphertext-class material has never been in any statistic
   this ledger reports.
2. **A channel never read.** The pipeline keeps only runes: 903 characters of the
   master are silently dropped, of which 539 are digits and 340 Latin letters. The
   five-line hex block sits in that hole, and the runes on either side of it have
   been silently stitched together by every lane that ever loaded the master. The
   block itself is the book's most quoted string - "within the deep web there
   exists a page that hashes to 36367763 ... b4" - and is well documented in this
   repo; what was not documented is that its surroundings are unsolved runes.

So this lane measures the fragment as what it is - a candidate 86th page, outside
the canonical corpus by the transcription's own page split - and reports what
changes if it is counted:

    IoC, monogram chi2, doublets, distinct symbols, for the fragment, the corpus
    and the PARABLE page side by side;
    the same three statistics for 10 000 random 85-rune windows of the corpus and
    of the PARABLE page, so the fragment is placed against both populations;
    the non-rune channel enumerated by type, so the size of the blind spot is a
    number rather than an assumption.

    python analysis/lane_959_suffix_fragment.py
"""

import collections
import json
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_959_suffix_fragment.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402

N = 29
SEED = 20260104


def profile(a):
    a = np.asarray(a, dtype=np.int64)
    c = np.bincount(a, minlength=N).astype(float)
    n = len(a)
    ioc = float((c * (c - 1)).sum() / (n * (n - 1))) * N
    mono = float(((c - n / N) ** 2 / (n / N)).sum())
    return {"runes": int(n), "ioc_x29": round(ioc, 3), "monogram_chi2": round(mono, 1),
            "doublets": int((a[1:] == a[:-1]).sum()), "distinct": int((c > 0).sum())}


def windows(pool, width, count, rng):
    starts = rng.integers(0, len(pool) - width, count)
    out = {"ioc_x29": [], "monogram_chi2": [], "doublets": []}
    for s in starts:
        p = profile(pool[s:s + width])
        for k in out:
            out[k].append(p[k])
    return {k: (round(float(np.mean(v)), 3), round(float(np.std(v)), 3)) for k, v in out.items()}


def non_rune_channel():
    txt = open(os.path.join(tempfile.gettempdir(), "lp_master_15933.txt"), encoding="utf-8").read()
    keep = set(cc.IDX) | set(" -./\n\r\t%&$§:")   # the transcription's own delimiter vocabulary
    dropped = collections.Counter(ch for ch in txt if ch not in keep)
    digits = sum(k for ch, k in dropped.items() if ch.isdigit())
    letters = sum(k for ch, k in dropped.items() if ch.isalpha())
    runs, cur = [], []
    for ch in txt:
        if ch not in keep:
            cur.append(ch)
        elif cur:
            runs.append("".join(cur))
            cur = []
    if cur:
        runs.append("".join(cur))
    hexruns = [r for r in runs if len(r) > 20]
    return {"dropped_total": int(sum(dropped.values())), "digits": int(digits),
            "latin_letters": int(letters),
            "structural_punctuation": int(sum(dropped.values()) - digits - letters),
            "long_runs": hexruns}


def main():
    rng = np.random.default_rng(SEED)
    m = D.master_runes()
    corpus = m[2797:15753]
    frag = m[15753:15753 + 85]
    parable = m[15753 + 85:15933]
    print("the last three stretches of the master:")
    rows = {}
    for label, a in (("corpus (unsolved, canonical)", corpus),
                     ("fragment (85, new)", frag),
                     ("PARABLE page (95, plain)", parable)):
        rows[label] = profile(a)
        p = rows[label]
        print("  %-28s n=%5d  IoCx29 %.3f  chi2 %6.1f  doublets %3d  distinct %2d" % (
            label, p["runes"], p["ioc_x29"], p["monogram_chi2"], p["doublets"], p["distinct"]))

    print("\nwhere the fragment sits, against 10 000 random 85-rune windows:")
    ref = {"corpus": windows(corpus, 85, 10000, rng),
           "parable": windows(parable, 85, 10000, rng)}
    for k, v in ref.items():
        print("  %-8s window mean+-sd: IoCx29 %.3f+-%.3f  chi2 %.1f+-%.1f  doublets %.2f+-%.2f" % (
            k, v["ioc_x29"][0], v["ioc_x29"][1], v["monogram_chi2"][0], v["monogram_chi2"][1],
            v["doublets"][0], v["doublets"][1]))
    p = rows["fragment (85, new)"]
    z = {}
    for k in ("ioc_x29", "monogram_chi2", "doublets"):
        mu, sd = ref["corpus"][k]
        z["corpus:" + k] = round(float((p[k] - mu) / sd), 2) if sd else None
        mu, sd = ref["parable"][k]
        z["parable:" + k] = round(float((p[k] - mu) / sd), 2) if sd else None
    print("  fragment z-scores: " + ", ".join("%s %+.1f" % (k, v) for k, v in z.items() if v is not None))

    combined = np.concatenate([corpus, frag])
    print("\nif the fragment is counted as corpus:")
    pc = profile(combined)
    print("  unsolved material %d runes (was %d), IoCx29 %.4f (was %.4f), doublets %d in %d (%.5f, was %.5f)" % (
        pc["runes"], rows["corpus (unsolved, canonical)"]["runes"], pc["ioc_x29"],
        rows["corpus (unsolved, canonical)"]["ioc_x29"], pc["doublets"], pc["runes"] - 1,
        pc["doublets"] / (pc["runes"] - 1), 86 / 12955))

    chan = non_rune_channel()
    print("\nthe non-rune channel this pipeline drops: %d characters - %d digits and %d Latin letters "
          "outside the transcription's delimiter vocabulary, plus %d marks of punctuation"
          % (chan["dropped_total"], chan["digits"], chan["latin_letters"],
             chan["structural_punctuation"]))
    print("  runs longer than 20 characters: %d" % len(chan["long_runs"]))
    for r in chan["long_runs"]:
        print("    %r" % r)

    res = {"lane": "959", "profiles": rows, "window_reference": ref, "z_scores": z,
           "combined_if_counted": pc, "non_rune_channel": chan,
           "parable_head": "".join(cc.RUNES[t] for t in parable[:40]),
           "fragment_head": "".join(cc.RUNES[t] for t in frag[:40])}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
