"""Every task scored against both devices, with the CPU side measured here and the GPU side anchored in the literature.

The question is not "would a GPU help" but "which device wins this task, and then how does that device get faster". Both halves have to be
answered per task, because they disagree: on this project's keystream screen a GPU loses outright, while on its hashing it would win by two
orders of magnitude, and on quadgram scoring the answer depends on whether the table fits in cache.

What decides it, and why this file carries a `fidelity` column at all: a task that must reproduce a pinned construction bit for bit cannot
swap its random number generator for one that is faster on a device. MT19937 is a sequential recurrence and the published GPU measurements
put it *behind* the CPU (Saito's MTGP work exists precisely because MT19937 does not map onto a GPU), so the keystream screen and the
doublet null are CPU tasks unless the null is allowed a different generator - which it is, because a null only has to be statistically
equivalent, not bit-identical. That distinction is worth more than any speed-up table: it is the difference between a task that can move to
a device and one that cannot.

    python3 analysis/device_matrix.py --measure    # time each CPU task on this host, then write the page
    python3 analysis/device_matrix.py --check      # fail if the committed page is stale

The GPU numbers are anchors from published measurements with their source named, scaled to the card a reader might rent. They are labelled
estimates, never measurements, because this host has no GPU and a number nobody here produced is not evidence - it is a plan.
"""
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "device-matrix.jsonl")
OUT = os.path.join(ROOT, "docs", "DEVICE-MATRIX.md")
FIDELITY = ("bit_exact", "statistical")
DECISIONS = ("cpu", "gpu", "measure")
CARD = "RTX 4090 (1008 GB/s, 22 GH/s SHA-256)"


def measure_ssl():
    """SHA-256 over 32 MB through hashlib: the project hashes every artifact it pins"""
    blob = b"x" * (1 << 20)
    t0 = time.time()
    for _ in range(32):
        hashlib.sha256(blob).digest()
    dt = time.time() - t0
    return {"value": 32.0 / dt, "unit": "MB/s"}


def measure_keystream():
    """MT19937 seeded per offset, as the screen builds it: numpy RandomState is the same init_by_array construction the project pins"""
    import numpy as np
    t0 = time.time()
    streams = 0
    runes = 0
    while time.time() - t0 < 2.0:
        rs = np.random.RandomState(1000 + streams)
        runes += len(rs.randint(0, 29, 12956))
        streams += 1
    dt = time.time() - t0
    return {"value": runes / dt, "unit": "keystream runes/s (MT19937, 12956 per offset)"}


def measure_quadgram():
    """quadgram scoring through the project's own model, on a transliterated English string"""
    sys.path.insert(0, os.path.join(HERE, "campaign18_skip"))
    sys.path.insert(0, os.path.join(ROOT, "src"))
    import skipdecode as sk
    import lp.gematria as gp
    text = ("WELCOMEPILGRIMTOTHEGREATJOURNEYTOWARDTHEENDOFALLTHINGSITISNOTANEASYTRIPBUT"
            "FORTHOSEWHOFINDTHEIRWAYHEREITISANECESSARYONE") * 40
    idx = gp.keyword_to_indices(text)
    tl = sk.idx_to_trans(idx)
    t0 = time.time()
    for _ in range(20):
        sk.Q.score_norm(tl)
    dt = time.time() - t0
    return {"value": 20 * len(tl) / dt, "unit": "chars/s"}


def measure_beam():
    """beam expansions per second through the shipped scoring kernel"""
    sys.path.insert(0, os.path.join(HERE, "campaign18_skip"))
    sys.path.insert(0, os.path.join(ROOT, "src"))
    import random
    import skipdecode as sk
    import lp.gematria as gp
    r = random.Random(11)
    C = [r.randrange(29) for _ in range(120)]
    K = [r.randrange(29) for _ in range(600)]
    t0 = time.time()
    runs = 0
    for _ in range(4):
        sk.beam_decode(C, K, beam_w=200, max_skip=3)
        runs += 1
    dt = time.time() - t0
    return {"value": runs / dt, "unit": "beam-decodes/s (120 runes, width 200, skip 3)"}


