#!/usr/bin/env python3
"""C5b misspecification grid: what an instrument has to survive before 0.80 on one planted shape means anything.

C5b hands a contributor one alternative - sixteen hidden sessions, a 1.8x rate contrast, alternating, unequal
lengths - and a finish line of power 0.80 at a 5 per cent false-win rate. A statistic that reaches 0.80 there
has been tuned to that one shape, and the question asked next in the thread is the one that decides what the
instrument *is*: how does it behave when the truth has a different shape? LP2's own session structure, if it
has one, is unknown, so an instrument that only works at sixteen sessions and 1.8x says nothing about the book.

This grid holds both classes fixed in everything the challenge already fixed - its increment law, its rejection
sampling into T7 in [0.380, 0.46] and 62-110 doublet sites, its 12,956-rune page layout - and moves only the
shape of the planted mechanism:

    n_blocks   4, 8, 16, 32, 64     hidden sessions
    contrast   1.5, 1.8, 2.5        rate ratio between neighbouring sessions
    shape      step                 the challenge's own draw (unequal lengths, alternating slow/fast)
               equal                equal-length sessions, 10 per cent jitter
               rand                 unequal lengths, rates drawn i.i.d. on the contrast band - NOT alternating,
                                    so two fast sessions can sit next to each other
               rw                   random-walk rates at sixteen-block resolution: drift, not sessions
               ramp                 monotone drift, one direction, no change point at all

and scores eight quantities on every cell:

    dispersion at B = 16, 48, 144, 432 blocks
    multi-scale z-max: max over B in {8,16,32,64,128,256,432} of (Pearson/(B-1) - 1) / sqrt(2/(B-1))
    free change-point scan, three cuts on a 24-point grid (the maintainer's own state of the art here)
    plug-in likelihood ratio given the true boundaries (PLANT CONTROL - not a submission, never is)

Pre-registration, written before the run:

  * the multi-scale statistic uses the multinomial mean and standard deviation of Pearson's statistic, 1 and
    sqrt(2/(B-1)), so it carries no fitted parameter and cannot be tuned to a cell;
  * a cell is *decidable* when the ceiling - the Neyman-Pearson statistic given the true boundaries AND the true
    rates - reaches power 0.80 in it; a detector is judged only on decidable cells. The first draft of this rule
    named the plug-in plant control instead, which is not an upper bound: with four sessions and a 1.5x
    contrast the plug-in fit reaches 0.05 while an honest block statistic reaches 0.47 in the same cell, so the
    control would have retired a cell that is detectable. Both references are reported;
  * the null side of both references is drawn from the cell's own shape prior, never from the challenge's
    default, for the same reason: sixteen segments fitted to null noise is more freedom than four segments
    fitted to the alternative;
  * the chance class is one set of streams shared by every cell, which is exact rather than a shortcut: a
    constant-rate stream has no shape, so its shape axis is empty;
  * the instrument is the detector with the highest minimum power over decidable cells, subject to a simulated
    false-win rate of at most 0.05 in every cell;
  * if no detector reaches 0.80 in every decidable cell, the deliverable is the fragility map itself - which
    shapes a fixed-block statistic is blind to, and how much power the honest instrument keeps.

Run against the upstream tree this project pins; every file it depends on is hashed before anything is scored:

    python3 analysis/c5b_misspec_grid.py --challenges /path/to/cicada3301/challenges --json grid.json
    python3 analysis/c5b_misspec_grid.py --challenges ... --quick     # smoke test, 40 + 10 streams
"""
import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np

