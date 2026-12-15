"""Record the instrument unification: the engine is on the pin, and its own gate is green for the first time since December.

The previous lanes located the split and priced it. This one closes it in the only way that edits neither the panel nor the record: the pin stays
as it is, the pre-pin reference vectors are preserved verbatim, and the replacement reference is generated from the pin by the Python oracle's
own pipeline. `export_data.py` was also broken on the current tree - it asserted a nine-row LM while `panel.npz` carries twelve registers - so
it now selects the nine by name and takes MU/SD from the panel's own `cal(L_SCREEN)` instead of from constants recorded before the rebuild.

What that buys is a working trust anchor: `./grind27 --self-test` prints V1 64/64 vector-exact (worst |dpmax| 0.000e+00), V2 planted screen
exact at 17.931158509762 with a 12.93 margin over the bar, and V3 drill exact at 2149309687 -> 6.82583546184365. Fourteen of sixty-four
reference pmax values moved, up to 0.7385, and on every one of them the plaintext, beam score, pointer, skip count and character count are
unchanged - which is the measurement that separates a calibration change from a decoder change.

What it does not buy is a resumable S2, and that is stated rather than implied: the PREREG for the exact relation requires its own planted
control and its own vector file before that lane's null may count, and the vectors in hand are the pair relation's. Building them is the next
step, not a detail to skip on the way to a coverage number.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-694-INSTRUMENT-UNIFIED", lane="782",
         question="Can the engine and the oracle be put on one instrument without editing the panel or destroying the old reference record, and "
                  "does the engine's own gate then pass?",
         method="Reference vectors regenerated with pyref.stage_a_full against the pinned panel (4 processes), the previous file preserved "
                "verbatim as vectors-pre-pin.json; export_data.py repaired to select the nine registers by name out of the panel's twelve and to "
                "read MU/SD from the panel's own calibration at the screen length; engine rebuilt with the documented flags and re-gated.",
         result="Yes, and the gate is green for the first time since December: V1 64/64 vector-exact (worst |dpmax| 0.000e+00), V2 planted "
                "screen exact at 17.931158509762 (margin 12.93 over the 5.0 bar), V3 drill exact at 2149309687 -> 6.82583546184365. Fourteen of "
                "sixty-four pmax values moved by up to 0.7385; every plaintext, beam score, pointer, skip count and character count unchanged. "
                "The planted control's own pmax did not move, which confirms the plant's argmax was never the Welsh register.",
         verdict="pass", artifact="analysis/lane_782_regenerate_vectors.json"),
]

CLAIMS = [
    dict(id="K-INST-337", section=SEC, lane="782", epistemic="established",
         text="The R27 engine now runs on the pinned instrument and its gate passes: V1 64/64 vector-exact, V2 planted screen exact at "
              "17.931158509762 with a 12.93 margin, V3 drill exact. The reference was regenerated from the pin (14 of 64 pmax moved by up to "
              "0.7385, every decode artifact unchanged) and the pre-pin file survives verbatim as P0-spec/vectors-pre-pin.json; export_data.py "
              "now selects the nine registers by name out of the panel's twelve and reads MU/SD from the panel's own cal(120).",
         detail="Why established. The gate was executed after the change and its output is the evidence: three independent controls, one of them "
                "a planted signal, all exact to 0.000e+00. What it settles: the engine's scores and the oracle's adjudication now describe the "
                "same instrument, so a candidate selected at the bar is judged by the numbers that selected it - the split measured in "
                "K-INST-336 is closed. What it does not settle: the exact relation's own planted control and vector file, which the S2 PREREG "
                "requires before that lane's null may count; the vectors regenerated here are the pair relation's. So S2 is now *resumable* but "
                "its null is not yet *admissible*, and the difference is the next step rather than a footnote. related: EXP-694, K-INST-336, "
                "the December V1-GATE-FAILURE.",
         evidence=["analysis/lane_782_regenerate_vectors.py", "analysis/lane_782_regenerate_vectors.json",
                   "analysis/round27/P1-engine/export_data.py", "analysis/round27/P1-engine/BUILD.md",
                   "analysis/round27/P0-spec/vectors-pre-pin.json"],
         exp="EXP-694-INSTRUMENT-UNIFIED"),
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
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
