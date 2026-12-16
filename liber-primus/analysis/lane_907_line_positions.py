"""Where are the missing word breaks? Position in the line, since that is the only handle the transcription keeps.

`K-INST-412` left the segmentation in one state: LP2's word-length profile is what a prose register looks like after
about a quarter of its breaks are lost (14.68 per cent of words at two runes against 23 to 27 per cent in Wells,
Douay-Rheims and Emerson; a merge of Douay-Rheims at 25 per cent fits at a chi-square distance of 0.0336, below the
0.1403 that separates two real registers). It also said the repair is a transcription task. This lane asks whether the
transcription itself says *where* the breaks went, because the file keeps the typographic lines: every line ends with
`/`, words are separated by `-` and `.`, and pages by `%`. So a lost break has a place, and the place can be counted.

Three hypotheses, each with a different consequence:

    H1  layout  - the breaks that vanish are the ones at a line end (marks dropped by the edition or the
                  transcription), so line-final words are *longer* than interior words;
    H2  uniform - breaks vanish independently of position, so no position class differs from the null and the loss
                  is in the separator convention itself;
    H3  local   - breaks vanish next to particular runes, so the excess sits at word edges adjacent to specific
                  runes rather than at a line position.

The null shuffles word lengths inside each line, so the line's own composition and the page layout are held fixed and
only the position of a length within its line is randomised. Two plants show the test can see the difference it is
asked about: a uniform merge of 25 per cent of the boundaries, and a merge of every line-final boundary. If H1 were
true the observed line-final z would look like the second plant; if H2 were true it would look like the first.

    python3 analysis/lane_907_line_positions.py
"""
import collections
import itertools
import json
import io
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_907_line_positions.json")
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
CANON = 12956
LONG = 7
ROUNDS = 300


def parse():
    """(pages, runes) with pages as lists of lines and lines as lists of words, page-aligned at 12 956 runes."""
    txt = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, total = [], 0
    for chunk in txt.split("%"):
        lines = []
        for raw in chunk.split("\n"):
            words, cur = [], []
            for ch in raw:
                if ch in RUNES:
                    cur.append(RUNES.index(ch))
                elif cur:
                    words.append(cur)
                    cur = []
            if cur:
                words.append(cur)
            if words:
                lines.append(words)
        flat = [r for ln in lines for w in ln for r in w]
        if total + len(flat) > CANON:
            break
        pages.append(lines)
        total += len(flat)
    return pages, total


def rows_of(pages):
    out = []
    for p, pgl in enumerate(pages):
        for li, ln in enumerate(pgl):
            for wi, w in enumerate(ln):
                out.append((p, li, wi, len(w), wi == 0, wi == len(ln) - 1))
    return out


def stats(rows):
    def sel(pred):
        return [r for r in rows if pred(r)]
    last = sel(lambda r: r[5])
    first = sel(lambda r: r[4] and not r[5])
    inner = sel(lambda r: not r[4] and not r[5])
    out = {}
    for name, grp in (("last", last), ("first", first), ("inner", inner)):
        n = max(len(grp), 1)
        out["long_" + name] = sum(1 for r in grp if r[3] >= LONG) / n
        out["mean_" + name] = sum(r[3] for r in grp) / n
        out["two_" + name] = sum(1 for r in grp if r[3] == 2) / n
    out["n_last"], out["n_first"], out["n_inner"] = len(last), len(first), len(inner)
    return out


def permuted(rows, rng, rounds=ROUNDS):
    byline = collections.defaultdict(list)
    for r in rows:
        byline[(r[0], r[1])].append(r)
    groups = list(byline.values())
    out = []
    for _ in range(rounds):
        shuf = []
        for grp in groups:
            lens = [r[3] for r in grp]
            rng.shuffle(lens)
            shuf.extend((g[0], g[1], g[2], L, g[4], g[5]) for g, L in zip(grp, lens))
        out.append(shuf)
    return out


