"""Are the 86 surviving doublets exchangeable with random sites? If they are, the suppression is blind.

The object is now one parameter: an iid uniform stream whose adjacent equalities are suppressed at a fixed rate (K-STAT-31, K-STAT-39). Two very
different constructions produce that, and they are not equally bad news:

  blind      the repair fires on a fair coin that knows nothing but the printed neighbour - a stochastic keyskip. The suppression then destroys
             plaintext information rather than carrying it, and the corpus's only remaining channel is the count;
  informed   the repair fires according to something else - the rune value, the position in the word, the page - which would put plaintext
             structure back into *which* sites survived.

The survivors are the only places where the difference is visible: under a blind repair their positions are exchangeable with random sites, and
under an informed one they are not. So this asks three exchangeability questions of the 86 sites, each with its own null:

  * the rune identity of the repeated pair - 29 bins, against uniform;
  * the position inside the word - first pair, last pair, interior - against the distribution of all pairs;
  * the page - against each page's own number of pairs, which is what "uniform across the book" means when pages differ in length.

    python3 analysis/lane_807_doublet_exchangeability.py
"""
import json
import math
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛝᛟᛞᚪᚫᚣᛡᛠ".replace("ᛗ", "ᛗ")
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_pages():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        L = sum(len(w) for w in words)
        if tot + L > UNSOLVED_RUNES:
            break
        pages.append(words)
        tot += L
    return pages, tot


def chi2(counts, expected):
    counts = np.asarray(counts, dtype=np.float64)
    expected = np.asarray(expected, dtype=np.float64)
    mask = expected > 0
    return float((((counts[mask] - expected[mask]) ** 2) / expected[mask]).sum()), int(mask.sum())


def chi2_p(x, k):
    if k <= 0:
        return 1.0
    z = ((x / k) ** (1.0 / 3.0) - (1 - 2.0 / (9 * k))) / math.sqrt(2.0 / (9 * k))
    return float(1 - 0.5 * (1 + math.erf(z / math.sqrt(2))))


def main():
    pages, tot = load_pages()
    rune_hits = [0] * N
    rune_pairs = 0
    pos_hits = {"first": 0, "last": 0, "interior": 0}
    pos_pairs = {"first": 0, "last": 0, "interior": 0}
    page_hits, page_pairs = [], []
    for words in pages:
        ph, pp = 0, 0
        for w in words:
            L = len(w)
            for i in range(1, L):
                kind = "first" if i == 1 else ("last" if i == L - 1 else "interior")
                pos_pairs[kind] += 1
                idx = RUNES.index(w[i])
                rune_pairs += 1
                pp += 1
                if w[i] == w[i - 1]:
                    rune_hits[idx] += 1
                    pos_hits[kind] += 1
                    ph += 1
        page_hits.append(ph)
        page_pairs.append(pp)

    # rune identity: 86 doublets over 29 runes, expected proportional to how often each rune occurs at all
    occ = [0] * N
    for words in pages:
        for w in words:
            for ch in w:
                occ[RUNES.index(ch)] += 1
    occ_total = sum(occ)
    exp_rune = [86 * o / occ_total for o in occ]
    chi_rune, k_rune = chi2(rune_hits, exp_rune)

    # position in word: only the pairs *inside* words are in scope here - the other 26 of the 86 lie across a word break (K-INST-358) - so
    # the expectations are scaled to the within-word count, not to 86.
    total_pairs = sum(pos_pairs.values())
    within_word = sum(pos_hits.values())
    exp_pos = [within_word * pos_pairs[k] / total_pairs for k in ("first", "interior", "last")]
    chi_pos, k_pos = chi2([pos_hits["first"], pos_hits["interior"], pos_hits["last"]], exp_pos)

    # page: expected proportional to each page's pairs
    tp = sum(page_pairs)
    exp_page = [86 * p / tp for p in page_pairs]
    chi_page, k_page = chi2(page_hits, exp_page)

    out = {
        "corpus": {"pages": len(pages), "runes": tot, "doublets": 86, "pairs": total_pairs},
        "rune_identity": {"observed_top": sorted([(round(c, 2), RUNES[i]) for i, c in enumerate(rune_hits)],
                                                 key=lambda x: -x[0])[:5],
                          "assembled": int(sum(rune_hits)), "chi2": round(chi_rune, 2), "df_effective": k_rune,
                          "p": round(chi2_p(chi_rune, max(k_rune - 1, 1)), 4)},
        "position_in_word": {"observed": pos_hits, "exposure": pos_pairs, "within_word_doublets": within_word,
                             "expected": [round(e, 2) for e in exp_pos], "chi2": round(chi_pos, 2), "df": 2,
                             "p": round(chi2_p(chi_pos, 2), 4)},
        "page": {"pages_with_a_doublet": int(sum(1 for h in page_hits if h)), "pages": len(page_hits),
                 "chi2": round(chi_page, 2), "df_effective": k_page, "p": round(chi2_p(chi_page, max(k_page - 1, 1)), 4),
                 "max_page_hits": int(max(page_hits))},
    }
    ps = [out["rune_identity"]["p"], out["position_in_word"]["p"], out["page"]["p"]]
    out["verdict"] = {
        "p_values": ps,
        "all_exchangeable": all(p > 0.01 for p in ps),
        "statement": (
            ("The survivors are exchangeable with random sites on all three counts (p = %.3f rune identity, %.3f position in word, %.3f page), "
             "so the firing decision carries no visible dependence on the rune, on where the pair sits in its word, or on the page. That is what a "
             "blind stochastic repair looks like, and it means the suppression destroys information rather than encoding it: the corpus's only "
             "channel about the plaintext is the *count*, not which sites survived."
             % (ps[0], ps[1], ps[2]))
            if all(p > 0.01 for p in ps) else
            ("At least one exchangeability fails (p = %.3f rune, %.3f position, %.3f page), so the firing decision is informed by something "
             "observable - and that something is a foothold, because it would put structure back into which sites survived."
             % (ps[0], ps[1], ps[2]))),
    }
    open(os.path.join(HERE, "lane_807_doublet_exchangeability.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
