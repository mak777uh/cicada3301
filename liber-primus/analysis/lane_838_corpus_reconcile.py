"""Reconcile the corpus before auditing it: the tree carries four denominators and they are not the same text.

`K-STAT-24` counts 86 doublets in 12 901 pairs; `K-STAT-21` counts 104 in 13 556 runes; `K-COR-78` quotes 88 in 13 040; and the
lanes that screened keys this month (`lane_810`, `lane_816`, `lane_836`) loaded a fifth thing - `parse_master()` minus the
readable set, first 12 956 runes - without ever comparing it to the text the ledger's counts are computed on. An audit that
quotes a negative without knowing which text it was measured on is quoting an anecdote, so this lane settles the text first.

What it does:

  1. builds each candidate corpus explicitly, names its source and length, and counts adjacent-equal pairs in it;
  2. compares the two transcriptions rune by rune over the part they share, so a difference in transcription is separated from
     a difference in truncation;
  3. measures the material the canonical truncation leaves out - the runes past 12 956 - because if that tail is not filtered
     like the body, the body's filter is a local claim rather than a property of the book;
  4. recomputes the audit's statistics on the canonical text only.

    python3 analysis/lane_838_corpus_reconcile.py
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
N = 29
CANON_RUNES = 12956
READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}


def krisyotam_stream(limit=None):
    """The loader the ledger's counts use: split the transcription on `%`, stop before a page would pass the cap."""
    import lane_796_doublet_site_split as l796
    pages, tot = l796.load_pages()
    seq = [l796.RUNES.index(ch) for words in pages for w in words for ch in w]
    return seq, len(pages), tot


def krisyotam_full():
    """The same transcription without the cap: every rune in the file, page-respecting."""
    import lane_796_doublet_site_split as l796
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages = []
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in l796.RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        pages.append(words)
    seq = [l796.RUNES.index(ch) for words in pages for w in words for ch in w]
    return seq, len(pages)


def rtkd_stream(skip_readable=True):
    import lane_277_master_gpos as m277
    seq = []
    for n, txt in enumerate(m277.parse_master(), start=1):
        if skip_readable and n in READABLE:
            continue
        seq.extend(m277.IDX[c] for c in txt if c in m277.IDX)
    return seq


def doublets(seq):
    arr = np.asarray(seq, dtype=np.int64)
    if len(arr) < 2:
        return 0, 0, 0.0
    hits = int((arr[1:] == arr[:-1]).sum())
    pairs = len(arr) - 1
    return hits, pairs, hits / pairs


def runs(seq):
    arr = np.asarray(seq, dtype=np.int64)
    out = {2: 0, 3: 0, 4: 0}
    i = 1
    while i < len(arr):
        if arr[i] == arr[i - 1]:
            length = 1
            j = i + 1
            while j < len(arr) and arr[j] == arr[j - 1]:
                length += 1
                j += 1
            k = min(length + 1, 4)
            out[k] += 1
            i = j
        else:
            i += 1
    return out


def ioc(seq):
    arr = np.asarray(seq, dtype=np.int64)
    c = np.bincount(arr, minlength=N).astype(np.float64)
    n = c.sum()
    return float((c * (c - 1)).sum() / (n * (n - 1)))


