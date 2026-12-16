"""How many line breaks in the LP2 transcription fall *inside* a word? The one parameter the profile depends on.

`K-INST-412` compared LP2's word-length profile with three prose registers and concluded that about a quarter of its
word breaks are lost. `lane_907` then found that the tokens at both edges of a line are systematically shorter than
interior tokens (mean length at a line end 3.47 against 4.17, z = -7.2; long-word share 0.099 against 0.152,
z = -4.0) and that a merge concentrated at line ends would move the statistic the other way by twenty sigma. That is
the signature of a line set to a fixed measure: the transcription breaks the text at the measure, so the token before
a break and the token after it can be two halves of one word, and the pair is short on both sides.

This lane measures the consequence instead of assuming it. The transcription is parsed into lines, words are split at
`-` and `.` *inside* a line only, and then one parameter is swept:

    q = the rate at which a line break falls inside a word, i.e. the last token of a line continues into the first
        token of the next one.

At q = 0 every line break is a word boundary; at q = 1 every line break splits a word. LP2's profile is computed on
both ends of the sweep and compared by chi-square distance with Wells, Douay-Rheims and Emerson transliterated through
the same gematria table, so the registers are untouched by the parameter and stay the reference the profile has to sit
inside. The lane reports the q that minimises the distance to each register, and that distance against the distance
between two real registers, which is what "inside the space of prose" means in this map.

    python3 analysis/lane_908_linebreak_fragments.py
"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_908_linebreak_fragments.json")
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
CANON = 12956
MAXLEN = 8
WORD_SEPS = "-."
REG = ["Wells, The Time Machine", "Douay-Rheims (committed fallback)", "Emerson, Essays First Series"]


def parse():
    txt = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, total = [], 0
    for chunk in txt.split("%"):
        lines = []
        for raw in chunk.split("\n"):
            words, cur = [], []
            for ch in raw:
                if ch in RUNES:
                    cur.append(RUNES.index(ch))
                elif ch in WORD_SEPS and cur:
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


def profile(lengths):
    n = len(lengths)
    shares = [sum(1 for x in lengths if x == L) / n for L in range(1, MAXLEN + 1)]
    return shares + [sum(1 for x in lengths if x > MAXLEN) / n]


def merged(pages, q):
    """Word lengths with the line break inside a word at rate q, applied at a fixed pseudo-random subset."""
    lengths = []
    idx = 0
    for pgl in pages:
        ws_all = []
        carry = None
        for ln in pgl:
            ws = [list(w) for w in ln]
            if carry is not None and ws:
                ws[0] = carry + ws[0]
                carry = None
            if ws and ((idx * 7919) % 1000) < int(round(q * 1000)):
                carry = ws[-1]
                ws = ws[:-1]
            idx += 1
            ws_all.extend(ws)
        if carry is not None:
            ws_all.append(carry)
        lengths.extend(len(w) for w in ws_all)
    return lengths


def chi2(p, q):
    return sum((a - b) ** 2 for a, b in zip(p, q))


def main():
    pages, total = parse()
    lines = [ln for pgl in pages for ln in pgl]
    regs = json.load(io.open(os.path.join(HERE, "lane_904_word_length_histogram.json"), encoding="utf-8"))
    ref = {}
    for name in REG:
        shares = [s / 100.0 for s in regs["shares_1_to_8"][name]]
        ref[name] = shares + [1.0 - sum(shares)]
    wells_dra = chi2(ref[REG[0]], ref[REG[1]])
    wells_eme = chi2(ref[REG[0]], ref[REG[2]])

    swept = {}
    for step in range(0, 101, 2):
        q = step / 100.0
        lengths = merged(pages, q)
        p = profile(lengths)
        swept["%.2f" % q] = {"words": len(lengths), "mean": sum(lengths) / len(lengths),
                             "profile": p, "distance": {name: chi2(p, ref[name]) for name in REG}}

    best = {}
    for name in REG:
        q, row = min(swept.items(), key=lambda kv: kv[1]["distance"][name])
        best[name] = {"q": float(q), "distance": row["distance"][name], "words": row["words"],
                      "mean": row["mean"], "below_register_pair": row["distance"][name] < min(wells_dra, wells_eme)}

    edge = {"first": [], "last": [], "inner": []}
    for ln in lines:
        for i, w in enumerate(ln):
            key = "first" if i == 0 else ("last" if i == len(ln) - 1 else "inner")
            edge[key].append(len(w))
    edge_stats = {k: {"n": len(v), "mean": sum(v) / len(v),
                      "one": sum(1 for x in v if x == 1) / len(v),
                      "two": sum(1 for x in v if x == 2) / len(v),
                      "long": sum(1 for x in v if x >= 7) / len(v)} for k, v in edge.items()}

    result = {
        "runes": total, "lines": len(lines),
        "q0": swept["0.00"], "q1": swept["1.00"],
        "sweep": swept, "best_q_per_register": best,
        "edge_token_stats": edge_stats,
        "register_profiles": ref,
        "wells_vs_dra": wells_dra, "wells_vs_eme": wells_eme,
        "note": ("q is applied at a fixed pseudo-random subset of the line boundaries, so each step of the sweep is "
                 "one exact corpus rather than a Monte-Carlo draw; q = 0 treats every line break as a word boundary "
                 "and q = 1 as a break inside a word."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("corpus %d runes, %d lines" % (total, len(lines)))
    for k in ("first", "last", "inner"):
        e = edge_stats[k]
        print("  %-5s n %4d mean %.3f one %.3f two %.3f long %.3f"
              % (k, e["n"], e["mean"], e["one"], e["two"], e["long"]))
    for q in ("0.00", "0.10", "0.20", "0.30", "0.40", "0.50", "0.70", "1.00"):
        s = swept[q]
        print("  q %s words %4d mean %.3f  d(wells) %.4f  d(dra) %.4f  d(eme) %.4f"
              % (q, s["words"], s["mean"], s["distance"][REG[0]], s["distance"][REG[1]], s["distance"][REG[2]]))
    print("  registers: wells-dra %.4f  wells-eme %.4f" % (wells_dra, wells_eme))
    for name, b in best.items():
        print("  best q %-32s %.2f  d %.4f  mean %.3f  words %d  inside register space: %s"
              % (name, b["q"], b["distance"], b["mean"], b["words"], b["below_register_pair"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
