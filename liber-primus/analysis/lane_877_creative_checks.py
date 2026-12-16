"""Lane 877 - the seventh audit's fourteen angles, recounted here so its register rows rest on our own numbers.

Each row of the audit is a negative, and a negative is only as good as the statistic that produced it. This lane reproduces the arithmetic of the
ones that are cheap: acrostics at word, line and page openings; skip-reading at every step to 64; prime, Fibonacci and square positions; the
doublet positions read as a message; and page-pair key reuse. Where the audit's number and ours disagree, the disagreement is the point.

    python3 analysis/lane_877_creative_checks.py          (~1 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_865_long_lag_coverage as m865  # noqa: E402

N = 29
DRAWS = 200


def ioc29(seq):
    seq = np.asarray(seq, dtype=np.int64)
    if len(seq) < 2:
        return None
    c = np.bincount(seq, minlength=N).astype(float)
    pairs = len(seq) * (len(seq) - 1) / 2
    return float(29 * (c * (c - 1) / 2).sum() / pairs)


def openings(raw):
    """Word, line and page openings from the transcription's own delimiters."""
    words, lines, pages, cur, inword = [], [], [], [], False
    for ch in raw:
        if ch in cc.IDX:
            if not inword:
                words.append(cc.IDX[ch])
                inword = True
            cur.append(cc.IDX[ch])
        elif ch == "-":
            inword = False
        elif ch == "/":
            inword = False
            if cur:
                lines.append(cur[0])
            cur = []
        elif ch == "%":
            inword = False
            if cur:
                pages.append(cur[0])
            cur = []
        else:
            inword = False
    return words, lines, pages


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    words, lines, pg_open = openings(raw)
    out = {"n": n}

    out["acrostic"] = {
        "word_initial": {"n": len(words), "ioc29": round(ioc29(words), 4) if words else None},
        "line_initial": {"n": len(lines), "ioc29": round(ioc29(lines), 4) if lines else None},
        "page_initial": {"n": len(pg_open), "ioc29": round(ioc29(pg_open), 4) if pg_open else None},
    }

    skip = {}
    for k in range(2, 65):
        s = a[::k]
        skip[k] = round(ioc29(s), 3)
    best = max(skip, key=lambda k: skip[k])
    rng = np.random.default_rng(877)
    null_best = []
    for _ in range(DRAWS):
        sim = m865.filtered_iid(n, rng)
        vals = [ioc29(sim[::k]) for k in range(2, 65)]
        null_best.append(max(vals))
    null_best = np.asarray(null_best)
    out["skip"] = {"max_ioc29": skip[best], "at_step": best,
                   "null_max_mean": round(float(null_best.mean()), 3),
                   "null_max_p95": round(float(np.percentile(null_best, 95)), 3),
                   "p_upper": round(float((null_best >= skip[best]).mean()), 3)}

    def primes(m):
        out_, cand = [], 2
        while len(out_) < m:
            if all(cand % p for p in out_ if p * p <= cand):
                out_.append(cand)
            cand += 1
        return out_

    def fib(m):
        out_, x, y = [], 1, 2
        while len(out_) < m:
            out_.append(x)
            x, y = y % m, (x + y) % m
        return out_

    pr = np.asarray(primes(n), dtype=np.int64) % n
    fb = np.asarray(fib(n), dtype=np.int64) % n
    sq = (np.arange(1, int(np.sqrt(n)) + 1, dtype=np.int64) ** 2) - 1
    out["positions"] = {"prime": round(ioc29(a[pr]), 3), "fibonacci": round(ioc29(a[fb]), 3),
                        "square": round(ioc29(a[sq]), 3), "whole": round(ioc29(a), 4)}

    pos = np.flatnonzero(a[1:] == a[:-1]) + 1
    gaps = np.diff(np.concatenate(([0], pos, [n])))
    after = [a[p] for p in pos if p < n]
    out["doublets_as_message"] = {
        "count": int(len(pos)), "gaps_mod29_ioc29": round(ioc29(gaps % N), 3),
        "gaps_mod26_ioc29": round(ioc29(gaps % 26), 3),
        "runes_after_ioc29": round(ioc29(after), 3),
        "positions_mod29_ioc29": round(ioc29(pos % N), 3),
    }

    pair_best, pair_at = 0.0, None
    starts = np.cumsum([0] + [len(p) for p in pages])
    for i in range(len(pages)):
        for j in range(i + 1, len(pages)):
            x = np.asarray(pages[i], dtype=np.int64)
            y = np.asarray(pages[j], dtype=np.int64)
            m = min(len(x), len(y))
            if m < 30:
                continue
            for sign in (1, -1):
                z = (x[:m] + sign * y[:m]) % N
                v = ioc29(z)
                if v > pair_best:
                    pair_best, pair_at = v, (i + 1, j + 1, sign)
    rng2 = np.random.default_rng(878)
    null_pair = []
    for _ in range(60):
        sh = [np.asarray(rng2.permutation(np.asarray(p, dtype=np.int64))) for p in pages]
        b = 0.0
        for i in range(len(sh)):
            for j in range(i + 1, len(sh)):
                m = min(len(sh[i]), len(sh[j]))
                if m < 30:
                    continue
                for sign in (1, -1):
                    b = max(b, ioc29((sh[i][:m] + sign * sh[j][:m]) % N))
        null_pair.append(b)
    null_pair = np.asarray(null_pair)
    out["key_reuse"] = {"max_ioc29": round(pair_best, 3), "at": pair_at,
                        "null_max_mean": round(float(null_pair.mean()), 3),
                        "null_max_max": round(float(null_pair.max()), 3),
                        "p_upper": round(float((null_pair >= pair_best).mean()), 3),
                        "pairs_tested": int(len(pages) * (len(pages) - 1) / 2 * 2)}

    for k in ("acrostic", "skip", "positions", "doublets_as_message", "key_reuse"):
        print(k, json.dumps(out[k], ensure_ascii=False), flush=True)
    with io.open(os.path.join(HERE, "lane_877_creative_checks.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_877_creative_checks.json")


if __name__ == "__main__":
    main()
