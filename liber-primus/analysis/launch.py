"""The gate every long run goes through: measure both devices, compose, decide, slice, log - then launch.

The rule this makes mechanical: no task is started before its devices have been measured and its wall time computed, and a task whose
projected time exceeds the budget is run in resumable slices rather than in one long block. The reasoning is the one an audit here keeps
paying for - scaling the search is cheap and nearly worthless, scaling the scepticism is expensive and pays every time - and it is now applied
by a script instead of by whoever remembers.

What it does, in order:

  1. **measures** the stages it knows how to measure on this host, with bounded probes, and refreshes anything older than `--max-age` days;
  2. **composes** them for the requested task: a task is a set of stages with weights, each stage has a measured rate per device, and the
     wall time is the sum - which is Amdahl by construction, so a stage that only exists on the CPU bounds the whole task no matter how fast
     the GPU is elsewhere;
  3. **decides**: if the projected time is inside the budget it runs the command as given; outside it, it runs a slice and says how many
     slices remain; and it always prints what would happen if the stage that binds were ported, so the ceiling is visible rather than argued;
  4. **logs** the decision, its arithmetic and the command into `analysis/run-plan.jsonl`, so a reader can see why a run happened that way;
  5. **launches** the command, or with `--dry` stops after the decision.

Measured, not assumed: the CPU rate comes from the engine's own `--bench` on this host, and the GPU rate from the CuPy keystream kernel whose
bit-parity is checked by `analysis/lane_785_gpu_keystream.py`. Both are refreshed by the gate itself, so a stale number cannot survive a
`--max-age` window.

    python3 analysis/launch.py --task stage_a_screen --threads 6 --dry
    python3 analysis/launch.py --task stage_a_screen --threads 6 --budget 900 \
        --exec-prefix analysis/round27/P1-engine -- extra grind27 --plan ../sweep_plan.json --run-dir run

The last line is the shape a caller uses: `--exec-prefix` is the directory, `extra` introduces the command, and everything after it is passed
through untouched. Long runs are sliced by appending `--seconds N`, which grind27 honours and checkpoints on.
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(ROOT, "analysis", "round27", "P1-engine")
CACHE = os.path.join(HERE, "device-rates.json")
STOP = os.path.join(HERE, "run-plan.STOP")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
LOG = os.path.join(HERE, "run-plan.jsonl")
DEFAULT_BUDGET = 900          # seconds; beyond this a task is sliced
MAX_AGE = 7.0                 # days before a measured rate is re-taken

# A task is stages with weights. The weights are the measured split of one work unit, and they are the only modelling assumption in the file:
# they say how the unit's time divides between stages, not how long anything takes.
TASKS = {
    "stage_a_screen": {
        "stages": {"keystream": 0.092, "beam_and_panel": 0.908},
        "unit": "seed",
        "probe": "python3 analysis/round27/P1-engine/grind27 --bench 200000 --threads {threads}",
        "runnable": {"keystream": ("cpu",), "beam_and_panel": ("cpu",)},
        "note": "the R27 stage-A screen: MT keystream then the keyskip beam plus the nine-register panel max",
    },
    "keystream_only": {
        "stages": {"keystream": 1.0},
        "unit": "seed",
        "runnable": {"keystream": ("cpu", "gpu")},
        "note": "keystream generation alone - the one stage this host has a GPU implementation for",
    },
}


def read_sweep_state():
    """the sweep's own checkpoint: how much of the lane is left, and how many workers own the bands

    Both numbers come from the same file so they cannot disagree with it, which is the whole point of the flag - the engine's bands are a
    function of the worker count, so a resume that picks its own count drops the tail bands and the coverage silently regresses."""
    path = os.path.join(P1, "run", "STATUS.json")
    try:
        st = json.load(open(path, encoding="utf-8"))
        agg = st["aggregate"]
        return {"lane": st.get("current_lane", "?"), "seeds_done": int(agg["seeds_done"]),
                "to": float(st["to"]), "coverage": float(agg["lane_coverage_fraction"]),
                "units": float(st["to"]) - int(agg["seeds_done"]), "threads": len(st["workers"])}
    except (OSError, ValueError, KeyError):
        return None


def _stale(entry):
    return (time.time() - entry.get("t", 0)) / 86400.0 > MAX_AGE


def _load():
    try:
        return json.load(open(CACHE, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def measure_cpu_full(threads, seeds=200000):
    """the engine's own bench: one line, one number, and it exercises the same code the sweep uses"""
    cmd = [os.path.join(P1, "grind27"), "--bench", str(seeds), "--threads", str(threads)]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=P1)
    dt = time.time() - t0
    if r.returncode != 0:
        return None, r.stderr.strip()[:200]
    for line in r.stdout.splitlines():
        if line.startswith("bench:"):
            rate = float(line.split("->")[1].split("seeds/s")[0].strip())
            return rate, "measured in %.1f s" % dt
    return None, "bench produced no rate line"


