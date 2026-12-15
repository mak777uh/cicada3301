"""The CPU budget, enforced before a launch instead of discovered by a frozen desktop.

On 2026-12-14 this machine froze twice under this project's own sweeps. The measured plateau had recommended twelve workers on eight
physical cores, which is the right answer to "how many workers give the most throughput" and the wrong answer to "may I take the machine".
Those are different questions, and only the first one had a number behind it.

So the budget is a number with an enforcer rather than a sentence in a document:

    LP2_CPU_BUDGET   how many workers this project may run at once. Default 4.
    LP2_LOAD_CEILING how much total load is tolerable before a launch is refused. Default 10.

What it checks, in order:

  1. every known heavy script that is already running (sweeps, decoders, power curves) and the `--nproc` it declares;
  2. the sum of those against the budget - a second sweep is refused while the first is inside it;
  3. the machine's own load average against the ceiling, which catches somebody else's compiler even when none of ours is running.

Exit 0 means a launch is allowed. Exit 1 means it is not, with the reason printed. It never kills anything: stopping runs is a decision,
and a check that kills work would be a worse failure than the one it prevents.

    python3 analysis/check_cpu_budget.py              # may I launch?
    python3 analysis/check_cpu_budget.py --nproc 4    # may I launch this?
"""
import os
import re
import sys

BUDGET = int(os.environ.get("LP2_CPU_BUDGET", "4"))
CEILING = float(os.environ.get("LP2_LOAD_CEILING", "10"))
HEAVY = ("sweep_marsaglia.py", "grind27", "pscreen", "coarse_kernel", "sweep_", "power_curve", "lane_759", "lane_760")
NPROC = re.compile(r"--nproc[= ](\d+)")


def our_processes():
    """(pid, command, declared workers) for known heavy scripts that are running now"""
    out = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open("/proc/%s/cmdline" % pid, "rb") as fh:
                cmd = fh.read().replace(b"\x00", b" ").decode("utf-8", "replace").strip()
        except (IOError, OSError):
            continue
        if not cmd or "check_cpu_budget" in cmd:
            continue
        if any(h in cmd for h in HEAVY):
            m = NPROC.search(cmd)
            out.append((int(pid), cmd[:160], int(m.group(1)) if m else 1))
    return out


def load():
    with open("/proc/loadavg") as fh:
        return float(fh.read().split()[0])


def main():
    want = None
    if "--nproc" in sys.argv:
        i = sys.argv.index("--nproc")
        want = int(sys.argv[i + 1]) if i + 1 < len(sys.argv) else None
    if want is None:
        for a in sys.argv[1:]:
            m = re.match(r"^--nproc=(\d+)$", a)
            if m:
                want = int(m.group(1))

    running = our_processes()
    running_workers = sum(w for _p, _c, w in running)
    L = load()
    bad = []

    if want is not None and want > BUDGET:
        bad.append("--nproc %d exceeds the budget of %d (LP2_CPU_BUDGET); use 4 and `nice -n 10`" % (want, BUDGET))
    if running_workers > 0 and running_workers + (want or 0) > BUDGET:
        bad.append("%d worker(s) of this project are already running; the budget is %d" % (running_workers, BUDGET))
    # A launch is refused when the machine is busy; a standing check only notes it. Conflating the two made the preflight go
    # red because another project's compiler was running - which is not a fact about this project's discipline and must never
    # block a commit.
    if L > CEILING:
        if want is not None:
            bad.append("machine load %.1f exceeds the ceiling %.1f - something else is already using it; wait or lower the budget"
                       % (L, CEILING))
        else:
            print("  note: machine load %.1f is above the ceiling %.1f, but that is somebody else's work; a standing check does "
                  "not fail on it" % (L, CEILING))

    for p, c, w in running:
        print("  running: pid %d, %d worker(s): %s" % (p, w, c))
    print("budget %d workers, load average %.2f (ceiling %.1f), %d worker(s) of ours in flight"
          % (BUDGET, L, CEILING, running_workers))
    for b in bad:
        print("  RED  %s" % b)
    if bad:
        return 1
    print("OK: a launch of %s worker(s) stays inside the budget" % (want if want is not None else "up to %d" % (BUDGET - running_workers)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