# the checker this tree ran C5b against (upstream 2742bd1, and the same bytes in the release tarball)
NL = chr(10)
PIN = {
    "challenges/c5b_t7_gate.py": "fd248a5ec00d14ef3d64a8d3b8c8ce86282778c163bdee00bd4a77990a1a5046",
    "challenges/c5_t7_mechanism.py": "adbd822b196bbe04b8f62d0f7f50d16bd900f573d8f485cd1ebbe62ddddd6bf2",
    "challenges/_common.py": "aad414f252a25be27f71787fc8a747bce5f166b861f8a0026b5ab605752aa030",
    "liber-primus/analysis/round44/W2-B3-doublet-sites/b3lib.py":
        "8538c434c7f6dc025ede8a0828e4d7c18e9187eaf8c42bf28b3f991c79cda686",
}
BS = (8, 16, 32, 64, 128, 256, 432)
DISP_B = (16, 48, 144, 432)
N_CHANCE = 200
N_MECH = 40
SEED = 4242
C5B_DEFAULT = dict(n_blocks=16, contrast=1.8, shape="step")
CELLS = [dict(n_blocks=b, contrast=c, shape="step") for b in (4, 8, 16, 32, 64) for c in (1.5, 1.8, 2.5)]
CELLS += [dict(n_blocks=b, contrast=c, shape="equal") for b in (4, 8, 16, 32, 64) for c in (1.5, 1.8, 2.5)]
for _shape in ("rand", "rw", "ramp"):
    CELLS += [dict(n_blocks=16, contrast=c, shape=_shape) for c in (1.5, 1.8, 2.5)]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tree(root):
    """Import the challenge modules from the pinned tree, refusing if any dependency moved."""
    root = os.path.abspath(root)
    if os.path.basename(root) == "challenges":
        root = os.path.dirname(root)
    bad = []
    for rel, want in PIN.items():
        path = os.path.join(root, rel)
        got = sha256(path) if os.path.exists(path) else "missing"
        if got != want:
            bad.append("%s: %s" % (rel, got))
    if bad:
        raise SystemExit("the challenge tree is not the pinned one:\n  " + "\n  ".join(bad))
    sys.path.insert(0, os.path.join(root, "challenges"))
    import _common as C          # noqa: E402
    import c5b_t7_gate as G      # noqa: E402
    return root, C, G