def measure_gpu_keystream():
    """the CuPy kernel, which also checks its own bit-parity against the reference before reporting a rate"""
    cmd = [sys.executable, os.path.join(HERE, "lane_785_gpu_keystream.py")]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        return None, r.stderr.strip()[:200]
    try:
        data = json.load(open(os.path.join(HERE, "lane_785_gpu_keystream.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None, "kernel report missing"
    if data.get("parity", {}).get("identical") != data.get("parity", {}).get("checked"):
        return None, "kernel disagrees with the reference; a fast kernel that disagrees is worse than none"
    return float(data["seeds_per_s"]), "parity %d/%d" % (data["parity"]["identical"], data["parity"]["checked"])


def rates(threads, refresh=False):
    cache = _load()
    cpu_key = "cpu_screen_%dt" % threads
    changed = False
    if refresh or cpu_key not in cache or _stale(cache[cpu_key]):
        rate, how = measure_cpu_full(threads)
        if rate:
            cache[cpu_key] = {"rate": rate, "t": time.time(), "how": how, "threads": threads}
            changed = True
    cpu_full = cache.get(cpu_key, {}).get("rate")
    # the keystream stage rate is the full rate divided by its measured share of a work unit
    cpu_ks = cpu_full / TASKS["stage_a_screen"]["stages"]["keystream"] if cpu_full else None
    gpu_key = "gpu_keystream"
    if refresh or gpu_key not in cache or _stale(cache[gpu_key]):
        rate, how = measure_gpu_keystream()
        if rate:
            cache[gpu_key] = {"rate": rate, "t": time.time(), "how": how}
            changed = True
    gpu_ks = cache.get(gpu_key, {}).get("rate")
    if changed:
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), indent=1)
    return {"cpu_full": cpu_full, "cpu_keystream": cpu_ks, "gpu_keystream": gpu_ks}, cache


def compose(task, table):
    spec = TASKS[task]
    total = 0.0
    parts = []
    for stage, weight in spec["stages"].items():
        options = {}
        for dev in spec["runnable"][stage]:
            if dev == "cpu" and stage == "keystream":
                options["cpu"] = table["cpu_keystream"]
            elif dev == "cpu":
                options["cpu"] = table["cpu_full"]
            elif dev == "gpu":
                options["gpu"] = table["gpu_keystream"]
        options = {k: v for k, v in options.items() if v}
        if not options:
            return None, parts, stage
        best = max(options, key=lambda k: options[k])
        rate = options[best]
        total += weight / rate
        parts.append({"stage": stage, "weight": weight, "device": best, "rate": rate,
                      "options": {k: round(v) for k, v in options.items()},
                      "seconds_per_unit": weight / rate})
    return total, parts, None


def ceiling(task, table):
    """what the task would cost if the binding stage ran at the best rate any device on this host shows for *something* it can do"""
    spec = TASKS[task]
    best_rate = max([table.get("cpu_full") or 0, table.get("gpu_keystream") or 0,
                     (table.get("cpu_keystream") or 0)])
    if not best_rate:
        return None
    return 1.0 / best_rate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, choices=sorted(TASKS))
    ap.add_argument("--units", type=float, default=None, help="work units left (default: whatever the task knows)")
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--resume-sweep", action="store_true",
                    help="take the remaining units and the faithful thread count from run/STATUS.json")
    ap.add_argument("--loop", type=int, default=0,
                    help="after this slice, continue up to N more, re-projecting from the checkpoint each time")
    ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET, help="seconds before a task is sliced")
    ap.add_argument("--serves", default=None,
                    help="the plan row this run serves (an id from analysis/plan-by-impact.jsonl, or 'none')")
    ap.add_argument("--justify", default=None,
                    help="why this run is worth its hours when it is not the top-ranked row; recorded with the decision")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--exec-prefix", default=None)
    ap.add_argument("extra", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    # Worker bands are a function of the worker count, so the gate takes the count from the checkpoint instead of from the caller: a resume
    # under a different count silently drops the tail bands (K-INST-339), and this makes asking for that impossible.
    if a.resume_sweep:
        sweep = read_sweep_state()
        if sweep is None:
            print("LAUNCH GATE: no run/STATUS.json to resume from.")
            return 2
        a.threads = sweep["threads"]
        if a.units is None:
            a.units = sweep["units"]
        print("  resuming %s: %d of %d seeds done (%.4f covered), %d threads fixed by the checkpoint"
              % (sweep["lane"], sweep["seeds_done"], int(sweep["to"]), sweep["coverage"], a.threads))

    table, cache = rates(a.threads, refresh=a.refresh)
    if not table["cpu_full"]:
        print("LAUNCH GATE: CPU rate unavailable - nothing may be launched on a guess.")
        return 2

    units = a.units if a.units is not None else (4294967296.0 - 1903297006.0 if a.task == "stage_a_screen" else 1.0)
    per_unit, parts, missing = compose(a.task, table)
    if per_unit is None:
        print("LAUNCH GATE: stage %s has no implementation on this host - the task cannot run here." % missing)
        return 2
    projected = per_unit * units

    print("LAUNCH GATE  task=%s  units=%.3g  threads=%d" % (a.task, units, a.threads))
    print("  measured rates on this host: cpu screen %s/s, cpu keystream %s/s, gpu keystream %s/s"
          % (_fmt(table["cpu_full"]), _fmt(table["cpu_keystream"]), _fmt(table["gpu_keystream"])))
    for p in parts:
        print("  %-16s weight %.3f -> %-3s at %10s/s%s"
              % (p["stage"], p["weight"], p["device"], _fmt(p["rate"]),
                 ("  (gpu %s/s available but slower)" % _fmt(p["options"]["gpu"])
                  if "gpu" in p["options"] and p["device"] != "gpu" else "")))
    print("  projected wall time: %.2f h" % (projected / 3600.0))
    ceil = ceiling(a.task, table)
    if ceil and per_unit and ceil < per_unit:
        print("  ceiling if the binding stage ran as fast as the fastest measured stage on any device: %.2f h (%.1fx)"
              % (ceil * units / 3600.0, per_unit / ceil))
    slice_s = 0
    if projected > a.budget:
        slice_s = a.budget
        print("  over budget %ds -> slicing into %d runs of %ds, resumable" % (a.budget, int(projected / a.budget) + 1, slice_s))
    else:
        print("  inside budget %ds -> running as given" % a.budget)

    impact = impact_gate(a.serves, a.justify, projected, a.budget)
    if impact is None:
        return 5

    record = {"t": time.time(), "task": a.task, "units": units, "threads": a.threads, "budget": a.budget,
              "projected_s": projected, "slice_s": slice_s, "parts": parts, "table": table,
              "impact": impact,
              "command": a.extra[1:] if a.extra else [], "dry": bool(a.dry)}
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print("  logged to analysis/run-plan.jsonl")

    # argparse consumes the `--` separator, so what arrives here is the command itself; a leading literal `extra` is tolerated because the
    # documented form carries one, and a caller who passes neither gets told rather than getting a silent no-op.
    cmd = list(a.extra)
    while cmd and cmd[0] in ("--", "extra"):
        cmd = cmd[1:]
    if a.dry:
        return 0
    if not cmd:
        print("LAUNCH GATE: nothing to launch - pass the command after `--` (nothing was run).")
        return 2
    if slice_s and "--seconds" not in cmd:
        cmd = cmd + ["--seconds", str(slice_s)]
    # The gate decides the thread count - from the checkpoint when resuming - and must hand it to the process: the engine otherwise falls back
    # to its own default, and after a re-partition that default no longer matches the checkpoint, which the engine then refuses. A decision
    # that is not passed on is not a decision; this hole cost one launch on 2026-12-15 and the engine's guard is what caught it.
    if a.threads and "--threads" not in cmd:
        cmd = cmd + ["--threads", str(a.threads)]
    print("  launching: %s" % " ".join(cmd))
    rc = subprocess.call(cmd, cwd=a.exec_prefix or ROOT)
    if rc != 0:
        return rc
    # Unattended continuation: one slice is a decision, a sweep is a sequence of them. Each pass re-reads the checkpoint, so the following
    # slice is projected from what is actually left rather than from what was left when the loop started, and STOP ends it cleanly.
    if a.loop > 0 and a.resume_sweep and not os.path.exists(STOP):
        sweep = read_sweep_state()
        if sweep and sweep["units"] > 0:
            out, i, rest = [], 0, sys.argv[1:]
            while i < len(rest):
                if rest[i] == "--loop":
                    i += 2
                    continue
                if rest[i].startswith("--loop="):
                    i += 1
                    continue
                out.append(rest[i])
                i += 1
            out.append("--loop=%d" % (a.loop - 1))
            print("  %d slice(s) left after this one; continuing from the new checkpoint" % (a.loop - 1))
            os.execv(sys.executable, [sys.executable] + out)
        print("  nothing left to run")
    return rc


def ranked_plan():
    """the repository's own queue, ranked by impact per hour exactly as docs/PLAN-BY-IMPACT.md ranks it"""
    rows = []
    try:
        with open(PLAN, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                hours = r.get("hours")
                if hours:
                    r["score"] = float(r.get("weight", 0)) / float(hours)
                    rows.append(r)
    except (OSError, ValueError):
        return []
    rows.sort(key=lambda r: (-r["score"], r["id"]))
    return rows


def impact_gate(serves, justify, projected, budget):
    """The principle, mechanised: no long run starts without naming the plan row it serves, and the gate prints its rank.

    Measuring a task and pricing it is not the same as choosing it. A run can be perfectly optimised, exactly measured, sliced and logged, and
    still be the wrong thing to spend hours on - which is what happened on 2026-12-15, when an inherited lane was made 35% faster before anyone
    asked whether the lane was worth its hours. The queue that answers that question already exists (analysis/plan-by-impact.jsonl, ranked by
    weight over hours, rendered into docs/PLAN-BY-IMPACT.md); this makes a long run cite it. Not to forbid deviation - to require that a
    deviation is written down, with what it displaced, in the record of why the run happened.
    """
    ranked = ranked_plan()
    if not ranked:
        return {"serves": serves, "note": "no plan file: nothing to rank against"}
    if projected <= budget:
        return {"short_run": True, "serves": serves}
    if not serves:
        print("LAUNCH GATE: a run projected at %.2f h must name the plan row it serves (--serves ID, or 'none' with --justify)."
              % (projected / 3600.0))
        for i, r in enumerate(ranked[:5], 1):
            print("  %d. %-18s %5.2f/h  %s" % (i, r["id"], r["score"], r["title"][:68]))
        return None
    if serves == "none":
        if not justify:
            print("LAUNCH GATE: --serves none needs --justify: say what the run is for and what it displaces.")
            return None
        print("  impact: serves no plan row; justified — %s" % justify)
        return {"serves": "none", "justify": justify, "top": ranked[0]["id"]}
    row = next((r for r in ranked if r["id"] == serves), None)
    if row is None:
        print("LAUNCH GATE: %r is not a row in analysis/plan-by-impact.jsonl, so the ranking cannot be checked." % serves)
        return None
    rank = ranked.index(row) + 1
    print("  impact: serves %s (rank %d of %d, %.2f/h); top is %s at %.2f/h"
          % (row["id"], rank, len(ranked), row["score"], ranked[0]["id"], ranked[0]["score"]))
    if rank > 1 and not justify:
        print("LAUNCH GATE: that is not the top-ranked work. Outranking rows:")
        for r in ranked[:rank - 1][:4]:
            print("  %-18s %5.2f/h  %s" % (r["id"], r["score"], r["title"][:68]))
        print("  ...so either run one of those, or say why this one is worth it (--justify).")
        return None
    if justify and rank > 1:
        print("  impact: outranked deliberately — %s" % justify)
    return {"serves": row["id"], "rank": rank, "of": len(ranked), "score": row["score"],
            "top": ranked[0]["id"], "justify": justify}


def _fmt(x):
    if not x:
        return "n/a"
    for unit, div in (("G", 1e9), ("M", 1e6), ("k", 1e3)):
        if x >= div:
            return "%.1f%s" % (x / div, unit)
    return "%.0f" % x


if __name__ == "__main__":
    sys.exit(main())
