"""P14-CHAIN: the differential screen, and how much power it actually adds over the symbol instruments.

A public laboratory reads this corpus as a chain - each rune the previous rune plus a step drawn from a flat, aperiodic keystream -
and our screens read it as a filtered additive stream.  `lane_842` showed the two readings reproduce the same statistic and that no
test on the text separates them: the step (c_i - c_(i-1)) mod 29 is flat over 1..28 and independent of the rune before it (chi-square
801.4 on 784 df).  So the choice between the readings is made by what a screen can search, not by the corpus.

Under the chain reading the keystream is the *step* stream, which is directly observable: s_i = (c_i - c_(i-1)) mod 29.  That is a much
stronger observation than it sounds.  Two consequences, and they pull in opposite directions:

  * an aperiodic step keystream (a PRNG, a keytext, a printed integer) leaves *nothing* in the symbol stream - the runes of such a chain
    are a uniform random walk with no lag relation of any kind - so every symbol screen we own is blind to it by construction;
  * a *periodic* step keystream does leave something in the symbol stream, and it is exactly what our lag tests look for: if the steps
    repeat with period p then c_(i+p) = c_i + S_p, an affine relation of slope 1 at lag p, which is the family `lane_583` and the
    audit's lag sweep already counted.

So the honest question is not "do we have the screen" but "which instruments see which chain keys".  This lane answers it by measuring
both instruments on the corpus and on plants of both kinds, and it states the one number the plan's P14 row needs: the power added.

  python3 analysis/lane_843_diff_screen.py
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
from corpus_canonical import load  # noqa: E402

N = 29
MAXLAG = 4000
Z_BAR = 4.2            # ~1e-4 two-sided, before the 4 000-lag Bonferroni (bar 5.3)


def page_steps(pg):
    """Per page, the step into each position: s_i = (c_i - c_(i-1)) mod 29. Page-local, so no false step at a page break."""
    return [np.diff(np.asarray(p, dtype=np.int64)) % N for p in pg]


def marginal(steps):
    allst = np.concatenate(steps)
    cnt = np.bincount(allst, minlength=N).astype(np.float64)
    prob = cnt / cnt.sum()
    return prob, float((prob ** 2).sum()), int(cnt[0])


def step_autocorr(steps, maxlag):
    """How often the step stream equals itself at lag p, and how far that is from the same statistic under iid steps."""
    n = sum(len(s) for s in steps)
    out = []
    for p in range(1, maxlag + 1):
        hits = 0
        pairs = 0
        for s in steps:
            if len(s) <= p:
                continue
            hits += int((s[:-p] == s[p:]).sum())
            pairs += len(s) - p
        out.append((p, hits, pairs))
    return out


def symbol_affine(pg, maxlag):
    """The strongest symbol-level test we own: at lag p, the commonest value of (c_(i+p) - c_i) mod 29, and its count.

    One shift for the whole corpus, not a separate maximum per page: under a periodic step keystream the shift S_p is the sum of the p
    steps and is the same everywhere, while a per-page maximum would add 29 chances to every page and inflate the null (the first
    version of this function did that, and its "274 lags over the bar" was the inflation, not the corpus).
    """
    out = []
    for p in range(1, maxlag + 1):
        hist = np.zeros(N, dtype=np.int64)
        pairs = 0
        for page in pg:
            a = np.asarray(page, dtype=np.int64)
            if len(a) <= p:
                continue
            hist += np.bincount((a[p:] - a[:-p]) % N, minlength=N)
            pairs += len(a) - p
        out.append((p, int(hist.max()), pairs))
    return out


def permutation_null(pg, maxlag, draws=3, seed=17):
    """The same statistic on corpora with the runes shuffled inside each page: what a flat lag profile's maximum looks like."""
    rng = np.random.default_rng(seed)
    tops = []
    for _ in range(draws):
        shuffled = [rng.permutation(np.asarray(page, dtype=np.int64)) for page in pg]
        rows = symbol_affine(shuffled, maxlag)
        tops.append(max(z_of(h, n, 1.0 / N) for _, h, n in rows))
    return tops


def z_of(hits, pairs, p0):
    sd = (pairs * p0 * (1.0 - p0)) ** 0.5
    return (hits - pairs * p0) / sd if sd > 0 else 0.0