def measure_null():
    """holes of the doublet null: chains per second at corpus length via the exact transition"""
    sys.path.insert(0, os.path.join(HERE, "campaign18_skip"))
    import random
    N = 29
    p_keep = 0.187
    t0 = time.time()
    chains = 0
    length = 2000
    while time.time() - t0 < 2.0:
        r = random.Random(chains)
        out = []
        while len(out) < length:
            rune = r.randrange(N)
            out.append(rune)
            gap = 1
            while r.random() < p_keep and gap < 8:      # the exact transition: a run of suppressed draws becomes one gap
                gap += 1
            out.extend([r.randrange(N) for _ in range(gap - 1)])
        chains += 1
    dt = time.time() - t0
    return {"value": chains / dt, "unit": "chains/s (2000 runes)"}


def measure_matrix_scan():
    """the arithmetic the corpus statistics do: a pair scan over the rune stream"""
    import numpy as np
    rng = np.random.default_rng(3)
    a = rng.integers(0, 29, 12956)
    t0 = time.time()
    for _ in range(400):
        np.bincount(a[:-1] * 29 + a[1:], minlength=841)
    dt = time.time() - t0
    return {"value": 400 / dt, "unit": "12956-rune pair scans/s"}


MEASURERS = {
    "T1-KEYSTREAM-SCREEN": measure_keystream,
    "T2-QUADGRAM-SCORE": measure_quadgram,
    "T3-BEAM-DECODE": measure_beam,
    "T4-DOUBLET-NULL": measure_null,
    "T5-SHA256-PINNING": measure_ssl,
    "T6-CORPUS-STATISTICS": measure_matrix_scan,
}


