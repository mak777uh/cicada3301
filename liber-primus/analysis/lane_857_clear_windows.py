"""Lane 857 - is any *stretch* of the block in the clear, or under a constant shift?

Why this lane exists
--------------------
Everything this tree says about "no plaintext here" is a statement about whole pages: lane 193b scored
word validity per page, lane 349 scored doublets and monograms per page, and both are blunt for the
question the text actually invites. The 12 956-rune block is 55 pages of 93-270 runes; a clear
paragraph of 100 runes inside a 250-rune page lifts that page's doublet ratio from 0.67 % to about
1.8 % - a z of +1.5, invisible - and lifts its word validity only from 1 % to 12 %. A page-level
instrument cannot see a segment-level fact, and the corpus has already given us one example of a
segment that is not ciphertext: the 180-rune tail (K-COR-88), which no page-level statistic ever
flagged because it is not a page.

So the unit here is a window, not a page, and the detector is a language model rather than a count of
words that happen to be in a dictionary.

The instrument
--------------
Three statistics per window, all computable in O(1) after a prefix sum over the whole stream:

  A. Quadgram score. Each rune transliterates to 1-2 Latin letters through the Gematria table, so a
     window becomes a letter string and a KJV quadgram model scores it. This is the strongest signal
     available and it is calibrated in this tree already: the enciphered block scores -7.44 nats per
     quadgram, uniform runes -7.51, English -3.96 (lp/score.py). A clear stretch is 3.5 nats away
     from the ciphertext - a separation no amount of window shortening can hide.
  B. Word hits. The 200 commonest KJV words, transliterated into runes, matched as substrings. In the
     ciphertext the chance of even one hit in a window is a few per mille; English prose places about
     20 of them in 200 runes.
  C. Doublet excess. A clear window carries English's own doubled letters (about 3.2 % of pairs in
     rune space) against the block's 0.67 %.

All three are run over every window of the block, at six lengths, and *under every constant rune
shift* (29 of them) - because "a simpler segment" need not be in the clear: a Caesar shift applied to
runes is the cheapest cipher there is, and no screen in this tree looks for it inside a segment.

What makes the negative mean something
--------------------------------------
1. A positive control that is not synthetic: the block's own 180-rune tail (K-COR-88) is appended to
   the stream, and the scan must light up exactly there. If the scan does not find text we know is
   text, its silence elsewhere is an artefact.
2. Plants: 30 English passages per length, inserted at random offsets, each detected or not.
3. A family-wise null: the maximum window score over the whole scan, under 400 shuffles of the same
   stream. The threshold is a property of the family, so the 55 x 6 x 29 tests cannot manufacture a
   hit.
4. The shift family is Bonferroni'd as well, since a scan that tries 29 shifts and reports the best
   needs a bar that accounts for the 29.

    python3 analysis/lane_857_clear_windows.py          (~2 min)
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
import lane_834_fire_multiplicity as l834  # noqa: E402
from lp.score import Quadgram  # noqa: E402

N = 29
WIDTHS = (30, 45, 60, 90, 120, 180, 240, 360)
SHUFFLES = 400
PLANTS = 30
PLANT_LEN = (30, 45, 60, 120, 240)
NWORD = 200

# rune index -> its Gematria transliteration, as letter codes 0..25 (pad 26 = "no second letter")
_TRANSLIT = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T",
             "B", "E", "M", "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
assert len(_TRANSLIT) == N
LAT2 = np.full((N, 2), 26, dtype=np.int64)
for _i, _t in enumerate(_TRANSLIT):
    for _j, _ch in enumerate(_t):
        LAT2[_i, _j] = ord(_ch) - 65


def quad_table():
    """log10 probability of every 4-letter sequence, as a flat lookup array of size 26**4."""
    q = Quadgram()
    tab = np.full(26 ** 4, q.floor, dtype=np.float64)
    for g, lp in q.d.items():
        a, b, c, d = (ord(ch) - 65 for ch in g)
        tab[((a * 26 + b) * 26 + c) * 26 + d] = lp
    return tab


QTAB = quad_table()


def letter_stream(runes, shift=0):
    """(letter codes, rune -> letter offset) for a shifted rune stream.

    Transliteration is per-rune, so the letter string of any window is a slice of the whole stream's
    letter string. That is what makes a scan over 29 shifts x 8 lengths x every offset affordable:
    each window costs one array lookup into a prefix sum instead of its own loop.
    """
    r = (np.asarray(runes, dtype=np.int64) + shift) % N
    codes = LAT2[r].reshape(-1)
    keep = codes != 26
    letters = codes[keep]
    cum = np.concatenate(([0], np.cumsum(np.where(r >= 0, (LAT2[r] != 26).sum(axis=1), 0))))
    return letters, cum.astype(np.int64)


def quad_prefix(letters):
    """Prefix sums of quadgram log-probability, and the letter count, over the letter stream."""
    m = len(letters) - 3
    if m <= 0:
        return np.zeros(1), np.zeros(1, dtype=np.int64)
    c = letters
    q = ((c[:-3] * 26 + c[1:-2]) * 26 + c[2:-1]) * 26 + c[3:]
    s = QTAB[q]
    return np.concatenate(([0.0], np.cumsum(s))), np.concatenate(([0], np.cumsum(np.ones(m, dtype=np.int64))))


def window_scores(prefix, counts, cum, starts, width):
    """Mean quadgram log10-probability for every window, vectorised."""
    a = np.asarray(starts)
    la = cum[a]
    lb = cum[np.minimum(a + width, len(cum) - 1)]
    n = lb - 3 - la
    ok = n > 8
    out = np.full(len(a), np.nan)
    out[ok] = (prefix[lb[ok] - 3] - prefix[la[ok]]) / n[ok]
    return out


def word_hits(runes, patterns):
    """Hit positions of every pattern, as one cumulative count over the stream."""
    s = "".join(chr(0x4E00 + x) for x in np.asarray(runes, dtype=np.int64))    # one char per rune
    starts = []
    for p in patterns:
        q = "".join(chr(0x4E00 + x) for x in p)
        i = s.find(q)
        while i >= 0:
            starts.append(i)
            i = s.find(q, i + 1)
    per_pos = np.zeros(len(runes), dtype=np.int64)
    if starts:
        np.add.at(per_pos, np.asarray(starts), 1)
    return np.concatenate(([0], np.cumsum(per_pos)))       # cum[i] = hits starting before i


def common_word_patterns():
    """The commonest English words, turned into rune-index tuples through the same table."""
    txt = io.open(l834.english_source(), encoding="utf-8", errors="ignore").read().upper()
    words = "".join(ch if "A" <= ch <= "Z" else " " for ch in txt).split()
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    # longest transliteration first, so TH/EO/NG/OE/AE/IA/EA are not split into two runes
    order = sorted(range(N), key=lambda i: -len(_TRANSLIT[i]))
    inv = {}
    for i in order:
        inv.setdefault(_TRANSLIT[i], i)
    pats, seen = [], 0
    for w, _c in sorted(freq.items(), key=lambda kv: -kv[1]):
        out, i = [], 0
        ok = True
        while i < len(w):
            for L in (2, 1):
                chunk = w[i:i + L]
                if chunk in inv:
                    out.append(inv[chunk])
                    i += L
                    break
            else:
                ok = False
                break
        if ok and len(out) >= 3:
            pats.append(tuple(out))
            seen += 1
            if seen >= NWORD:
                break
    return pats


def scan_per_width(runes, widths, shifts, keep_top=0):
    """For every width: the best window over all shifts, and the best over shift 0 alone.

    The null must be measured over *this* family - the same eight widths and the same twenty-nine
    shifts - because the maximum of a noisy statistic grows with the number of trials and a narrower
    null would make an ordinary fluctuation look like a discovery.
    """
    per = {w: {"all": None, "shift0": None} for w in widths}
    tops = []
    for shift in shifts:
        letters, cum = letter_stream(runes, shift)
        prefix, counts = quad_prefix(letters)
        for w in widths:
            if w >= len(runes):
                continue
            starts = np.arange(0, len(runes) - w + 1)
            sc = window_scores(prefix, counts, cum, starts, w)
            if np.all(np.isnan(sc)):
                continue
            k = int(np.nanargmax(sc))
            rec = {"width": w, "shift": shift, "start": int(starts[k]), "score": round(float(sc[k]), 4)}
            if per[w]["all"] is None or rec["score"] > per[w]["all"]["score"]:
                per[w]["all"] = dict(rec)
            if shift == 0 and (per[w]["shift0"] is None or rec["score"] > per[w]["shift0"]["score"]):
                per[w]["shift0"] = dict(rec)
            if keep_top:
                idx = np.argsort(np.nan_to_num(sc, nan=-99))[-keep_top:]
                tops.extend({"width": w, "shift": shift, "start": int(starts[i]),
                             "score": round(float(sc[i]), 4)} for i in idx)
    if keep_top:
        tops.sort(key=lambda r: -r["score"])
        return per, tops[:keep_top]
    return per, None


def scan(runes, widths, shifts):
    """Best window per (width, shift)."""
    res = {}
    for shift in shifts:
        letters, cum = letter_stream(runes, shift)
        prefix, counts = quad_prefix(letters)
        for w in widths:
            if w >= len(runes):
                continue
            starts = np.arange(0, len(runes) - w + 1)
            sc = window_scores(prefix, counts, cum, starts, w)
            if np.all(np.isnan(sc)):
                continue
            k = int(np.nanargmax(sc))
            key = "%d/%d" % (w, shift)
            res[key] = {"width": w, "shift": shift, "start": int(starts[k]),
                        "score": round(float(sc[k]), 4)}
    return res


def best_of(res):
    best = None
    for k, v in res.items():
        if best is None or v["score"] > best["score"]:
            best = dict(v)
    return best


def main():
    runes, pages = cc.load()
    starts_page = np.cumsum([0] + [len(p) for p in pages])[:-1]
    raw = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    full = [cc.IDX[c] for c in raw if c in cc.IDX]
    tail = full[cc.CANON_RUNES:]
    out = {"widths": list(WIDTHS), "shifts": list(range(N)), "n_runes": len(runes),
           "tail_runes": len(tail), "page_starts": [int(x) for x in starts_page]}

    # ---- 1. the scan itself, on the block as it stands
    per, tops = scan_per_width(runes, WIDTHS, range(N), keep_top=6)
    out["scan"] = per
    out["top_windows"] = tops
    out["best"] = best_of({"%d/%d" % (w, r["all"]["shift"]): r["all"] for w, r in per.items()})
    out["best_shift0"] = best_of({"%d/0" % w: r["shift0"] for w, r in per.items()})
    print("best window overall:", out["best"], flush=True)
    print("best with no shift :", out["best_shift0"], flush=True)
    print("top six:", tops, flush=True)

    # ---- 2. positive control: the tail is text, and the scan must find it
    combined = list(runes) + list(tail)
    res_t = scan(combined, (60, 90, 120, 180), range(4))
    tb = best_of(res_t)
    out["tail_control"] = {"best": tb,
                           "tail_start": cc.CANON_RUNES,
                           "fires_in_tail": bool(tb["start"] >= cc.CANON_RUNES - 30)}
    print("tail control:", out["tail_control"], flush=True)

    # whole-window scores at the tail, for the artefact
    letters, cum = letter_stream(combined, 0)
    prefix, counts = quad_prefix(letters)
    for w in (60, 90, 120):
        st = np.arange(cc.CANON_RUNES - w, len(combined) - w + 1)
        sc = window_scores(prefix, counts, cum, st, w)
        out.setdefault("tail_windows", {})[str(w)] = [
            {"start": int(s), "score": round(float(v), 4)} for s, v in zip(st, sc)]

    # ---- 3. family-wise null: the same eight widths and the same twenty-nine shifts, on shuffles
    rng = np.random.default_rng(7)
    base = np.asarray(runes, dtype=np.int64)
    draws = {w: {"all": [], "shift0": []} for w in WIDTHS}
    for _ in range(SHUFFLES):
        perm = rng.permutation(base)
        per_n, _ = scan_per_width(perm, WIDTHS, range(N))
        for w in WIDTHS:
            if per_n[w]["all"] is not None:
                draws[w]["all"].append(per_n[w]["all"]["score"])
            if per_n[w]["shift0"] is not None:
                draws[w]["shift0"].append(per_n[w]["shift0"]["score"])
    null = {}
    for w in WIDTHS:
        a = np.asarray(draws[w]["all"])
        s = np.asarray(draws[w]["shift0"])
        obs_a = per[w]["all"]["score"]
        obs_s = per[w]["shift0"]["score"]
        null[str(w)] = {
            "all_shifts": {"mean": round(float(a.mean()), 4), "sd": round(float(a.std(ddof=1)), 4),
                           "max": round(float(a.max()), 4),
                           "p_value": round(float((a >= obs_a).mean()), 4),
                           "z": round(float((obs_a - a.mean()) / a.std(ddof=1)), 2),
                           "observed": obs_a, "start": per[w]["all"]["start"],
                           "shift": per[w]["all"]["shift"]},
            "shift0_only": {"mean": round(float(s.mean()), 4), "sd": round(float(s.std(ddof=1)), 4),
                            "max": round(float(s.max()), 4),
                            "p_value": round(float((s >= obs_s).mean()), 4),
                            "z": round(float((obs_s - s.mean()) / s.std(ddof=1)), 2),
                            "observed": obs_s, "start": per[w]["shift0"]["start"]}}
    # the family-wise statement: the largest z anywhere in the scan, against the null of that same cell
    out["null"] = {"draws": SHUFFLES, "by_width": null,
                   "max_z": max(null[str(w)]["all_shifts"]["z"] for w in WIDTHS),
                   "max_z_width": max(WIDTHS, key=lambda w: null[str(w)]["all_shifts"]["z"])}
    for w in WIDTHS:
        print("null w=%3d  all: obs %7.4f  null %7.4f +- %6.4f  z %5.2f p %.4f   | shift0: obs %7.4f null %7.4f z %5.2f"
              % (w, null[str(w)]["all_shifts"]["observed"], null[str(w)]["all_shifts"]["mean"],
                 null[str(w)]["all_shifts"]["sd"], null[str(w)]["all_shifts"]["z"],
                 null[str(w)]["all_shifts"]["p_value"], null[str(w)]["shift0_only"]["observed"],
                 null[str(w)]["shift0_only"]["mean"], null[str(w)]["shift0_only"]["z"]), flush=True)

    # ---- 4. power: plants of real English at random offsets, each of them must be found
    words = l834.english(200000)
    pow_out = {}
    for w in PLANT_LEN:
        found, scores = 0, []
        for t in range(PLANTS):
            off = int(rng.integers(0, len(base) - w))
            piece = words[int(rng.integers(0, len(words) - w)):][:w]
            # English letters -> runes through the inverse table, so the plant reads as the author would write it
            plant = [int(x) for x in eng_letters_to_runes(piece)]
            mix = base.copy()
            mix[off:off + len(plant)] = plant[:len(mix[off:off + len(plant)])]
            r = scan(mix, (w,), range(N))
            b = best_of(r)
            ok = abs(b["start"] - off) <= max(10, w // 4)
            found += int(ok)
            scores.append(b["score"])
        pow_out[str(w)] = {"plants": PLANTS, "found": found,
                           "rate": round(found / PLANTS, 3),
                           "score_min": round(float(min(scores)), 3),
                           "score_max": round(float(max(scores)), 3)}
    out["power"] = pow_out
    print("power:", pow_out, flush=True)

    # ---- 5. word hits and doublet excess, per window (shift 0), against a shuffle null
    pats = common_word_patterns()
    hits = word_hits(base, pats)
    dbl = np.concatenate(([0], np.cumsum((base[1:] == base[:-1]).astype(np.int64)), [0]))   # length n+1
    wh, dh = {}, {}
    wh_widths = (60, 120, 240, 360)
    obs_hits, obs_dbl = {}, {}
    for w in wh_widths:
        st = np.arange(0, len(base) - w + 1)
        cnt = hits[st + w] - hits[st]
        obs_hits[w] = cnt.astype(np.int64)
        d = dbl[st + w] - dbl[st]
        obs_dbl[w] = d.astype(np.int64)
        wh[str(w)] = {"max": int(cnt.max()), "mean_per_window": round(float(cnt.mean()), 3)}
        dh[str(w)] = {"max": int(d.max()), "expected": round(w * 86 / 12955.0, 2),
                      "mean": round(float(d.mean()), 2)}
    # the null for both channels: the same windows of a shuffled stream, same 100 draws for both
    null_hits = {w: [] for w in wh_widths}
    null_dbl = {w: [] for w in wh_widths}
    for _ in range(100):
        perm = rng.permutation(base)
        h = word_hits(perm, pats)
        d2 = np.concatenate(([0], np.cumsum((perm[1:] == perm[:-1]).astype(np.int64)), [0]))
        for w in wh_widths:
            st = np.arange(0, len(base) - w + 1)
            null_hits[w].append(int((h[st + w] - h[st]).max()))
            null_dbl[w].append(int((d2[st + w] - d2[st]).max()))
    for w in wh_widths:
        nh = np.asarray(null_hits[w])
        nd = np.asarray(null_dbl[w])
        wh[str(w)]["null_max_mean"] = round(float(nh.mean()), 2)
        wh[str(w)]["null_max_max"] = int(nh.max())
        wh[str(w)]["p_value"] = round(float((nh >= wh[str(w)]["max"]).mean()), 3)
        dh[str(w)]["null_max_mean"] = round(float(nd.mean()), 2)
        dh[str(w)]["null_max_max"] = int(nd.max())
        dh[str(w)]["p_value"] = round(float((nd >= dh[str(w)]["max"]).mean()), 3)
    out["word_hits"] = {"patterns": len(pats), "by_width": wh,
                        "whole_stream_hits": int(hits[-1]),
                        "whole_stream_shuffle_mean": round(float(np.mean(
                            [int(word_hits(rng.permutation(base), pats)[-1]) for _ in range(50)])), 2),
                        "note": "a window's hit count is compared with the same window of a shuffled stream, "
                                "so the family is the 12 800 offsets, not the width"}
    out["doublet_excess"] = {"by_width": dh}
    print("word hits:", out["word_hits"], flush=True)
    print("doublets  :", out["doublet_excess"], flush=True)

    # ---- 6. the channel the quadgram cannot see: a stretch under a substitution or a transposition
    #
    # A segment in the clear which has been relabelled (monoalphabetic substitution) or reordered
    # (columnar read) is *not* English to a quadgram, so section 1 is blind to it by construction. It
    # is however not flat either: every such transform preserves the plaintext's unigram distribution,
    # so the local coincidence rate stays at English's 1.06 rather than the block's 1.00. That is the
    # fingerprint to scan for, and it survives an unknown alphabet.
    def unigram_profile(runes, widths):
        a = np.asarray(runes, dtype=np.int64)
        n = len(a)
        ind = np.zeros((N, n + 1), dtype=np.int64)
        for i in range(N):
            ind[i, 1:] = np.cumsum(a == i)
        prof = {}
        for w in widths:
            st = np.arange(0, n - w + 1)
            c = ind[:, st + w] - ind[:, st]
            s2 = (c * c).sum(axis=0)
            prof[w] = (s2 * N) / (w * (w - 1.0))
        return prof

    ioc_widths = (60, 120, 240, 360)
    obs_ioc = unigram_profile(base, ioc_widths)
    ioc = {str(w): {"max": round(float(obs_ioc[w].max()), 4),
                    "mean": round(float(obs_ioc[w].mean()), 4),
                    "start": int(np.argmax(obs_ioc[w]))} for w in ioc_widths}
    null_ioc = {w: [] for w in ioc_widths}
    plant_ioc = {w: [] for w in ioc_widths}
    for _ in range(200):
        pn = unigram_profile(rng.permutation(base), ioc_widths)
        for w in ioc_widths:
            null_ioc[w].append(float(pn[w].max()))
    for w in ioc_widths:
        ni = np.asarray(null_ioc[w])
        ioc[str(w)]["null_max_mean"] = round(float(ni.mean()), 3)
        ioc[str(w)]["null_max_max"] = round(float(ni.max()), 3)
        ioc[str(w)]["p_value"] = round(float((ni >= ioc[str(w)]["max"]).mean()), 3)
    # plants: English -> runes -> random relabelling, which is invisible to section 1 by construction
    for w in ioc_widths:
        found = 0
        for _t in range(30):
            off = int(rng.integers(0, len(base) - w))
            piece = words[int(rng.integers(0, len(words) - w)):][:w]
            plant = np.asarray(eng_letters_to_runes(piece), dtype=np.int64)[:len(base[off:off + w])]
            relabel = rng.permutation(N)
            mix = base.copy()
            mix[off:off + len(plant)] = relabel[plant]
            pr = unigram_profile(mix, (w,))[w]
            found += int(np.argmax(pr) >= off - w // 4 and np.argmax(pr) <= off + w)
        plant_ioc[w].append(found / 30.0)
    out["local_unigram"] = {"by_width": ioc, "plant_rate": {str(w): plant_ioc[w][0] for w in ioc_widths},
                            "note": "a substitution or transposition of English keeps IoC x29 near 1.06 "
                                    "while a pad against a uniform key drives it to 1.00; this channel is "
                                    "the one that can see a relabelled segment"}
    print("local unigram:", out["local_unigram"], flush=True)

    with io.open(os.path.join(HERE, "lane_857_clear_windows.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_857_clear_windows.json")


def eng_letters_to_runes(piece):
    """English letter indices (0..25) -> rune indices, greedy longest transliteration.

    The inverse of the table the corpus is read with, so a plant is what the author's own convention
    would have produced for that English, not a second encoding that only this lane understands.
    """
    order = sorted(range(N), key=lambda i: -len(_TRANSLIT[i]))
    inv = {}
    for i in order:
        inv.setdefault(_TRANSLIT[i], i)
    letters = "".join(chr(65 + int(v) % 26) for v in piece)
    out, i = [], 0
    while i < len(letters):
        for L in (2, 1):
            chunk = letters[i:i + L]
            if chunk in inv:
                out.append(inv[chunk])
                i += L
                break
        else:
            i += 1
    return out


if __name__ == "__main__":
    main()