def summarise(rows, p0):
    """The largest excess over the null, with the lag it happens at, and the count of lags over the bar."""
    tagged = [(z_of(h, n, p0), p, h, n) for p, h, n in rows]
    tagged.sort(reverse=True)
    top = tagged[0]
    over = [t for t in tagged if t[0] >= Z_BAR]
    return {"max_z": round(top[0], 3), "max_lag": top[1], "hits_at_max": top[2], "pairs_at_max": top[3],
            "lags_over_bar": len(over), "bar_z": Z_BAR,
            "lags_over_5_3": sum(1 for t in tagged if t[0] >= 5.3),
            "top5": [{"lag": t[1], "z": round(t[0], 3), "hits": t[2]} for t in tagged[:5]]}


def chunked_plant(steps, c0=0):
    """c_i = (c_(i-1) + s_i) mod 29 - the chain reading's encoder, which is its own inverse."""
    c = np.empty(len(steps) + 1, dtype=np.int64)
    c[0] = c0
    c[1:] = (c0 + np.cumsum(steps)) % N
    return c


def plant_periodic(n, rng, period=37):
    s = np.tile(rng.integers(1, N, size=period), n // period + 1)[:n]
    return s


def plant_aperiodic(n, rng):
    s = rng.integers(1, N, size=n)
    zero = rng.random(n) < 0.00664        # the repair mass the corpus shows, so the plant has 86-ish doublets too
    s[zero] = 0
    return s


def keytext_steps():
    """The library lane_841 screened, as step candidates: letters a..z taken mod 29, and 1 + letter mod 28."""
    out = []
    for path in sorted(__import__("glob").glob(os.path.join(ROOT, "data", "keys", "**", "*.txt"), recursive=True)):
        txt = io.open(path, encoding="utf-8", errors="ignore").read().lower()
        ks = np.asarray([ord(c) - 97 for c in txt if "a" <= c <= "z"], dtype=np.int64)
        if len(ks) < 200:
            continue
        name = os.path.basename(path)
        out.append((name + ":mod29", ks % N))
        out.append((name + ":1mod28", 1 + ks % (N - 1)))
    return out


def match_score(steps, cand):
    """Fraction of positions where the observed step equals the candidate, over the overlap, aligned at the start."""
    obs = np.concatenate(steps)
    m = min(len(obs), len(cand))
    if m < 200:
        return None
    return float((obs[:m] == cand[:m]).mean()), int(m)


def match_null(steps, cand, draws=24, seed=23):
    """The same match fraction when the observed steps are iid draws from their own marginal.

    The null is not 1/29 for a candidate whose own values are unevenly distributed: a text keystream is 7 per cent 'e' and 0.1 per cent
    'z', so it meets a uniform step stream at sum_v p_step(v) p_cand(v), which is what this measures instead of assuming.
    """
    obs = np.concatenate(steps)
    m = min(len(obs), len(cand))
    prob, _, _ = marginal(steps)
    rng = np.random.default_rng(seed)
    draws_out = []
    for _ in range(draws):
        sim = rng.choice(N, size=m, p=prob)
        draws_out.append(float((sim == cand[:m]).mean()))
    a = np.asarray(draws_out)
    return float(a.mean()), float(a.std(ddof=1))


def main():
    runes, pg = load()
    steps = page_steps(pg)
    prob, p0, zeros = marginal(steps)
    print("canonical: %d runes, %d pages, %d steps" % (len(runes), len(pg), sum(len(s) for s in steps)))
    print("step marginal: zero %d (%.5f), flat-elsewhere %.5f, equal-match null %.5f"
          % (zeros, prob[0], prob[1:].mean(), p0))

    out = {"runes": len(runes), "pages": len(pg), "steps": int(sum(len(s) for s in steps)),
           "zero_steps": zeros, "null_equal_rate": p0, "maxlag": MAXLAG}

    # --- the corpus, both instruments ---------------------------------------------------------------------------------------
    sa = summarise(step_autocorr(steps, MAXLAG), p0)
    sy = summarise(symbol_affine(pg, MAXLAG), 1.0 / N)
    out["corpus_step_autocorr"] = sa
    out["corpus_symbol_affine"] = sy
    print("\ncorpus, step autocorrelation 1..%d: max z %.2f at lag %d (%d/%d pairs), %d lags over %.1f, %d over 5.3"
          % (MAXLAG, sa["max_z"], sa["max_lag"], sa["hits_at_max"], sa["pairs_at_max"], sa["lags_over_bar"],
             Z_BAR, sa["lags_over_5_3"]))
    print("corpus, symbol affine at the same lags: max z %.2f at lag %d, %d lags over %.1f"
          % (sy["max_z"], sy["max_lag"], sy["lags_over_bar"], Z_BAR))
    nulls = permutation_null(pg, MAXLAG, draws=3)
    out["corpus_symbol_affine_permutation_null"] = [round(t, 3) for t in nulls]
    print("  the same statistic on 3 shuffled corpora: max z %s - the lag sweep's own null"
          % ", ".join("%.2f" % t for t in nulls))

    # --- plants: what each instrument can read ------------------------------------------------------------------------------
    rng = np.random.default_rng(11)
    n = len(runes)
    plants = {
        "periodic_37": plant_periodic(n, rng, 37),
        "periodic_211": plant_periodic(n, rng, 211),
        "aperiodic_prng": plant_aperiodic(n, rng),
    }
    out["plants"] = {}
    for tag, s in plants.items():
        c = chunked_plant(s)
        doublets = int((c[1:] == c[:-1]).sum())
        st = [np.diff(c) % N]
        ps = summarise(step_autocorr(st, MAXLAG), p0)
        ys = summarise(symbol_affine([c], MAXLAG), 1.0 / N)
        out["plants"][tag] = {"doublets": doublets, "step_screen": ps, "symbol_screen": ys}
        print("plant %-15s doublets %3d | step screen max z %8.1f at lag %4d | symbol screen max z %5.2f at lag %d"
              % (tag, doublets, ps["max_z"], ps["max_lag"], ys["max_z"], ys["max_lag"]))

    # --- the keytext library, as step keystreams ----------------------------------------------------------------------------
    obs = np.concatenate(steps)
    obs_prob, _, _ = marginal(steps)
    rng2 = np.random.default_rng(23)
    fam = []
    for tag, cand in keytext_steps():
        sc = match_score(steps, cand)
        if not sc:
            continue
        rate, m = sc
        sim = rng2.choice(N, size=(16, m), p=obs_prob)
        hits = (sim == cand[:m]).sum(axis=1) / m
        mu, sd = float(hits.mean()), float(hits.std(ddof=1))
        z = (rate - mu) / sd if sd > 0 else 0.0
        fam.append((tag, rate, mu, z, m))
    fam.sort(key=lambda t: -t[3])
    best = fam[0] if fam else None
    exp_max = (2.0 * np.log(len(fam))) ** 0.5 if fam else 0.0
    out["keytext_steps"] = {"candidates": len(fam),
                            "best": {"tag": best[0], "rate": round(best[1], 5), "null_mean": round(best[2], 5),
                                     "z": round(best[3], 2), "n": best[4]} if best else None,
                            "expected_max_z_iid": round(exp_max, 2),
                            "over_3": sum(1 for t in fam if t[3] >= 3.0),
                            "top5": [{"tag": t[0], "rate": round(t[1], 5), "z": round(t[3], 2)} for t in fam[:5]]}
    print("\nkeytext library as step keystreams: %d candidates, best %s rate %.5f against its own null %.5f (z %.2f); "
          "expected max z over %d candidates if nothing is there %.2f; %d over 3"
          % (len(fam), best[0], best[1], best[2], best[3], len(fam), exp_max, out["keytext_steps"]["over_3"]))

    # the same library, planted: a chain keytext must be read by the step screen at 100 per cent
    tag, cand = keytext_steps()[0]
    s = np.resize(cand, n)
    c = chunked_plant(s)
    got = float((np.diff(c) % N == s).mean())
    out["keytext_plant"] = {"tag": tag, "recovered": got}
    print("keytext plant (%s): the step screen recovers %.4f of the keystream; the symbol screen sees a uniform random walk"
          % (tag, got))

    with io.open(os.path.join(HERE, "lane_843_diff_screen.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_843_diff_screen.json")


if __name__ == "__main__":
    main()