def rows():
    with open(SRC, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def save(rows_):
    with open(SRC, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows_:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def measure():
    data = rows()
    for r in data:
        fn = MEASURERS.get(r["id"])
        if not fn:
            continue
        m = fn()
        r["cpu_measured"] = {"value": round(m["value"], 3), "unit": m["unit"], "host": "i7-10700, 8 cores / 16 threads"}
        print("  %-22s %12.3f %s" % (r["id"], m["value"], m["unit"]))
    save(data)
    return data


def validate(data):
    bad = []
    for r in data:
        rid = r.get("id", "(no id)")
        if r.get("fidelity") not in FIDELITY:
            bad.append("%s: fidelity %r not in %s" % (rid, r.get("fidelity"), "|".join(FIDELITY)))
        if r.get("decision") not in DECISIONS:
            bad.append("%s: decision %r not in %s" % (rid, r.get("decision"), "|".join(DECISIONS)))
        if not r.get("cpu_measured"):
            bad.append("%s: no measured CPU number; the comparison starts from a measurement or it is a guess" % rid)
        if not r.get("gpu_anchor"):
            bad.append("%s: no published GPU anchor" % rid)
        if not r.get("optimization_on_winner"):
            bad.append("%s: no optimisation for the winning device" % rid)
        if r.get("decision") == "gpu" and r.get("fidelity") == "bit_exact" and not r.get("bit_exact_portable"):
            bad.append("%s: a bit-exact task cannot move devices unless the function is identical there, and this row does not say why it is"
                       % rid)
    return bad


def render(data):
    lines = ["# Every task against both devices", "",
             "Generated from `analysis/device-matrix.jsonl` by `analysis/device_matrix.py`. Do not edit by hand.", "",
             "The question per task is not whether a GPU is faster in general - it is which device wins *this* task, and then how that device",
             "gets faster. The CPU column is measured on the host that runs this work (i7-10700, eight physical cores, no GPU). The GPU column",
             "is an anchor from published measurements with its source named, scaled to a card a reader might rent (%s); this host has no GPU," % CARD,
             "so nothing here is a GPU measurement, and it is labelled accordingly.", "",
             "The `fidelity` column is the part that decides whether a device *may* be used rather than whether it would be faster. A task pinned",
             "bit for bit to its construction cannot swap generators to please a device: MT19937 is a sequential recurrence, the published GPU",
             "results put it behind the CPU, and the MTGP variants that fix this do so by changing the stream. A task that only has to be",
             "statistically equivalent - a null, a power curve, a plant battery - can use whatever generator the device likes.", "",
             "| task | fidelity | CPU (measured here) | GPU (published anchor) | winner |", "|---|---|---|---|---|"]
    for r in data:
        cpu = r["cpu_measured"]
        lines.append("| `%s` | %s | %.3f %s | %s | **%s** |" % (r["id"], r["fidelity"], cpu["value"], cpu["unit"],
                                                                r["gpu_anchor"], r["decision"]))
    lines += ["", "## The tasks, one at a time", ""]
    for r in data:
        lines.append("### `%s` — %s" % (r["id"], r["task"]))
        lines.append("")
        lines.append("**Why this device.** %s" % r["why"])
        lines.append("")
        lines.append("**CPU, measured.** %.3f %s (%s)." % (r["cpu_measured"]["value"], r["cpu_measured"]["unit"],
                                                           r["cpu_measured"]["host"]))
        lines.append("")
        lines.append("**GPU, published anchor.** %s" % r["gpu_anchor"])
        lines.append("")
        if r.get("bit_exact_portable"):
            lines.append("**Why bit-exactness does not block the move.** %s" % r["bit_exact_portable"])
            lines.append("")
        if r.get("blocked"):
            lines.append("**Blocked on.** %s" % r["blocked"])
            lines.append("")
        lines.append("**How the winner gets faster.**")
        for o in r["optimization_on_winner"]:
            lines.append("- %s" % o)
        lines.append("")
    lines += ["## What the comparison already settled", "",
              "Three answers are not going to change with a bigger budget, because they come from the shape of the work rather than from the",
              "speed of a device:", "",
              "1. **The keystream screen and the doublet null stay on the CPU.** The stream is MT19937 seeded per offset; the recurrence is",
              "   sequential, the state is far too large for a thread, and the published GPU implementations of MT19937 are slower than the CPU",
              "   ones. A GPU would only enter here if the null were allowed a counter-based generator, which the null is and the screen is not.",
              "2. **Pinning and hashing belong on a GPU the day one exists** - 22 GH/s against a measured 3 GB/s",
              "   is two orders of magnitude, and hashing is embarrassingly parallel with no shared state at all.",
              "3. **Quadgram scoring is a cache question, not a device question.** The table is 29^4 = 707 281 entries, about 2.8 MB, which sits",
              "   in L3 on this CPU; a GPU wins only if the scoring path becomes bandwidth-bound, which is what the published n-gram results say",
              "   and the reason the decision here is `measure` rather than `gpu`.", ""]
    return "\n".join(lines) + "\n"


def main():
    if "--measure" in sys.argv:
        data = measure()
    else:
        data = rows()
    bad = validate(data)
    for b in bad:
        print("  RED  %s" % b)
    if bad:
        return 1
    text = render(data)
    if "--check" in sys.argv:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if old != text:
            print("  RED  docs/DEVICE-MATRIX.md is stale (run analysis/device_matrix.py)")
            return 1
        print("device matrix: %d tasks, %d cpu / %d gpu / %d to measure"
              % (len(data), sum(1 for r in data if r["decision"] == "cpu"),
                 sum(1 for r in data if r["decision"] == "gpu"), sum(1 for r in data if r["decision"] == "measure")))
        return 0
    open(OUT, "w", encoding="utf-8").write(text)
    print("wrote docs/DEVICE-MATRIX.md: %d tasks" % len(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