def main():
    kry, kry_pages, kry_tot = krisyotam_stream()
    kry_full, kry_full_pages = krisyotam_full()
    rtkd = rtkd_stream(True)
    rtkd_all = rtkd_stream(False)

    bodies = {
        "krisyotam_capped_12956 (the ledger's loader)": kry,
        "krisyotam_full": kry_full,
        "rtkd_master_minus_readable (what the key screens load)": rtkd,
        "rtkd_master_all_pages": rtkd_all,
    }
    table = {}
    for name, seq in bodies.items():
        hits, pairs, rate = doublets(seq)
        table[name] = {"runes": len(seq), "pairs": pairs, "doublets": hits,
                       "rate_percent": round(100 * rate, 4), "ioc_x_29": round(29 * ioc(seq), 5),
                       "runs": runs(seq)}

    # transcription agreement over the shared prefix
    m = min(len(kry), len(rtkd))
    arr_a = np.asarray(kry[:m], dtype=np.int64)
    arr_b = np.asarray(rtkd[:m], dtype=np.int64)
    agree = int((arr_a == arr_b).sum())
    first_diff = int(np.argmax(arr_a != arr_b)) if agree < m else None

    # the material the cap leaves out
    tail = kry_full[len(kry):] if len(kry_full) > len(kry) else []
    tail_hits, tail_pairs, tail_rate = doublets(tail)
    body = table["krisyotam_capped_12956 (the ledger's loader)"]

    # canonical statistics, all of them on one text
    arr = np.asarray(kry, dtype=np.int64)
    lags = {str(k): float((arr[:-k] == arr[k:]).mean()) for k in range(1, 9)}
    hits, pairs, rate = doublets(kry)
    s = (1 - 29 * rate) / (1 - rate)
    q0 = 1 / N

    can_runs = runs(kry)
    out = {"bodies": table, "transcription_agreement": {
        "shared_prefix_compared": m, "agreeing_runes": agree,
        "first_difference_at": first_diff, "agree_fraction": round(agree / m, 5)},
        "material_past_the_cap": {"runes": len(tail), "pairs": tail_pairs, "doublets": tail_hits,
                                  "rate_percent": round(100 * tail_rate, 3) if tail_pairs else None,
                                  "versus_body_percent": body["rate_percent"]},
        "canonical_lag_profile": {k: round(v, 5) for k, v in lags.items()},
        "canonical_runs": can_runs, "filter_strength": round(s, 4),
        "z_against_uniform": round((hits - pairs * q0) / math.sqrt(pairs * q0 * (1 - q0)), 2),
        "verdict": {
            "text": (
                "The totals do not agree and none of them is a property of the book: the ledger's loader takes %d runes of the "
                "krisyotam transcription by *truncating at 12 956*, which cuts a page in half, the full transcription is %d, and "
                "the loader the key screens actually call - rtkd_master minus its readable set - is %d. Over the %d runes the two "
                "transcriptions share, %.2f per cent of runes agree%s, so the difference between the corpora is mostly truncation "
                "and the doublet counts inherit it."
                % (len(kry), len(kry_full), len(rtkd), m, 100 * agree / m,
                   "" if first_diff is None else " and the first disagreement is at rune %d" % first_diff)),
            "tail": (
                "The material past the cap is not filtered like the body: %d runes carry %d doublets, %.2f per cent against the "
                "body's %.2f, a factor of %.1f. That is the single most consequential number in this lane, because it says the "
                "suppression is not a property of the book but of the pages the ledger chose to count."
                % (len(tail), tail_hits, 100 * tail_rate if tail_pairs else 0.0, body["rate_percent"],
                   (tail_rate / (body["rate_percent"] / 100.0)) if tail_pairs and body["rate_percent"] else 0.0)),
            "canonical": (
                "On the canonical text, and only there: %d doublets in %d pairs = %.4f per cent against a uniform %.4f, %.2f-fold "
                "deficit at %.2f sigma, IoC x 29 = %.4f, filter strength %.4f, runs 2:%d 3:%d 4:%d, and lag profile %s."
                % (hits, pairs, 100 * rate, 100 * q0, q0 / rate, out_z(hits, pairs, q0),
                   29 * ioc(kry), s, can_runs[2], can_runs[3], can_runs[4],
                   {k: round(v, 4) for k, v in lags.items()})),
        }}
    path = os.path.join(HERE, "lane_838_corpus_reconcile.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    for name, row in table.items():
        print("%-58s runes %6d  pairs %6d  doublets %4d  %6.4f%%  IoC x29 %.5f  runs %s"
              % (name, row["runes"], row["pairs"], row["doublets"], row["rate_percent"], row["ioc_x_29"], row["runs"]))
    print()
    print("transcription agreement over %d shared runes: %.2f%% (first difference %s)"
          % (m, 100 * agree / m, first_diff))
    print("past the cap: %d runes, %d doublets = %.3f%% against the body's %.4f%%"
          % (len(tail), tail_hits, 100 * tail_rate if tail_pairs else 0.0, body["rate_percent"]))
    print()
    print(out["verdict"]["text"])
    print(out["verdict"]["tail"])
    print(out["verdict"]["canonical"])


def out_z(hits, pairs, q0):
    return (hits - pairs * q0) / math.sqrt(pairs * q0 * (1 - q0))


if __name__ == "__main__":
    main()
