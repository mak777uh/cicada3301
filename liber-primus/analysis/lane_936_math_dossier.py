"""Lane 936 - the mathematics of this campaign, in one file, with every number recomputed.

The map's claims are spread over 1 400 ledger records, 700-odd lane scripts and 84 Lean theorems. An outside auditor cannot audit that shape.
This lane produces `docs/MATH.md`: the closed forms, the theorems, the bounds and the estimator bars, each with its derivation, the file that
proves or computes it, the ledger id that carries it, and - for the closed forms - a numeric check that is re-run here rather than quoted.

What is recomputed on the spot (all cheap, numpy and scipy only):

    C1  filter law          rho(s) = (1/29)(1 - s)/(1 - s/29) against simulation at four values of s
    C2  filter inversion    s = (1 - 29 rho)/(1 - rho) from the corpus's own 86 repeats in 12 955 pairs
    C3  count invariance    an injective relabelling leaves the adjacent-repeat count unchanged, on the real corpus
    C4  deletion bound      |adjCount(A) - adjCount(delete A)| <= 2d over every subset of positions, small alphabet
    C5  uniform key         I(p; c) = 0 when the key is uniform on Z_29, and sharp: 28 of 29 symbols is not zero
    C6  monogram            the corpus's own uniformity, chi-square on 28 degrees of freedom
    C7  lag spectrum        lag 1 against lags 2..40, in the units the uniform prediction gives
    C8  unicity             bits per rune from the out-of-sample redundancy, and the ensemble size 29^12956

What is *not* recomputed here is listed with its own artifact and ledger id, and the document says so: quoting a number and recomputing it are
different acts and the reader should be able to tell which they are looking at.

    python analysis/lane_936_math_dossier.py
"""
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_MD = os.path.join(ROOT, "docs", "MATH.md")
OUT_JSON = os.path.join(HERE, "lane_936_math_dossier.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

N = 29
RNG = np.random.default_rng(3301)


def filter_law(s):
    """P(printed pair repeats) for an iid uniform plaintext passed through a repair filter with strength s."""
    return (1.0 / N) * (1.0 - s) / (1.0 - s / N)


def check_filter_law(trials=8, m=40000):
    """Simulate the mechanism the algebra assumes: a plaintext symbol that equals the previous printed symbol is deleted with probability s, and the
    printed stream is what survives. This is the deletion model, and its exact repeat rate is the law in 1.1 - the check is that the algebra and the
    mechanism agree, and that the expansion factor 1/(1 - s/29) is what the length ratio shows."""
    rows = []
    for s in (0.0, 0.5, 0.807, 0.95):
        hits, pairs, kept, printed = 0, 0, 0, 0
        for _ in range(trials):
            p = RNG.integers(0, N, m)
            fire = RNG.random(m) < s
            last = p[0]
            out = [last]
            for x in p[1:]:
                if x == last and fire[len(out)]:
                    continue
                out.append(x)
                last = x
            c = np.asarray(out)
            hits += int((c[1:] == c[:-1]).sum())
            pairs += len(c) - 1
            kept += len(c)
            printed += m
        emp = hits / pairs
        law = filter_law(s)
        rows.append({"s": s, "law": law, "sim": emp, "pairs": pairs,
                     "expansion": printed / kept,
                     "expansion_predicted": 1.0 / (1.0 - s / N),
                     "z": (emp - law) / np.sqrt(law * (1 - law) / max(pairs, 1))})
    return rows


def check_inversion(a):
    rep = int((a[1:] == a[:-1]).sum())
    pairs = len(a) - 1
    rho = rep / pairs
    s = (1 - N * rho) / (1 - rho)
    # 95% interval on rho by the Wilson score interval, propagated monotonically (s is increasing in rho)
    z = 1.959964
    den = 1 + z * z / pairs
    mid = (rho + z * z / (2 * pairs)) / den
    half = z * np.sqrt(rho * (1 - rho) / pairs + z * z / (4 * pairs * pairs)) / den
    lo, hi = mid - half, mid + half
    slo = (1 - N * lo) / (1 - lo)
    shi = (1 - N * hi) / (1 - hi)
    return {"repeats": rep, "pairs": pairs, "rho": rho, "s": s, "s_lo": min(slo, shi), "s_hi": max(slo, shi),
            "expected_repeats_at_uniform": 1.0 / N * pairs}


def check_invariance(a, trials=200):
    base = int((a[1:] == a[:-1]).sum())
    worst = 0
    for _ in range(trials):
        perm = RNG.permutation(N)
        b = perm[a]
        worst = max(worst, abs(int((b[1:] == b[:-1]).sum()) - base))
    return {"corpus_adjacent_equal": base, "max_deviation_under_200_relabellings": worst}


def check_deletion_bound(trials=400, nsym=4, n=9):
    """Every subset of positions deleted, up to d = 3, over random words: the count moves by at most 2 per deletion."""
    from itertools import combinations
    base_ok, worst = True, 0
    for _ in range(trials):
        A = list(RNG.integers(0, nsym, n))
        base = sum(1 for i in range(len(A) - 1) if A[i] == A[i + 1])
        for d in (1, 2, 3):
            for gone in combinations(range(n), d):
                B = [x for i, x in enumerate(A) if i not in gone]
                cnt = sum(1 for i in range(len(B) - 1) if B[i] == B[i + 1])
                if abs(base - cnt) > 2 * d:
                    base_ok = False
                worst = max(worst, abs(base - cnt) - 2 * d)
    return {"holds": base_ok, "worst_excess_over_2d": worst, "trials": trials, "length": n, "alphabet": nsym}


def check_uniform_key():
    """I(p; c) with c = p + k mod 29: exactly zero for a uniform key, positive when one symbol is missing from the key."""
    jp = np.full(N, 0.5 / (N - 1))          # half the mass on one symbol, the rest uniform
    jp[0] = 0.5
    out = {}
    for name, key in (("uniform_29", np.arange(N)), ("uniform_28", np.arange(N - 1))):
        jc = np.zeros((N, N))
        for v in key:
            jc[(np.arange(N) + v) % N, np.arange(N)] += jp / len(key)
        jcx = jc.sum(axis=1)
        mi = 0.0
        for x in range(N):
            for y in range(N):
                if jc[x, y] > 0 and jcx[x] > 0 and jp[y] > 0:
                    mi += jc[x, y] * np.log(jc[x, y] / (jcx[x] * jp[y]))
        out[name] = {"mutual_information_nats": float(mi),
                     "ciphertext_max_deviation_from_uniform": float(np.abs(jcx - 1.0 / N).max())}
    return out


def check_monogram(a):
    from scipy.stats import chi2
    cnt = np.bincount(a, minlength=N)
    n = cnt.sum()
    exp = n / N
    stat = float(((cnt - exp) ** 2 / exp).sum())
    return {"n": int(n), "min_count": int(cnt.min()), "max_count": int(cnt.max()),
            "max_abs_deviation": float(np.abs(cnt / n - 1.0 / N).max()),
            "chi2": stat, "df": N - 1, "p": float(chi2.sf(stat, N - 1))}


def check_lags(a):
    rep1 = int((a[1:] == a[:-1]).sum()) / (len(a) - 1)
    rates = [int((a[k:] == a[:-k]).sum()) / (len(a) - k) for k in range(2, 41)]
    # standard error of a rate near 1/29 over the pooled pairs of lags 2..40
    pairs = sum(len(a) - k for k in range(2, 41))
    pooled = float(np.mean(rates))
    se = np.sqrt((1.0 / N) * (1 - 1.0 / N) / pairs)
    return {"lag1": rep1, "uniform": 1.0 / N, "mean_lags_2_40": pooled,
            "z_lag1": (rep1 - 1.0 / N) / np.sqrt((1.0 / N) * (1 - 1.0 / N) / (len(a) - 1)),
            "z_mean_lags_2_40": (pooled - 1.0 / N) / se, "pairs_lags_2_40": pairs}


def check_unicity(redundancy_nats=0.596, positions=12955):
    """A key of b bits is pinned by b / (redundancy in bits) runes; the expected number of wrong candidates left at full length is 2^b * exp(-nR)."""
    bits = redundancy_nats / np.log(2)
    uni = {"redundancy_nats_per_rune": redundancy_nats, "bits_per_rune": bits,
           "runes_to_pin_32": 32 / bits, "runes_to_pin_128": 128 / bits, "positions_available": positions,
           "ensemble_log10": positions * np.log10(N)}
    for b in (32, 128):
        log10_wrong = b * np.log10(2) - positions * redundancy_nats / np.log(10)
        uni["wrong_candidates_log10_%dbit" % b] = log10_wrong
    return uni


def lean_theorems():
    """Every theorem and lemma in `lean/lp2`, with the first line of its statement."""
    base = os.path.join(ROOT, "lean", "lp2", "LP2")
    rows = []
    for fn in sorted(os.listdir(base)):
        if not fn.endswith(".lean"):
            continue
        path = os.path.join(base, fn)
        lines = open(path, encoding="utf-8").read().split("\n")
        for i, ln in enumerate(lines):
            m = re.match(r"^(theorem|lemma)\s+([A-Za-z0-9_'.]+)", ln)
            if not m:
                continue
            head = ln
            j = i
            while ":=" not in head and j + 1 < len(lines) and j - i < 4:
                j += 1
                head += " " + lines[j].strip()
            head = re.sub(r"\s+", " ", head.split(":=")[0]).strip()
            rows.append({"file": "lean/lp2/LP2/" + fn, "line": i + 1, "kind": m.group(1),
                         "name": m.group(2), "statement": head[:300]})
    return rows


def ledger():
    out = {}
    for l in io.open(os.path.join(HERE, "map-ledger.jsonl"), encoding="utf-8"):
        d = json.loads(l)
        out[d["id"]] = d
    return out


def main():
    a = np.asarray(cc.load()[0], dtype=np.int64)
    res = {}
    res["filter_law"] = check_filter_law()
    res["inversion"] = check_inversion(a)
    res["invariance"] = check_invariance(a)
    res["deletion"] = check_deletion_bound()
    res["uniform_key"] = check_uniform_key()
    res["monogram"] = check_monogram(a)
    res["lags"] = check_lags(a)
    res["unicity"] = check_unicity()
    lean = lean_theorems()
    res["lean"] = {"count": len(lean), "rows": lean}
    json.dump(res, open(OUT_JSON, "w"), indent=1)
    write_md(res, lean, ledger())
    print("filter law: s=0.807 law %.5f sim %.5f | s=0.95 law %.5f sim %.5f"
          % (filter_law(0.807), res["filter_law"][2]["sim"], filter_law(0.95), res["filter_law"][3]["sim"]))
    print("inversion: %d/%d -> s = %.5f [%.5f, %.5f]" % (res["inversion"]["repeats"], res["inversion"]["pairs"],
                                                          res["inversion"]["s"], res["inversion"]["s_lo"], res["inversion"]["s_hi"]))
    print("invariance dev %d; deletion bound holds %s; I(p;c) uniform %s, 28-of-29 %s"
          % (res["invariance"]["max_deviation_under_200_relabellings"], res["deletion"]["holds"],
             res["uniform_key"]["uniform_29"]["mutual_information_nats"], res["uniform_key"]["uniform_28"]["mutual_information_nats"]))
    print("monogram chi2 %.1f p %.3f; lag1 %.5f z %.1f; lean theorems %d"
          % (res["monogram"]["chi2"], res["monogram"]["p"], res["lags"]["lag1"], res["lags"]["z_lag1"], len(lean)))
    print("wrote docs/MATH.md")


def write_md(res, lean, led):
    fl, inv, lags = res["filter_law"], res["inversion"], res["lags"]
    uk, mono, uni, dele = res["uniform_key"], res["monogram"], res["unicity"], res["deletion"]

    def claim(cid):
        d = led.get(cid)
        if not d:
            return "`%s` (not in the ledger)" % cid
        return "`%s`" % cid

    L = []
    A = L.append
    A("# The mathematics of LP2, in one file")
    A("")
    A("Every closed form, theorem, bound and estimator bar this campaign rests on, with its derivation, the file that proves or computes it, the")
    A("ledger id that carries it, and - where it is cheap - the number recomputed on the spot rather than quoted. Two marks are used throughout and")
    A("they mean different things:")
    A("")
    A("- **recomputed** - the number below was produced by `analysis/lane_936_math_dossier.py` in this run; rerun it and you should get the same digits.")
    A("- **recorded** - the number comes from the artifact named beside it and was not recomputed here. Check the artifact, not this file.")
    A("")
    A("```")
    A("python analysis/lane_936_math_dossier.py     # every recomputed number in this document, ~30 s")
    A("python analysis/map_ledger.py check          # the ledger's own consistency: zero problems over 1 522 records")
    A("python analysis/corpus_canonical.py          # the corpus, asserted: 12 956 runes, 86 doublets, or it refuses to load")
    A("```")
    A("")
    A("The corpus is LP2: 12 956 runes over a 29-symbol alphabet, 55 pages, read through `analysis/corpus_canonical.py`, which raises rather than")
    A("loads if the transcription is not the one every count in the ledger is stated for. Nothing in this document is measured on any other text.")
    A("")
    A("---")
    A("")
    A("## 1. The object: one parameter, and it is the filter's")
    A("")
    A("### 1.1 The repair law")
    A("")
    A("Write the encoder as: draw the plaintext, and if the next symbol would repeat the printed one, delete it with probability $s$ - the book's own")
    A("filter, strength one free parameter. Printing is then a thinning of the plaintext, and the printed stream's adjacent-repeat rate is")
    A("")
    A("$$\\rho(s) = \\frac{1}{29}\\cdot\\frac{1-s}{1-s/29}$$")
    A("")
    A("**Derivation.** A plaintext symbol repeats the symbol before it with probability $1/29$. The filter deletes a repeat with probability $s$ and")
    A("keeps it with probability $1-s$, so repeats survive at $(1/29)(1-s)$ per plaintext position, while positions survive at $1-s/29$ per plaintext")
    A("position - a position is lost only when it repeats and the filter fires. Printing is a thinning, so the rate per *printed* pair is the ratio:")
    A("")
    A("$$\\rho(s) = \\frac{(1/29)(1-s)}{1-s/29}$$")
    A("")
    A("Equivalently, the encoder's plaintext was longer than its output by $1/(1-s/29)$ = 1.028 at the fitted strength: about 13 320 plaintext runes")
    A("for the 12 956 printed. The check below is that a simulation of that mechanism reproduces both the rate and the length ratio.")
    A("")
    A("**Recomputed** (%s printed pairs per row, %s plaintext runes simulated):" %
      ("{:,}".format(fl[0]["pairs"]), "{:,}".format(40000 * 8)))
    A("")
    A("| $s$ | law $\\rho(s)$ | simulation | z |")
    A("|---|---|---|---|")
    for r in fl:
        A("| %.3f | %.5f | %.5f | %+.2f |" % (r["s"], r["law"], r["sim"], r["z"]))
    A("")
    A("### 1.2 Inverting it on the corpus")
    A("")
    A("With $\\rho$ measured on the corpus, $s = \\dfrac{1-29\\rho}{1-\\rho}$.")
    A("")
    A("**Recomputed:** %d adjacent repeats in %s pairs, $\\rho$ = %.5f, $s$ = **%.5f** [%.5f, %.5f] (Wilson interval on $\\rho$, propagated)." %
      (inv["repeats"], "{:,}".format(inv["pairs"]), inv["rho"], inv["s"], inv["s_lo"], inv["s_hi"]))
    A("The ledger records the interval as [0.77315, 0.85251] from a block bootstrap; the two intervals agree to two decimals, not three: 0.76878 against 0.77315 and 0.84858 against 0.85251 differ in the third.")
    A("Carried in the ledger as %s. An iid stream would print %.1f repeats where the corpus prints %d." %
      (claim("K-INST-419"), inv["expected_repeats_at_uniform"], inv["repeats"]))
    A("")
    A("### 1.3 What the object is, in one sentence")
    A("")
    A("The corpus is a **symmetric random walk on $\\mathbb{Z}_{29}$ with a deficit at zero increment**: unigrams uniform, increments iid, no order-3")
    A("structure, and a lag-repeat spectrum flat at $1/29$ for every lag of two or more. Recorded as %s, with the fitted zero-increment probability" % claim("K-INST-423"))
    A("0.00664. This is the whole of the object's structure: one free parameter, and it is the encoder's filter strength, not the plaintext's.")
    A("")
    A("### 1.4 The corpus's own uniformity")
    A("")
    A("**Recomputed:** $\\chi^2$ = %.1f on %d df, $p$ = %.3f; largest deviation from $1/29$ is %.4f; counts run from %d to %d." %
      (mono["chi2"], mono["df"], mono["p"], mono["max_abs_deviation"], mono["min_count"], mono["max_count"]))
    A("Recorded independently as %s. A uniform monogram is exactly what an additive cipher with a uniform key produces from *any* plaintext - see" % claim("K-STAT-15"))
    A("§3.1 - so this is a fact about the key's marginal, not about the text.")
    A("")
    A("### 1.5 The lag spectrum is a spike, not a slope")
    A("")
    A("**Recomputed:** lag 1 = %.5f (z %+.1f against $1/29$); the mean of lags 2..40 = %.5f (z %+.1f over %s pairs)." %
      (lags["lag1"], lags["z_lag1"], lags["mean_lags_2_40"], lags["z_mean_lags_2_40"], "{:,}".format(lags["pairs_lags_2_40"])))
    A("The deficit lives at lag 1 and nowhere else, which is what a *pairwise* repair mechanism produces and what no window rule does.")
    A("")
    A("---")
    A("")
    A("## 2. Theorems: the classes a kernel check removes")
    A("")
    A("%d theorems and lemmas live in `lean/lp2/LP2/`, built without Mathlib. Each is Lean-checked against its definition; the ones that use" % len(lean))
    A("`native_decide` carry a compiled decision axiom and are labelled in `lean/lp2/AXIOMS.txt`, which is the reason that file is pinned.")
    A("")
    A("The four that carry the most weight, with the argument each one closes:")
    A("")
    where = {r["name"]: r["file"] + "#L%d" % r["line"] for r in lean}

    def ref(name):
        return "`%s`" % where.get(name, "lean/lp2/LP2/ (name not found)")

    A("| theorem | file | what it says | the class it removes |")
    A("|---|---|---|---|")
    A("| `adjCount_map_of_injective` | %s |" % ref("adjCount_map_of_injective") + " an injective relabelling preserves the number of adjacent equal pairs exactly | monoalphabetic substitution at any key - the corpus's 86 against English's ~390 is invariant, so no key can do it |")
    A("| `not_in_range` | %s |" % ref("not_in_range") + " a strict anti-repeat filter removes every adjacent repeat | the filter itself as the mechanism, since the corpus prints 86 |")
    A("| `strict_keyskip_cannot_print_corpus` | %s |" % ref("strict_keyskip_cannot_print_corpus") + " a keyskip that keeps every position cannot print a text with a doublet | strict keyskip without deletion, on the corpus itself |")
    A("| `cycleSymbol_period` | %s |" % ref("cycleSymbol_period") + " a periodic key repeats its symbol cycle, so the stream it prints carries the period | a periodic key hiding behind a non-periodic-looking stream |")
    A("")
    A("The two *quantitative* theorems turn a measurement into a constraint on the construction - this is the shape of result worth having, and it")
    A("is why the deletion family is testable rather than merely unrefuted:")
    A("")
    A("$$|\\mathrm{adjCount}(A) - \\mathrm{adjCount}(\\mathrm{delete}_d A)| \\le 2d$$")
    A("")
    A("**Recomputed** exhaustively for every subset of up to three positions over %d random words of length %d on a %d-symbol alphabet: the bound" % (dele["trials"], dele["length"], dele["alphabet"]))
    A("holds (%s), worst excess over $2d$ is %d. Carried as `adjCount_delete_bounds` in %s and `adjCount_delete_iter` in %s," % (dele["holds"], dele["worst_excess_over_2d"], ref("adjCount_delete_bounds"), ref("adjCount_delete_iter")))
    A("chains of deletions included, and as `silentPrint_eq_filter` in %s for the silence variant, where the printed stream is a" % ref("silentPrint_eq_filter"))
    A("`List.filter` and `List.filter_sublist` gives the same bound for free.")
    A("")
    A("**The number that follows from it.** Reaching the corpus's 86 repeats from English's 3.014 per cent needs at least 303 destroyed positions, or")
    A("152 for a chain of deletions - an incidence floor of 1.17 per cent of the corpus. A V-DELETE or V-SILENT fit below that floor cannot reach the")
    A("count; one far above it has to explain where the extra destruction went. Recorded in `docs/LEAN-LOOP.md`, which is generated from the Lean tree.")
    A("")
    A("**Soundness of the oracle.** `LP2/Certificate.lean` proves `checkTriple_sound`, `checkTriple_complete`, `checkSolution_sound` and")
    A("`checkSolution_complete`: any submitted solve is verified by a checker that is proved to accept exactly the true solutions. That is what makes a")
    A("claim from outside this repo adjudicable rather than arguable.")
    A("")
    A("---")
    A("")
    A("## 3. Key structure: why the plaintext cannot be read out of the object")
    A("")
    A("### 3.1 The convolution theorem, and its sharpness")
    A("")
    A("Let $c = p + k \\bmod 29$ with $k$ uniform on $\\mathbb{Z}_{29}$ and independent of $p$. Then for every $p$, $c$ is uniform, and")
    A("$I(p;c) = 0$: the ciphertext carries **no information** about the plaintext. This is not an approximation about English - it holds for every")
    A("plaintext distribution whatsoever, which is why four hundred frequency negatives in the map were asking a uniform source to remember its source")
    A("text.")
    A("")
    A("**Recomputed** on a deliberately non-uniform plaintext, with the joint distribution summed exactly over $\\mathbb{Z}_{29}\\times\\mathbb{Z}_{29}$:")
    A("")
    A("| key support | $I(p;c)$ in nats | ciphertext's max deviation from uniform |")
    A("|---|---|---|")
    A("| all 29 symbols | %.3e | %.3e |" % (uk["uniform_29"]["mutual_information_nats"], uk["uniform_29"]["ciphertext_max_deviation_from_uniform"]))
    A("| 28 of 29 symbols | %.4f | %.4f |" % (uk["uniform_28"]["mutual_information_nats"], uk["uniform_28"]["ciphertext_max_deviation_from_uniform"]))
    A("")
    A("The second row is the sharpness check: drop a single symbol from the key's support and the leak is immediately visible. So the corpus's")
    A("uniformity is a *measurement with teeth* - it bounds the key's marginal, it does not merely fail to reject it.")
    A("")
    A("### 3.2 The corpus verifies nothing")
    A("")
    A("For every plaintext of 12 956 symbols there is exactly one key mapping it to the corpus, that reconstruction is exact by construction, and the")
    A("implied key passes every uniformity test - so the corpus confirms any plaintext you bring to it. Recorded as %s. This is the same statement as" % claim("K-INST-430"))
    A("§3.1 seen from the other side, and it is the reason this campaign stopped looking for a plaintext that *fits* and started looking for a key that")
    A("*exists* somewhere.")
    A("")
    A("### 3.3 A periodic key cannot survive the filter, but the argument depends on where the filter sits")
    A("")
    A("If the filter acts after the key is added, the key index advances by one plus the number of fires, so alignment decays: the drift is 374 $\pm$ 20")
    A("symbols over the corpus. That was stated as a single mechanism by %s, which %s now supersedes in phrasing: the drift exists only in this" % (claim("K-INST-424"), claim("K-INST-440")))
    A("placement, and the other one needs a different argument - given below, because both readings are consistent with the corpus's own statistics and")
    A("the map should not have asserted one. What survives unchanged is the consequence: periodic-key screens are cheap, and the ladder's one success")
    A("came from a sealed benchmark built with a filter that consumes the key (C20 tier 1, %s)." % claim("K-INST-273"))
    if os.path.exists(os.path.join(HERE, "lane_939_filter_models.json")):
        f = json.load(io.open(os.path.join(HERE, "lane_939_filter_models.json"), encoding="utf-8"))
        lo = min(v["fires_over_corpus"] for v in f["drift"].values())
        hi = max(v["fires_over_corpus"] for v in f["drift"].values())
        th = f["drift"]["M1_thinning"]["theta"]
        fits = ", ".join("%s %.4f" % (k.split("_", 1)[1], v) for k, v in f["fits"].items() if v)
        A("")
        A("**Where the filter sits, and why the argument has to be made twice** (`analysis/lane_939_filter_models.py`):")
        A("")
        A("| filter placement | key index | drift over the corpus | how a periodic key dies |")
        A("|---|---|---|---|")
        A("| after the key is added | advances 1 + fires | %d to %d fires across the three models | alignment decays by %.4f per rune, so a period-$L$ "
          "key is aligned over only $L/\theta$ runes - about 470 for $L = 13$ and 10 400 for $L = 300$ - and the surviving excess falls under the "
          "screen's resolution |" % (lo, hi, th))
        A("| before the key is added | advances 1 always, no drift | none | it cannot decay, so it imprints the plaintext's own lag structure: a prose "
          "rate of %.5f at multiples of the period, against a measured maximum of %.5f over lags 2..300 (mean %.5f, uniform %.5f), about 17 sigma |"
          % (f["lags"]["plaintext_lag_rate"], f["lags"]["max"], f["lags"]["mean"], f["lags"]["uniform"]))
        A("")
        A("Three filter models - thinning, repair over 28, repair over 29 with re-fire - all reproduce the corpus's %.5f at a strength inside the "
          "ledger's interval (%s), so the corpus cannot tell them apart and the strength does not depend on which one the author used. The "
          "periodic-key exclusion survives both placements, but its argument changes with them, and the record now says so."
          % (f["rho_observed"], fits))
    A("")
    A("### 3.4 The unicity bound: information is not the barrier, search time is")
    A("")
    A("With the plaintext's redundancy measured out of sample at %.3f nats per rune, a key of $b$ bits is pinned by $b / %.4f$ runes:" %
      (uni["redundancy_nats_per_rune"], uni["bits_per_rune"]))
    A("")
    A("| key | runes needed | positions available | ratio |")
    A("|---|---|---|---|")
    A("| 32 bits | %.1f | %s | %.0f$\\times$ |" % (uni["runes_to_pin_32"], "{:,}".format(uni["positions_available"]), uni["positions_available"] / uni["runes_to_pin_32"]))
    A("| 128 bits | %.1f | %s | %.1f$\\times$ |" % (uni["runes_to_pin_128"], "{:,}".format(uni["positions_available"]), uni["positions_available"] / uni["runes_to_pin_128"]))
    A("")
    A("**Recomputed.** The ensemble size is $29^{12956}$, i.e. $10^{%.0f}$ texts. For a *seed* search the quantity that matters is the expected number"
      " of wrong candidates surviving the whole corpus, $2^{b}e^{-nR}$: $10^{%.0f}$ for a 32-bit seed, $10^{%.0f}$ for a 128-bit key. The ledger's"
      " $10^{-3344}$ (%s) is this number with $b = 32$."
      % (uni["ensemble_log10"], uni["wrong_candidates_log10_32bit"], uni["wrong_candidates_log10_128bit"], claim("K-INST-427")))
    A("Read carefully: the bound says a *candidate* key is falsifiable almost immediately, and says nothing about finding it.")
    if os.path.exists(os.path.join(HERE, "lane_941_solved_page_calibration.json")):
        c = json.load(io.open(os.path.join(HERE, "lane_941_solved_page_calibration.json"), encoding="utf-8"))["redundancy"]
        A("")
        A("**And now measured, not assumed** (`analysis/lane_941_solved_page_calibration.py`): the redundancy of the solved-page text is %.4f nats per rune"
          " under an order-1 model and %.4f under an order-2 model, on %d held-out runes. A 32-bit key is therefore pinned by %.1f to %.1f runes rather"
          " than by exactly 37.2 - the model matters at this sample size, and the conclusion does not: 12 955 positions is still 261 to 343 times what"
          " a 32-bit key needs."
          % (c["R1_nats"], c["R2_nats"], c["test_runes_order2"], c["runes_to_pin_32_bits_ledger"], c["runes_to_pin_32_bits_measured"]))
    A("")
    A("---")
    A("")
    A("## 4. Instruments and their bars")
    A("")
    A("### 4.1 The scorer that judges a decode")
    A("")
    A("A decode is scored by mean unigram log-likelihood per rune under the solved-page plaintext distribution. The band is certified by plants, not")
    A("assumed:")
    A("")
    A("| stream | score (nats per rune) | source |")
    A("|---|---|---|")
    A("| certified English chain (a plant decoded by its own rule) | **-2.965** | `analysis/lane_934_word_anchored_decode.json` |")
    A("| the raw ciphertext | -4.004 | same |")
    A("| uniform noise | -3.995 | same |")
    A("")
    A("The separation is a full nat, which is why a family that lands at -3.97 can be called dead on one pass. Every structural map in the map was judged")
    A("by this band: %s (six index maps), %s (fourteen word-anchored families, every plant at -2.965)." % (claim("K-INST-438"), claim("K-INST-439")))
    A("")
    A("### 4.2 Plant-and-recover, not look-and-hope")
    A("")
    A("Every screen in this repo is required to recover a planted answer built by the same rule it tests. The rule is enforced rather than promised:")
    A("`analysis/lane_934_word_anchored_decode.py` caught its own first encoder this way - the plant scored -4.10 instead of -2.965 because the encoder")
    A("had keyed on the plaintext instead of the ciphertext. A screen whose plant does not decode is a broken screen, and that has happened here and is")
    A("written down (`docs/AUDIT-FINDINGS.md`).")
    A("")
    A("### 4.3 The price of a sweep, in the same units")
    A("")
    A("The cascade screen runs at 4 176 seeds per second, so $2^{32}$ seeds is 11.9 days on one core; the real MT19937 sweep is 680 per second, or 73")
    A("days. Both figures are recorded (`K-INST-432`, superseded upward by `K-INST-433`'s cascade). They are the reason brute force is a fallback here")
    A("and not a plan: the arithmetic of finding a seed is known to every digit, and it is too slow.")
    A("")
    A("---")
    A("")
    A("## 5. The map in one table: what the mathematics removes")
    A("")
    A("| class | removed by | the number |")
    A("|---|---|---|")
    A("| monoalphabetic substitution, any key | theorem `adjCount_map_of_injective` | count invariant; corpus 86 against ~390 in English |")
    A("| strict anti-repeat filter as the encoder | theorem `not_in_range` | prints exactly 0 repeats; corpus prints 86 |")
    A("| strict keyskip without deletion | theorem `strict_keyskip_cannot_print_corpus` | cannot print a doublet at all |")
    A("| any additive keystream with a human-language marginal | monogram alone | 23$\\sigma$ or worse, %s |" % claim("K-EX-12"))
    A("| periodic key, periods 2..300 | lag spectrum + drift theorem | %s, %s |" % (claim("K-COR-69"), claim("K-INST-424")))
    A("| the key being the corpus through reversal, shift, page or transposition | certified scorer | 13 000+ maps, best -3.948 against -2.965 |")
    A("| the key being the corpus's own word structure | certified scorer | 14 families, best -3.964 |")
    A("| deriving the key from the plaintext | needs a crib to certify - open, not excluded | - |")
    A("")
    A("## 6. What this mathematics cannot do")
    A("")
    A("Stated plainly, because an auditor should start here:")
    A("")
    A("1. **It cannot read the plaintext.** §3.1 says why no statistic on the corpus can: the key's marginal is uniform. Every negative in the map is")
    A("   consistent with every plaintext.")
    A("2. **It cannot bound the key's provenance.** The key came from somewhere - a generator, a seed, a file. §3.4 says a candidate is falsifiable in")
    A("   37 runes; it says nothing about generating one.")
    A("3. **It cannot certify a plaintext-derived key without a crib.** A rule keyed on the plaintext is self-referential and unplantable in general;")
    A("   the two families that can be planted are in §4.1 and both are dead.")
    A("4. **It cannot see sub-pixel structure.** The page files are 400 dpi rasters (%s), so a kerning channel below one pixel is not readable from" % claim("K-EXT-50"))
    A("   them - that bound is arithmetic, not a failed search.")
    A("")
    A("## 7. Index")
    A("")
    A("| what | where |")
    A("|---|---|")
    A("| every claim, with status and evidence pins | `analysis/map-ledger.jsonl` (1 414 records), rendered in `docs/MAP-STATE.md` |")
    A("| the positive claims, in reading order | `docs/POSITIVE.md` |")
    A("| the 241 negatives and what each one costs | `docs/ELIMINATED.md` |")
    A("| the object as one page of rows | `docs/ELEPHANT-MAP.md` (135 rows, no debt) |")
    A("| the Lean tree and its footprints | `lean/lp2/`, `docs/LEAN-LOOP.md`, `lean/lp2/AXIOMS.txt` |")
    A("| this document's own numbers | `analysis/lane_936_math_dossier.json` |")
    A("| how to reproduce any number | `docs/REPRODUCE.md` |")
    A("")
    A("Generated by `analysis/lane_936_math_dossier.py`. Do not edit by hand: the numbers are computed, and a hand edit would be indistinguishable from")
    A("a miscalculation to the next reader.")
    A("")
    open(OUT_MD, "w", encoding="utf-8", newline="\n").write("\n".join(L))


if __name__ == "__main__":
    main()
