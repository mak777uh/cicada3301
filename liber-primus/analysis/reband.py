"""Re-partition a lane's worker bands so it can run on more cores without losing or double-counting a seed.

The screen splits a lane into contiguous bands, one per worker thread, because that is what makes an interrupted sweep resumable: each band
owns a cursor and the aggregate is the sum of the bands. The consequence is that the thread count is baked into the checkpoint, and the engine
refuses to resume a lane under a different count (K-INST-339) - correctly, because reading six workers with four threads restores four of them
and silently drops the tail bands.

That refusal is right, but it also means the 1.29x measured between six and twelve threads (K-INST-344) is out of reach for a lane that is
already half done - unless the partition itself is rewritten. This does that, exactly:

  * every old band [s, e) with cursor c is cut into k contiguous pieces, and each piece's cursor is clamp(c, start, end). A piece below the old
    cursor is complete, the piece containing it resumes at exactly c, the rest start empty. Since sum(cursor - band_start) is unchanged, so is
    the coverage fraction, to the seed - there is no gap and no double count by construction;
  * n_candidates and best_pmax move to the piece that contains the old cursor, so the aggregate sums and maxima are unchanged;
  * the histogram is stored as one row per worker, so it cannot be split by seed. Row 0 of the new file becomes the sum of all old rows and the
    others start at zero: the pmax distribution - the only thing the histogram is used for - is preserved exactly, and the per-worker
    attribution of past work is not, which is written into the checkpoint's own note.

Nothing here guesses. Both invariants are checked before the file is written and again after, and the previous checkpoint is kept beside the
new one rather than overwritten.

    python3 analysis/reband.py --run-dir <dir> --workers 12 --dry-run
    python3 analysis/reband.py --run-dir <dir> --workers 12
"""
import argparse
import json
import os
import shutil
import sys


def load(d):
    with open(os.path.join(d, "STATUS.json"), encoding="utf-8") as fh:
        return json.load(fh)


def invariants(st):
    """what must survive the re-partition, computed from the file itself"""
    ws = st["workers"]
    return {
        "covered": sum(w["cursor"] - w["band_start"] for w in ws),
        "done": sum(w["seeds_done"] for w in ws),
        "cands": sum(w["n_candidates"] for w in ws),
        "best": max((w["best_pmax"] for w in ws), default=-1e30),
        "tiles": [(w["band_start"], w["band_end"]) for w in ws],
        "from": st["from"],
        "to": st["to"],
    }


def tiling_ok(bands, lo, hi):
    if not bands:
        return False
    if bands[0][0] != lo or bands[-1][1] != hi:
        return False
    return all(bands[i][1] == bands[i + 1][0] for i in range(len(bands) - 1))


def plan(st, n):
    """cut every band into pieces, keeping the total piece count at n"""
    old = st["workers"]
    n_old = len(old)
    widths = [w["band_end"] - w["band_start"] for w in old]
    total = sum(widths) or 1
    # proportional share of the new workers, at least one piece per old band, remainder to the largest bands
    share = [max(1, int(round(n * w / total))) for w in widths]
    while sum(share) > n:
        i = max(range(n_old), key=lambda j: share[j] if share[j] > 1 else -1)
        if share[i] <= 1:
            break
        share[i] -= 1
    while sum(share) < n:
        i = max(range(n_old), key=lambda j: widths[j] / share[j])
        share[i] += 1
    out = []
    for w, k in zip(old, share):
        s, e, c = w["band_start"], w["band_end"], w["cursor"]
        step = (e - s) / k
        bounds = [s + int(round(i * step)) for i in range(k)] + [e]
        bounds = sorted(set(bounds))
        for i in range(len(bounds) - 1):
            bs, be = bounds[i], bounds[i + 1]
            cur = min(max(c, bs), be)
            holds_cursor = bs <= c <= be
            out.append({
                "band_start": bs, "band_end": be, "cursor": cur,
                "seeds_done": cur - bs,
                "n_candidates": w["n_candidates"] if holds_cursor else 0,
                "best_pmax": w["best_pmax"] if holds_cursor else -1e30,
                "best_word": w["best_word"] if holds_cursor else 0,
                "done": cur >= be,
            })
    return out