def calibrate(rows, keys, rng, rounds=ROUNDS):
    obs = stats(rows)
    perms = permuted(rows, rng, rounds)
    nulls = [stats(s) for s in perms]
    res = {}
    for k in keys:
        vals = [n[k] for n in nulls]
        mu = sum(vals) / len(vals)
        sd = (sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
        res[k] = {"obs": obs[k], "null_mean": mu, "null_sd": sd, "z": (obs[k] - mu) / sd if sd else 0.0}
    return obs, res, nulls, perms


def plant_uniform(pages, rate, rng):
    out = []
    for pgl in pages:
        pl = []
        for ln in pgl:
            merged, cur = [], []
            for w in ln:
                if cur and rng.random() < rate:
                    cur.extend(w)
                else:
                    if cur:
                        merged.append(cur)
                    cur = list(w)
            if cur:
                merged.append(cur)
            pl.append(merged)
        out.append(pl)
    return out


def plant_line_end(pages, rng, rate=1.0):
    out = []
    for pgl in pages:
        pl = []
        for ln in pgl:
            if len(ln) >= 2 and rng.random() < rate:
                merged = [list(w) for w in ln[:-2]]
                merged.append(list(ln[-2]) + list(ln[-1]))
                pl.append(merged)
            else:
                pl.append([list(w) for w in ln])
        out.append(pl)
    return out


def main():
    pages, total = parse()
    lines = [ln for pgl in pages for ln in pgl]
    rows = rows_of(pages)
    rng = random.Random(3301)
    keys = ["long_last", "long_first", "long_inner", "mean_last", "mean_inner", "two_last", "two_inner"]

    obs, res, nulls, perms = calibrate(rows, keys, rng)

    # position index scan, calibrated on the same permutations
    depth = max(len(ln) for ln in lines)
    pos = {}
    for idx in range(depth):
        sel = [r for r in rows if r[2] == idx]
        if len(sel) < 40:
            continue
        m = sum(r[3] for r in sel) / len(sel)
        vals = []
        for sh in perms:
            s2 = [r for r in sh if r[2] == idx]
            vals.append(sum(r[3] for r in s2) / max(len(s2), 1))
        mu = sum(vals) / len(vals)
        sd = (sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
        pos[str(idx)] = {"n": len(sel), "mean_len": m, "z": (m - mu) / sd if sd else 0.0}

    # plants: same measurement on corpora built to contain the effect H1 predicts, and one that does not
    plants = {}
    for name, pg in (("uniform_25", plant_uniform(pages, 0.25, rng)),
                     ("line_end_25", plant_line_end(pages, rng, 0.25)),
                     ("line_end_all", plant_line_end(pages, rng))):
        prows = rows_of(pg)
        _, pres, _, _ = calibrate(prows, ["long_last", "mean_last", "long_inner"], rng, rounds=120)
        plants[name] = {"words": len(prows),
                        "long_last": pres["long_last"], "mean_last": pres["mean_last"]}

    # the rune that precedes a separator, which is what H3 would need
    prev = collections.Counter()
    for ln in lines:
        for w in ln:
            if len(w) >= 2:
                prev[w[-1]] += 1
    tot = sum(prev.values())
    uni = tot / 29.0
    chi = sum((prev.get(i, 0) - uni) ** 2 / uni for i in range(29))
    geom = collections.Counter(len([r for w in ln for r in w]) for ln in lines)

    result = {
        "runes": total, "pages": len(pages), "lines": len(lines), "words": len(rows),
        "line_rune_lengths": sorted(geom.items()),
        "observed": obs, "calibration": res, "permutations": ROUNDS,
        "position_scan": pos,
        "position_scan_max_abs_z": max((abs(v["z"]), k) for k, v in pos.items()),
        "plants": plants,
        "preceding_rune_chi2_28": chi, "preceding_rune_counts": {str(k): v for k, v in sorted(prev.items())},
        "note": ("Word lengths are shuffled inside each line, so line composition and page layout are held fixed. "
                 "The line-end plant merges the last boundary of every line; the uniform plant merges 25 per cent of "
                 "all boundaries. A layout explanation of the missing breaks has to look like the first."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("corpus %d runes, %d pages, %d lines, %d words" % (total, len(pages), len(lines), len(rows)))
    print("line rune lengths: min %d median %d max %d" % (min(geom), sorted(geom.elements())[len(lines) // 2],
                                                          max(geom)))
    for k in ("long_last", "long_first", "long_inner"):
        print("  %-11s obs %.4f  null %.4f +- %.4f  z %+.2f"
              % (k, res[k]["obs"], res[k]["null_mean"], res[k]["null_sd"], res[k]["z"]))
    for k in ("mean_last", "mean_inner", "two_last", "two_inner"):
        print("  %-11s obs %.4f  null %.4f +- %.4f  z %+.2f"
              % (k, res[k]["obs"], res[k]["null_mean"], res[k]["null_sd"], res[k]["z"]))
    print("position scan max |z|: %.2f at index %s" % result["position_scan_max_abs_z"])
    for name, p in plants.items():
        print("  plant %-13s words %d  long_last z %+.2f (obs %.4f)  mean_last z %+.2f"
              % (name, p["words"], p["long_last"]["z"], p["long_last"]["obs"], p["mean_last"]["z"]))
    print("preceding-rune chi2(28) = %.1f" % chi)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