# ---------------------------------------------------------------- the mechanism's shape
def session_rates_shape(rng, n, n_blocks, contrast, shape, support=16):
    """Piecewise-constant doublet rate, mean-matched to BASE whatever the contrast.

    step   the challenge's own draw: n_blocks-1 cuts anywhere in the middle 80 per cent
    equal  n_blocks of about n/n_blocks runes, 10 per cent jitter, so the cuts cannot be guessed from a grid
    rand   the same kind of cuts, but the rates are i.i.d. on [1/contrast, contrast] - no alternation, so
           neighbouring sessions can both be fast
    rw     a random walk on log rate at sixteen-block resolution, recentred so its geometric mean is 1: drift
           with no session structure to find
    ramp   no change point: one monotone drift, held at sixteen-block resolution so the plug-in control has
           boundaries to be given like every other shape
    """
    if shape in ("ramp", "rw"):
        bounds = np.linspace(0, n, support + 1).astype(int)
        lens = np.diff(bounds).astype(float)
        if shape == "ramp":
            raw = np.linspace(1.0 / contrast, contrast, support)
        else:
            walk = np.cumsum(rng.normal(0.0, 0.5 * np.log(contrast), support))
            raw = np.exp(walk - walk.mean())
        r = raw * (base() * lens.sum()) / (raw * lens).sum()
        return bounds, np.clip(r, 1e-4, 0.999)
    if shape == "equal":
        lens = (n / n_blocks) * (1.0 + rng.uniform(-0.1, 0.1, n_blocks))
        lens = n * lens / lens.sum()
        bounds = np.concatenate(([0], np.round(np.cumsum(lens)).astype(int)))
        bounds[0], bounds[-1] = 0, n
        bounds = np.unique(bounds)
    else:
        cuts = np.sort(rng.choice(np.arange(n // 10, n - n // 10), size=n_blocks - 1, replace=False))
        bounds = np.concatenate(([0], cuts, [n]))
    lens = np.diff(bounds).astype(float)
    if shape == "rand":
        raw = rng.uniform(1.0 / contrast, contrast, len(bounds) - 1)
        r = raw * (base() * lens.sum()) / (raw * lens).sum()
        return bounds, np.clip(r, 1e-4, 0.999)
    r = np.array([1.0 / contrast if i % 2 == 0 else contrast for i in range(len(bounds) - 1)])
    if rng.random() < 0.5:
        r = r[::-1]
    r = r * (base() * lens.sum()) / (r * lens).sum()
    return bounds, np.clip(r, 1e-4, 0.999)


def base():
    return 86 / 447


def make_mech(G, C, k, seed, page, cell, max_draws=20000, budget=None):
    """k accepted streams of the cell's shape, rejection-sampled by the challenge's own rule.

    The draw cap and the cell budget are not shortcuts, they are part of what is being measured: at sixty-four
    sessions and a 2.5x contrast almost no draw lands inside the T7 band, so the challenge's own matching rule
    cannot even *supply* a mechanism class of that shape. A cell that runs out of draws is reported as such
    rather than as a power number computed from three streams.
    """
    out, tries, n = [], 0, len(page)
    t_start = time.time()
    for i in range(k):
        j = 0
        while True:
            rng = np.random.default_rng([seed, 0 if cell is None else 1 + CELLS.index(cell), i, j])
            if cell is None:                                   # chance: the checker's own generator
                x, _none = G.chance_filter(rng, page, want_truth=True)
                # the plant control on a chance stream gets boundaries from the same prior, not the empty set
                truth = session_rates_shape(rng, n, C5B_DEFAULT["n_blocks"], C5B_DEFAULT["contrast"],
                                            C5B_DEFAULT["shape"])
            else:
                bounds, r = session_rates_shape(rng, n, cell["n_blocks"], cell["contrast"], cell["shape"])
                p0 = np.empty(n)
                for b in range(len(r)):
                    p0[bounds[b]:bounds[b + 1]] = r[b] / C.N
                x, truth = G.increments(rng, p0), (bounds, r)
            tries += 1
            sites, r1 = G.fast_admit(x)
            if G.T7_REAL <= r1 <= G.T7_HI and G.SITES_LO <= sites <= G.SITES_HI:
                ok, s = G.admitted(x, page)
                if ok:
                    out.append((x, truth, s))
                    break
            j += 1
            if j > max_draws:
                return out, tries, "draw cap"
            if budget is not None and time.time() - t_start > budget:
                return out, tries, "cell budget"
    return out, tries, None


# ---------------------------------------------------------------- the statistics
def sites_of(x):
    a = np.asarray(x)
    return np.flatnonzero(a[1:] == a[:-1]) + 1


def dispersion(x, B):
    """Pearson over B-1 on doublet-site counts in B equal blocks: 1.0 is a constant rate."""
    a = np.asarray(x)
    s = sites_of(a)
    if len(s) < 8:
        return 0.0
    edges = np.linspace(0, len(a), B + 1).astype(int)
    idx = np.clip(np.searchsorted(edges, s, side="right") - 1, 0, B - 1)
    counts = np.bincount(idx, minlength=B).astype(float)
    e = counts.sum() / B
    return float(((counts - e) ** 2 / e).sum() / (B - 1))


def zmax(x):
    """Scale-free: each block count is standardised with its own multinomial sd, then the best scale is kept."""
    return max((dispersion(x, B) - 1.0) / np.sqrt(2.0 / (B - 1)) for B in BS)


def scan_counts(sites, n, grid):
    """Free three-cut scan, computed from the site counts at the grid points alone.

    Same quantity as the checker's reference scan (a Poisson piecewise-rate log-likelihood ratio against one
    constant rate), evaluated from cumulative counts instead of re-reading the sites for every candidate.
    """
    tot = len(sites)
    if tot == 0:
        return 0.0
    cnt = np.searchsorted(sites, grid)                    # sites strictly before each grid point
    lam0 = tot / n
    best = 0.0
    m = len(grid)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                seg = ((grid[i] - 0, cnt[i]), (grid[j] - grid[i], cnt[j] - cnt[i]),
                       (grid[k] - grid[j], cnt[k] - cnt[j]), (n - grid[k], tot - cnt[k]))
                s = 0.0
                for w, c in seg:
                    if w > 0 and c > 0:
                        s += c * np.log(c / w)
                val = s - tot * np.log(lam0)
                if val > best:
                    best = val
    return float(best)


def scan(x, page):
    a = np.asarray(x)
    return scan_counts(sites_of(a), len(a), np.linspace(len(a) // 10, len(a) - len(a) // 10, 24).astype(int))


def oracle(x, truth, G):
    """Plant control: the plug-in likelihood ratio at the true boundaries. Never a submission."""
    a = np.asarray(x)
    return float(G._pois_lr(G.B.sites(a), len(a), list(np.asarray(truth[0]))))


def ceiling(x, truth, G):
    """The information bound for the cell: the Neyman-Pearson statistic when the rates are known too.

    Nothing can beat it, so its power is the most any statistic could have against this alternative - which is
    what decides whether a weak number is the statistic's fault or the alternative being invisible.
    """
    a = np.asarray(x)
    s = G.B.sites(a)
    if len(s) == 0:
        return 0.0
    bounds, r = np.asarray(truth[0]), np.asarray(truth[1], dtype=float)
    blk = (np.clip(np.searchsorted(bounds[1:-1], s, side="right"), 0, len(r) - 1)
           if len(bounds) > 2 else np.zeros(len(s), dtype=int))
    return float(np.sum(np.log(r[blk] / base())))


FIXED = [("disp16", lambda x, t, G: dispersion(x, 16)),
         ("disp48", lambda x, t, G: dispersion(x, 48)),
         ("disp144", lambda x, t, G: dispersion(x, 144)),
         ("disp432", lambda x, t, G: dispersion(x, 432)),
         ("zmax", lambda x, t, G: zmax(x)),
         ("scan3", lambda x, t, G: scan(x, None))]
GIVEN = [("oracle", oracle), ("ceiling", ceiling)]
DETECTORS = FIXED + [(n, lambda x, t, G, f=f: f(x, t, G)) for n, f in GIVEN]


def score_fixed(streams, G):
    """The six statistics that do not need the cell's shape - their null distribution is the same everywhere."""
    out = {name: [] for name, _ in FIXED}
    for x, truth, _s in streams:
        for name, fn in FIXED:
            out[name].append(fn(x, truth, G))
    return out


def score_given(streams, G, cell, tag):
    """The two references, which do need it: on a chance stream the boundaries and rates come from the same
    shape prior the mechanism class is drawn from, which is the only way their power is measured fairly.

    The default prior for the chance side (16 sessions, 1.8x) is what the checker itself does, and it is wrong
    here: a 16-segment plug-in fit on null data beats a 4-segment fit on mechanism data, and the reference then
    reports power for a null it was handed more freedom than the alternative."""
    rng = np.random.default_rng([SEED, tag])
    out = {name: [] for name, _ in GIVEN}
    for x, truth, _s in streams:
        t = truth if truth is not None else session_rates_shape(
            rng, len(x), cell["n_blocks"], cell["contrast"], cell["shape"])
        for name, fn in GIVEN:
            out[name].append(fn(x, t, G))
    return out


def summarise(rows):
    """Per-detector power over the cells that can carry the judgement.

    A cell is usable when its ceiling reaches 0.80 (so the alternative is there to be found) and when the
    challenge's T7 band actually supplied a mechanism class for it, at least half of the requested streams.
    Cells that ran out of draws are reported on their own line: that they cannot be sampled is a fact about the
    matching rule, not a power number.
    """
    out, short = {}, [r for r in rows if r["streams"] < 20]
    usable = [r for r in rows if r["ceiling"]["power"] >= 0.80 and r["streams"] >= 20]
    for name, _fn in DETECTORS:
        pw = [r[name]["power"] for r in usable]
        sz = [r[name]["size"] for r in rows]
        out[name] = {"decidable_cells": len(pw),
                     "min_power": min(pw) if pw else None,
                     "mean_power": float(np.mean(pw)) if pw else None,
                     "max_size": max(sz),
                     "worst_cell": (min(usable, key=lambda r: r[name]["power"])["cell"] if pw else None)}
    return out, usable, short


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--challenges", required=True, help="the pinned upstream tree")
    ap.add_argument("--json", help="write the grid here")
    ap.add_argument("--text", help="write the readable summary here")
    ap.add_argument("--quick", action="store_true", help="smoke test: 40 chance and 10 mechanism streams")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--resummarize", help="rebuild the summary and the readable text from an existing JSON")
    ap.add_argument("--cell-budget", type=float, default=120.0,
                    help="seconds a cell may spend rejection-sampling before it is reported short")
    a = ap.parse_args()
    n_chance, n_mech = (40, 10) if a.quick else (N_CHANCE, N_MECH)
    lines = []

    if a.resummarize:                       # the grid takes long enough that its summary must be rebuildable
        d = json.load(open(a.resummarize))
        rows = d["cells"]
        n_mech = d["streams"]["mech"]
        summary, usable, short = summarise(rows)
        out_lines = ["tree %s   %d cells   %d chance streams   %d mechanism streams per cell"
                     % (d["tree"], len(rows), d["streams"]["chance"], n_mech),
                     "  usable cells: %d of %d (ceiling >= 0.80 and at least 20 accepted streams)"
                     % (len(usable), len(rows)), ""]
        if short:
            out_lines.append("  cells the challenge's own T7 band could not supply a mechanism class for: "
                             + ", ".join("%s/%d/%.1f (%d of %d)"
                                         % (r["cell"]["shape"], r["cell"]["n_blocks"], r["cell"]["contrast"],
                                            r["streams"], n_mech) for r in short))
            out_lines.append("")
        names = [n for n, _ in DETECTORS]
        out_lines.append("  %-6s %-5s %5s " % ("shape", "nb", "c") + " ".join("%7s" % n for n in names))
        for r in rows:
            out_lines.append("  %-6s %-5d %5.1f " % (r["cell"]["shape"], r["cell"]["n_blocks"], r["cell"]["contrast"])
                             + " ".join("%7s" % ("%.3f/%.2f" % (r[n]["size"], r[n]["power"])) for n in names)
                             + ("" if r["streams"] >= 20 else "   (%d of %d streams)" % (r["streams"], n_mech)))
        out_lines.append("")
        out_lines.append("  %-8s %8s %8s %9s   worst usable cell" % ("detector", "min pow", "mean pow", "max size"))
        for n in names:
            sm = summary[n]
            out_lines.append("  %-8s %8s %8s %9.3f   %s"
                             % (n,
                                "-" if sm["min_power"] is None else "%.3f" % sm["min_power"],
                                "-" if sm["mean_power"] is None else "%.3f" % sm["mean_power"],
                                sm["max_size"], sm["worst_cell"]))
        out_lines.append("")
        if "lp2" in d:
            out_lines.append("  LP2  " + " ".join("%7s" % ("%.2f" % d["lp2"][n]) for n in d["lp2"]))
            out_lines.append("  LP2 percentile in the chance class: " + " ".join(
                "%s %.2f" % (n, v) for n, v in d["lp2_percentile"].items()))
        d["summary"] = summary
        d["usable_cells"] = len(usable)
        d["short_cells"] = [r["cell"] for r in short]
        if a.json:
            json.dump(d, open(a.json, "w"), indent=1)
        if a.text:
            open(a.text, "w").write(NL.join(out_lines) + NL)
        print(NL.join(out_lines))
        return 0

    def say(s=""):
        print(s, flush=True)
        lines.append(s)

    root, C, G = load_tree(a.challenges)
    x_real, page = C.unsolved_stream()
    say("tree %s   checked against %d pinned hashes" % (root, len(PIN)))
    say("stream %d runes, %d pages   T7 real %.3f   sites %d"
        % (len(x_real), len(set(page.tolist())), G.T7_REAL, int((np.asarray(x_real)[1:] == np.asarray(x_real)[:-1]).sum())))
    say("chance streams: %d, mechanism streams per cell: %d, seed %d" % (n_chance, n_mech, a.seed))

    t0 = time.time()
    chance, _, _note = make_mech(G, C, n_chance, a.seed, page, None)
    say("chance class built from %d draws in %.1fs" % (len(chance), time.time() - t0))
    cs_fixed = score_fixed(chance, G)

    # the scan must reproduce the checker's own reference before it is trusted on the grid
    x0 = np.asarray(chance[0][0])
    mine, theirs = scan(x0, page), G.ref_changepoint_free(x0, page)
    if abs(mine - theirs) > 1e-6 * max(1.0, abs(theirs)):
        raise SystemExit("scan disagrees with the checker's reference: %.6f vs %.6f" % (mine, theirs))
    say("scan checked against the checker's reference scan on a chance stream: %.6f" % mine)
    say()

    hdr = "  %-6s %-5s %5s " % ("shape", "nb", "c") + " ".join("%7s" % n for n, _ in DETECTORS)
    say(hdr)
    rows = []
    for cell in CELLS:
        t = time.time()
        mech, tries, note = make_mech(G, C, n_mech, a.seed, page, cell, budget=a.cell_budget)
        cs = dict(cs_fixed, **score_given(chance, G, cell, 1000 + CELLS.index(cell)))
        ms = dict(score_fixed(mech, G), **score_given(mech, G, cell, 1000 + CELLS.index(cell)))
        row = {"cell": cell, "draws": tries, "streams": len(mech), "seconds": round(time.time() - t, 1),
               "short": note}
        vals = []
        for name, _fn in DETECTORS:
            r = G.evaluate(name, 1.0, cs[name], ms[name])
            row[name] = {"size": r["size"], "power": r["power"], "wilson": list(r["wilson"]),
                         "sep": round(r["sep"], 3), "threshold": r["threshold"]}
            vals.append("%.3f/%.2f" % (r["size"], r["power"]))
        rows.append(row)
        say("  %-6s %-5d %5.1f " % (cell["shape"], cell["n_blocks"], cell["contrast"]) + " ".join("%7s" % v for v in vals)
            + ("" if note is None else "   (%s: %d of %d streams)" % (note, len(mech), n_mech)))
        if a.json:                                    # written as we go, so a slow cell cannot cost the run
            json.dump({"tree": root, "pin": PIN, "seed": a.seed,
                       "streams": {"chance": n_chance, "mech": n_mech}, "cells": rows,
                       "chance_scores": {n: [float(v) for v in cs_fixed[n]] for n, _ in FIXED}},
                      open(a.json, "w"), indent=1)

    # LP2 itself, and where it sits in the chance class
    real = {name: fn(np.asarray(x_real), None, G) for name, fn in FIXED}
    say()
    say("  LP2  " + " ".join("%7s" % ("%.2f" % real[n]) for n, _ in FIXED))
    say("  LP2 percentile in the chance class: " + " ".join(
        "%s %.2f" % (n, float(np.mean(np.asarray(cs_fixed[n]) >= real[n]))) for n, _ in FIXED))

    # the verdict, by the pre-registered rule
    say()
    summary, usable, short = summarise(rows)
    say("  usable cells: %d of %d (ceiling >= 0.80 and at least 20 accepted streams)" % (len(usable), len(rows)))
    if short:
        say("  cells the challenge's own T7 band could not supply a mechanism class for: "
            + ", ".join("%s/%d/%.1f (%d of %d)" % (r["cell"]["shape"], r["cell"]["n_blocks"], r["cell"]["contrast"],
                                                   r["streams"], n_mech) for r in short))
    for name, _fn in DETECTORS:
        say("  %-8s decidable cells %2d   min power %s   mean %s   max size %.3f   worst %s"
            % (name, summary[name]["decidable_cells"],
               "-" if summary[name]["min_power"] is None else "%.3f" % summary[name]["min_power"],
               "-" if summary[name]["mean_power"] is None else "%.3f" % summary[name]["mean_power"],
               summary[name]["max_size"],
               summary[name]["worst_cell"]))

    out = {"tree": root, "pin": PIN, "seed": a.seed, "streams": {"chance": n_chance, "mech": n_mech},
           "cells": rows, "summary": summary, "lp2": real,
           "lp2_percentile": {n: float(np.mean(np.asarray(cs_fixed[n]) >= real[n])) for n, _ in FIXED},
           "chance_scores": {n: [float(v) for v in cs_fixed[n]] for n, _ in FIXED}}
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    if a.text:
        open(a.text, "w").write("\n".join(lines) + "\n")
    say("\n  size/power per cell; oracle is the plant control and is not a submission")
    return 0


if __name__ == "__main__":
    sys.exit(main())