def merge_hist(d, n_old, n_new):
    path = os.path.join(d, "hist_%s.u64" % "S2")
    if not os.path.isfile(path):
        cands = [f for f in os.listdir(d) if f.startswith("hist_")]
        if not cands:
            return None
        path = os.path.join(d, cands[0])
    row = 2600 * 8
    with open(path, "rb") as fh:
        blob = fh.read()
    if len(blob) != n_old * row:
        return ("skip", path, len(blob), n_old * row)
    total = [0] * 2600
    for i in range(n_old):
        base = i * row
        for b in range(2600):
            total[b] += int.from_bytes(blob[base + b * 8: base + b * 8 + 8], "little")
    out = bytearray()
    out += b"".join(v.to_bytes(8, "little") for v in total)
    out += bytes(row * (n_new - 1))
    return ("write", path, bytes(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    d = a.run_dir
    st = load(d)
    before = invariants(st)
    n_old = len(st["workers"])
    print("lane %s: %d workers -> %d, coverage %.6f"
          % (st["current_lane"], n_old, a.workers, st["aggregate"]["lane_coverage_fraction"]))
    if a.workers == n_old:
        print("nothing to do: the checkpoint already has that many bands")
        return 0
    if a.workers < n_old:
        # Cutting bands is not the same operation and this does not do it: two finished bands merged into one would need their best_pmax and
        # candidate counts reconciled into a single record, and a merge that quietly kept one of the two is how a lane loses work. Refuse
        # rather than write a checkpoint that claims a size it does not have.
        print("REFUSING: %d bands cannot be merged into %d by splitting. This tool only adds bands, which is the direction that buys threads."
              % (n_old, a.workers))
        return 4

    new = plan(st, a.workers)
    st2 = dict(st)
    st2["workers"] = [dict(w, worker=i) for i, w in enumerate(new)]
    after = invariants(st2)

    ok = True
    for key in ("covered", "done", "cands", "best"):
        same = abs(before[key] - after[key]) <= 1e-9 if isinstance(before[key], float) else before[key] == after[key]
        print("  %-8s %18s -> %-18s %s" % (key, before[key], after[key], "ok" if same else "MOVED"))
        ok = ok and same
    tiles = tiling_ok([(w["band_start"], w["band_end"]) for w in new], before["from"], before["to"])
    print("  bands    %s" % ("tile the lane exactly" if tiles else "DO NOT TILE"))
    ok = ok and tiles
    if not ok:
        print("REFUSING: the re-partition does not preserve the lane. Nothing written.")
        return 2

    hist = merge_hist(d, n_old, a.workers)
    if hist and hist[0] == "skip":
        print("REFUSING: hist file is %d bytes, expected %d for %d workers" % (hist[2], hist[3], n_old))
        return 3
    if a.dry_run:
        print("dry run: would write STATUS.json and %s" % (os.path.basename(hist[1]) if hist else "no histogram"))
        return 0

    stamp = ".pre-reband-%d" % n_old
    for name in ("STATUS.json", os.path.basename(hist[1]) if hist else None):
        if not name:
            continue
        src = os.path.join(d, name)
        if os.path.isfile(src) and not os.path.isfile(src + stamp):
            shutil.copy2(src, src + stamp)
    if hist:
        with open(hist[1], "wb") as fh:
            fh.write(hist[2])
    st2["aggregate"]["lane_coverage_fraction"] = round(after["covered"] / float(before["to"] - before["from"]), 9)
    st2["aggregate"]["lane_words_covered"] = after["covered"]
    st2["aggregate"]["seeds_done"] = after["done"]
    st2["aggregate"]["n_candidates"] = after["cands"]
    st2["aggregate"]["best_pmax"] = after["best"]
    st2["reband_note"] = ("re-partitioned %d -> %d bands by analysis/reband.py; per-worker pmax histogram attribution of past work is merged "
                          "into row 0, every seed counted once" % (n_old, a.workers))
    tmp = os.path.join(d, "STATUS.json.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(st2, fh, indent=1)
    os.replace(tmp, os.path.join(d, "STATUS.json"))
    print("written: %d bands, coverage %.9f unchanged, previous checkpoint kept as STATUS.json%s"
          % (a.workers, st2["aggregate"]["lane_coverage_fraction"], stamp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
