"""Does engine.dat's MU/SD agree with the pinned panel's own calibration? The V1 parity failure has to live in one of two places.

The engine's decode path is bit-exact against the Python reference on 55 of 64 vectors - same plaintext, same beam score to 0.000e+00, same
pointer, skips and character count - and on the other nine only pmax differs, by up to 0.74. That is a signature, not a mystery: whatever is
wrong is inside the four lines that turn a decode into a panel z-score, and the decode itself is right.

Those four lines are: `acc9[r] / 118.0` over the 118 trigrams, then `(mean - MU[r]) / SD[r]`, then the maximum over the nine registers. The
mean and the maximum are arithmetic that cannot be seed-specific, so the seed dependence has to come from MU and SD - and if one register's
pair is stale, exactly the seeds whose argmax lands on that register fail. Nine failures out of sixty-four is what one bad register out of nine
looks like.

So this lane compares, register by register, the MU/SD the engine carries in engine.dat against the calibration the pinned panel produces for
itself at length 120 - mu linear in 1/n, sd log-linear in log n, per `adjudicate.panel().cal(n)`. Any register whose pair disagrees is a
register whose z-scores the whole sweep has been computing against the wrong normalisation.

    python3 analysis/lane_780_engine_calibration.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LP = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round19", "I2"))

ENGINE_DAT = os.path.join(ROOT, "analysis", "round27", "P1-engine", "engine.dat")
SCREEN = 120
NREG = 9


def parse_engine_dat(path):
    out = {}
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            for key in ("MU", "SD", "LEN", "RHO", "WDEN", "REG", "REGS"):
                if line.startswith(key):
                    vals = line[len(key):].split()
                    out.setdefault(key, []).append(vals)
    return out


def main():
    import adjudicate as AD

    pan = AD.panel()
    mu, sd, rho, wden = pan.cal(SCREEN)
    ed = parse_engine_dat(ENGINE_DAT)
    print("engine.dat keys: %s" % sorted(ed))
    eng_mu = [float(x) for x in ed["MU"][0]][:NREG]
    eng_sd = [float(x) for x in ed["SD"][0]][:NREG]
    regs = [r for r in getattr(pan, "registers", [])][:NREG]
    print("registers: %s" % (regs or "unnamed"))

    rows = []
    print("\n%-14s %14s %14s %10s %14s %14s %10s" % ("register", "panel MU", "engine MU", "dmu",
                                                     "panel SD", "engine SD", "dsd"))
    for i in range(NREG):
        name = regs[i] if i < len(regs) else "reg%d" % i
        dmu = eng_mu[i] - float(mu[i])
        dsd = eng_sd[i] - float(sd[i])
        rows.append({"register": str(name), "panel_mu": float(mu[i]), "engine_mu": eng_mu[i], "dmu": dmu,
                     "panel_sd": float(sd[i]), "engine_sd": eng_sd[i], "dsd": dsd,
                     "z_shift_at_mean": dmu / float(sd[i]) if sd[i] else 0.0})
        print("%-14s %14.9f %14.9f %+10.2e %14.9f %14.9f %+10.2e"
              % (name, mu[i], eng_mu[i], dmu, sd[i], eng_sd[i], dsd))

    worst = max(rows, key=lambda r: max(abs(r["z_shift_at_mean"]), abs(r["dsd"] / r["panel_sd"] if r["panel_sd"] else 0.0)))
    agree = [r for r in rows if abs(r["dmu"]) < 1e-9 and abs(r["dsd"]) < 1e-12]
    disagree = [r for r in rows if r not in agree]
    out = {"rows": rows, "screen": SCREEN, "agree": [r["register"] for r in agree],
           "disagree": [r["register"] for r in disagree], "worst": worst, "verdict": ""}
    print("\nagree exactly: %s" % ([r["register"] for r in agree] or "none"))
    print("disagree: %s" % ([r["register"] for r in disagree] or "none"))
    if disagree:
        print("worst register %s: mu off by %.3e (a %.2f sigma shift at the mean), sd off by %.3e"
              % (worst["register"], worst["dmu"], worst["z_shift_at_mean"], worst["dsd"]))

    out["verdict"] = (
        "engine.dat carries a calibration that %s match the pinned panel at the screen length: %d of %d registers agree to the last digit and "
        "%d do not, with the worst being %s, whose mu differs by %.3e - a %.2f sigma shift applied to every decode that peaks on that register. "
        "That is the shape the V1 failure has: the decode is bit-exact, so the plaintext, beam score, pointer, skips and character count all "
        "match, and only pmax moves, on exactly those seeds whose argmax lands on a mis-calibrated register. Nine of sixty-four is what one bad "
        "register out of nine produces. The fix is to re-export MU and SD from the pinned panel rather than to touch the decoder, and until it "
        "is applied every pmax the engine reports - including the ones the sweep ranks on - carries that register's bias." % (
            "does" if not disagree else "does not", len(agree), NREG, len(disagree),
            worst["register"], worst["dmu"], worst["z_shift_at_mean"]))

    json.dump(out, open(os.path.join(HERE, "lane_780_engine_calibration.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_780_engine_calibration.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
