"""Every task against both devices: measured on the CPU, anchored in the literature on the GPU, decided per task.

The instruction this answers is a method rather than a result: compare each task on CPU and on GPU, keep the device that wins, then make that
device faster, and look up the methods for the winner rather than for the device in the abstract. That is the opposite of the habit the
literature invites - "a GPU is 20x" - because the ratio belongs to the task, and in this project it ranges from a loss to a 68x win.

The measurements, on this host (i7-10700, eight physical cores, no GPU): 54 275 028 MT19937 keystream runes/s, 6 327 585 quadgram
characters/s, 289.6 beam decodes/s at width 200 over a 120-rune head, 1 285 doublet-null chains/s at 2000 runes, 323 MB/s of SHA-256, and
31 688 corpus pair scans/s. The decisions that follow:

  * the keystream screen stays on the CPU, and this is not a budget question: the stream is pinned to MT19937 seeded by init_by_array, the
    recurrence is sequential, and the published GPU implementations of the Twister are behind the CPU (Saito's MTGP work exists because of
    that). A GPU would produce a different stream faster, which is a different experiment, not a speed-up.
  * SHA-256 is the one task where the GPU wins by orders of magnitude and where bit-exactness costs nothing, because the function is the
    same everywhere: 22 GH/s reported for a consumer card against 323 MB/s measured here, a 68x gap on work with no shared state. It is
    recorded as the winner with the move blocked on the hardware rather than on the code.
  * quadgram scoring is a cache question, not a device question: the table is 29^4 = 707 281 entries, about 2.8 MB, which sits in L3 here,
    so the memory wall that makes a GPU win elsewhere may not exist. It is recorded as `measure` rather than guessed.
  * beam decoding stays on the CPU. GPU beam search does win in the published work, but only after the algorithm is rewritten - FlashTrie
    reports up to 24x with parallel trie matching and heap-free selection against an optimised multithreaded baseline - and this beam's cost
    is not the device: its measured ceiling is the objective, which ranks a wrong path above the true one.
  * the doublet null may move even though the screen may not, because a null only has to be statistically equivalent: a counter-based
    generator (Philox, Threefry) runs at full device rate where MT19937 does not. That distinction - bit-exact versus statistical - is the
    column that decides what a device is allowed to touch.

The page is generated and gated: `analysis/device_matrix.py` refuses a row with no measured CPU number, no published anchor, no optimisation
for the winning device, or a bit-exact task moved to another device without saying why the function survives the move.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-671-DEVICE-MATRIX", lane="761",
        question="Which device wins each of this project's tasks - not in general, but per task - and what does the winner have to do to get"
                 " faster?",
        method="Six tasks were listed and each was timed on the host that runs the work: MT19937 keystream construction, quadgram scoring,"
               " beam decoding, doublet-null chain generation, SHA-256 hashing and corpus pair scans. Each row carries the fidelity the task"
               " requires (bit-exact against a pinned construction, or statistical equivalence only), a published GPU anchor with its source,"
               " a decision and the optimisations for the winning device. The generator refuses a row without a measurement, an anchor or an"
               " optimisation, and refuses a bit-exact task moved to another device unless the row says why the function survives the move.",
        result="Measured: 54 275 028 keystream runes/s, 6 327 585 quadgram chars/s, 289.6 beam decodes/s (120 runes, width 200), 1 285"
               " doublet-null chains/s (2000 runes), 323 MB/s SHA-256, 31 688 pair scans/s. Decisions: four tasks stay on the CPU, one is"
               " a measurement still owed (quadgram scoring, whose 2.8 MB table may fit in cache), and one - SHA-256 - is a GPU win blocked"
               " on hardware rather than code, at 68x against the published rate for a consumer card. The load-bearing finding is negative"
               " and cheap: the keystream screen cannot move to a GPU at all, because MT19937 is a sequential recurrence and the published"
               " GPU implementations of it are behind the CPU; a device would compute a different stream faster.",
        verdict="pass", artifact="docs/DEVICE-MATRIX.md"),
]

CLAIMS = [
    dict(
        id="K-INST-318", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="761",
        epistemic="bounded",
        text="Device choice in this project is decided per task and starts from a measurement on the host: of six tasks, four are CPU wins,"
             " one is still owed a measurement and one (SHA-256, 323 MB/s measured against about 22 GH/s published, 68x) is a GPU win"
             " blocked on hardware. The keystream screen and the doublet null cannot both move: the screen is pinned to MT19937, a sequential"
             " recurrence whose published GPU implementations trail the CPU, while the null needs only statistical equivalence and can use a"
             " counter-based generator on any device.",
        detail="Why bounded. The GPU side is a published anchor scaled to a card nobody here has run, so it prices a decision rather than"
               " describing this machine - there is no GPU measurement in this repository and the page says so. The CPU side is measured and"
               " reproducible. What the row establishes is the part that survives a rented card: which tasks may move at all, because"
               " MT19937's recurrence and MTGP's existence are facts about algorithms rather than about hardware, and the fidelity column is"
               " what turns 'would be faster' into 'may be used'. related: EXP-671-DEVICE-MATRIX, K-INST-316, docs/OPTIMIZATIONS.md.",
        evidence=["analysis/device_matrix.py", "analysis/device-matrix.jsonl", "docs/DEVICE-MATRIX.md", "docs/OPTIMIZATIONS.md"],
        exp="EXP-671-DEVICE-MATRIX"),
]


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_reproduce.py"], check=True)
    subprocess.run(["python3", "analysis/build_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/device_matrix.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/check_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
