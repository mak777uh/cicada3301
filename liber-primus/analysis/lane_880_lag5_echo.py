"""Lane 880 - the lag-5 echo, decided between two nulls instead of between two labs.

`K-STAT-44` says the within-word lag-5 equality excess is not a law: 82 of 1 975 pairs (4.15 %) against a global shuffle re-split by word lengths,
68.7 +- 8.2, z +1.63. The audit's section 7.3 says it is: 111 observed against 84.3 +- 8.7 from a **keyskip simulation with the same word lengths and
the same p_keep**, z +3.07, and calls it the third live structure of the corpus.

Those are not the same measurement. The pair count differs, so the word definitions differ; and the two nulls model different things - a shuffle keeps
the multiset and destroys the repair, a keyskip simulation reproduces the repair and its bias. A null that models the mechanism is the better null *if
it is matched*, so this lane runs both on one corpus with one word definition, at every lag 2..12, and also reports the family maximum, because twelve
lags are scanned and the audit says so itself.

Two corrections to how this was done the first time here: the words are cut at the canonical block's 12 956 runes (the file carries 180 more, and
those are cleartext), and the family maximum is standardised per lag before taking the max.

    python3 analysis/lane_880_lag5_echo.py          (~2 min)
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
SUPP = 0.8075
LAGS = tuple(range(2, 13))
DRAWS = 400


def words_of(raw, budget):
    out, cur, used = [], [], 0
    for ch in raw:
        if ch in cc.IDX:
            cur.append(cc.IDX[ch])
        elif ch in "-/%&$§.":
            if cur:
                if used + len(cur) > budget:
                    return out
                out.append(cur)
                used += len(cur)
            cur = []
    if cur and used + len(cur) <= budget:
        out.append(cur)
    return out


def lag_counts(words, lags=LAGS):
    obs = {L: 0 for L in lags}
    pairs = {L: 0 for L in lags}
    for w in words:
        m = len(w)
        if m < 3:
            continue
        arr = np.asarray(w, dtype=np.int64)
        for L in lags:
            if m > L:
                obs[L] += int((arr[:-L] == arr[L:]).sum())
                pairs[L] += m - L
    return obs, pairs


def resplit(flat, lengths):
    out, i = [], 0
    for L in lengths:
        out.append(flat[i:i + L])
        i += L
    return out


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    words = words_of(raw, len(a))
    lens = [len(w) for w in words]
    total = sum(lens)
    obs, pairs = lag_counts(words)
    out = {"n_runes": len(a), "words": len(words), "words_gt2": sum(1 for L in lens if L > 2), "runes_in_words": total,
           "pairs": {str(L): pairs[L] for L in LAGS}, "observed": {str(L): obs[L] for L in LAGS},
           "rates": {str(L): round(obs[L] / pairs[L], 4) if pairs[L] else None for L in LAGS}}

    rng = np.random.default_rng(880)
    flat = a[:total]
    nA = {L: [] for L in LAGS}
    nB = {L: [] for L in LAGS}
    for _ in range(DRAWS):
        oA, _ = lag_counts(resplit(rng.permutation(flat), lens))
        for L in LAGS:
            nA[L].append(oA[L])
        oB, _ = lag_counts(resplit(m865.filtered_iid(total, rng, SUPP), lens))
        for L in LAGS:
            nB[L].append(oB[L])

    rows = {}
    for L in LAGS:
        arr_a, arr_b = np.asarray(nA[L], float), np.asarray(nB[L], float)
        rows[str(L)] = {
            "observed": obs[L], "pairs": pairs[L], "rate": out["rates"][str(L)],
            "nullA_shuffle_mean": round(float(arr_a.mean()), 1), "nullA_sd": round(float(arr_a.std(ddof=1)), 1),
            "z_A": round(float((obs[L] - arr_a.mean()) / (arr_a.std(ddof=1) + 1e-9)), 2),
            "p_A": round(float((arr_a >= obs[L]).mean()), 3),
            "nullB_keyskip_mean": round(float(arr_b.mean()), 1), "nullB_sd": round(float(arr_b.std(ddof=1)), 1),
            "z_B": round(float((obs[L] - arr_b.mean()) / (arr_b.std(ddof=1) + 1e-9)), 2),
            "p_B": round(float((arr_b >= obs[L]).mean()), 3),
        }
    out["lags"] = rows

    def fam(n):
        m = {L: float(np.mean(n[L])) for L in LAGS}
        s = {L: float(np.std(n[L], ddof=1)) + 1e-9 for L in LAGS}
        obs_max = max((obs[L] - m[L]) / s[L] for L in LAGS)
        null_max = max(max((n[L][i] - m[L]) / s[L] for L in LAGS) for i in range(len(n[LAGS[0]])))
        return round(obs_max, 2), round(float(np.mean(null_max)), 2)

    famA, famB = fam(nA), fam(nB)

    def fam_p(n, obs_max):
        m = {L: float(np.mean(n[L])) for L in LAGS}
        sd = {L: float(np.std(n[L], ddof=1)) + 1e-9 for L in LAGS}
        draws = len(n[LAGS[0]])
        cnt = 0
        for i in range(draws):
            if max((n[L][i] - m[L]) / sd[L] for L in LAGS) >= obs_max:
                cnt += 1
        return round(cnt / draws, 3)

    p_fam_A = fam_p(nA, famA[0])
    p_fam_B = fam_p(nB, famB[0])
    out["family_max"] = {
        "max_z_A": famA[0], "best_lag_A": max(LAGS, key=lambda L: rows[str(L)]["z_A"]),
        "max_z_B": famB[0], "best_lag_B": max(LAGS, key=lambda L: rows[str(L)]["z_B"]),
        "p_family_A": p_fam_A, "p_family_B": p_fam_B,
        "note": "the maximum over lags 2..12 of the observed z, and the fraction of null draws whose own maximum reaches it; that fraction is the "
                "family-wide p for a claim about *some* lag, which is the claim an echo actually is"}
    for L in LAGS:
        print("lag %-2d %s" % (L, json.dumps(rows[str(L)], ensure_ascii=False)), flush=True)
    print("\nwords %d (of which >2 runes %d), runes in words %d" % (len(words), out["words_gt2"], total), flush=True)
    print("family max:", json.dumps(out["family_max"], ensure_ascii=False), flush=True)
    with io.open(os.path.join(HERE, "lane_880_lag5_echo.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_880_lag5_echo.json")


if __name__ == "__main__":
    main()
