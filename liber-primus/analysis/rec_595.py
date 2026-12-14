"""The second 2026-12 audit: round 27 closed by measurement, the panel pinned, and four front-door defects fixed.

The audit's headline was right and is now a result rather than a reading: round 27's open contradiction is resolved. The project had
recorded its own condition for closing it - re-screen seed 35563892 under the exact relation - and never ran it. It is ran here
(EXP-646): the reference pipeline reproduces the stored pmax to the last digit, the optimal decode takes **zero skips**, and
therefore the skip budget, which is all the relation changes, cannot alter it. The flag is genuine and it is the same object the
oracle already adjudicated NOISE-CROSSER.

The audit's mechanism was also right, and this goes one step further: `G_NHITS` is not merely lost on restart - it can never be
recovered, because `load_lane_state()` restores cursors and `best_pmax` but not the hit list, and the flagged seed sits 284M behind
the resumed cursor of its own band. Every checkpoint from then on must write zero. That makes the zero in STATUS.json structural
evidence of nothing, which is exactly what the resolution document says.

Two other things became measurable and are now pinned:

  * the panel. The December crisis is about *rebuilding* the panel from corpora (Welsh lost, 9x9 whitening needs all nine). It is
    not about *using* it: `panel.npz` is in the tree, loads all nine registers, and `pyref.expected_lm_sha256()` - which recomputes
    the digest from the npz itself - equals the sha256 of the committed `panel_lm.f32` to the byte (EXP-648). Variant (a) is
    therefore already satisfiable, and it is enforced by preflight from now on.
  * the engine's hit accounting (EXP-647). Per-lane append-only `hits_<lane>.jsonl`, fsynced, re-read on resume, with STATUS
    reporting the on-disk count beside the in-memory one. It compiles clean under `gcc -fsyntax-only -fopenmp -Wall -Wextra` and
    the compile is now a preflight check. It cannot be *run* here without the engine's data paths; that limit is stated, not hidden.

The four legibility defects are fixed rather than described (EXP-649): the README badge points at this fork's CI, the newcomer's
file #3 is the live ledger instead of the 2026-08-24 snapshot, the running-status claims now come from `STATUS-NOW.json` with
`ps`-measured emptiness, and `PROVENANCE.md` carries the divergence section its own §1 demands.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-646-ROUND27-EXACT-RESCORE", lane="742",
        question="Was seed 35563892 genuinely re-flagged by lane S2 under the exact relation, or did the hit record carry over "
                 "from the S1 run?",
        method="The reference pipeline the oracle used (pyref, importing round 25's runner verbatim) decoded the seed three times: "
               "with the pairing relation's skip budget (8), with the exact relation's (3), and with none (0). Each run reports "
               "pmax, the skip count in the optimal path, the firing panel register and the head of the reading. The judge is the "
               "stored value in run/top_S2.json and run/HIT-CANDIDATE.json.",
        result="The flag is genuine and the decode is relation-invariant by construction: pmax 7.6707232992600876 in all three runs, "
               "delta from the stored value 0.00e+00, **zero skips taken**, firing register LP1_REAL, and the same 90-rune head in "
               "each. The relation only sets the skip budget, and the optimum does not spend it, so the object S2 scored is the "
               "object S1 scored - the one the oracle killed on 2026-09-07 (hitfn20 clause 1 FAIL at L=240, 4.964 against a 7.384 "
               "bar). Both files were right about the flag and STATUS.json's zero is explained by the counter, not by the sweep.",
        verdict="pass", artifact="analysis/round27/ROUND27-S2-FLAG-RESOLUTION.md"),
    dict(
        id="EXP-647-GRIND27-HITS-PERSISTENCE", lane="743",
        question="Can the hit counter and the hit flag desynchronise again after a restart?",
        method="grind27.c was patched in three places, following the audit's recommendation and the file's own idioms: an "
               "append-only per-lane `hits_<lane>.jsonl` written with fflush+fsync at the moment a crosser is registered; "
               "`count_hit_lines()` and STATUS reporting `n_claim_bar_hits` from the file with the in-memory value beside it; and "
               "`restore_hits()` in run_lane() after load_lane_state(), rebuilding G_NHITS and G_HITS from the log. Compiled with "
               "gcc -fsyntax-only -fopenmp -Wall -Wextra, and the five structural checks are asserted.",
        result="Compiles with zero diagnostics and all five checks present (append, count, restore, disk-derived status, "
               "restore-on-resume call). The runtime behaviour is not exercised here - the engine needs its data paths and hours - "
               "so the patch is filed as bounded, not proven.",
        verdict="inconclusive", artifact="analysis/lane_745_grind_compile.json"),
    dict(
        id="EXP-648-ROUND27-PANEL-PIN", lane="744",
        question="Can the December panel blocker be lifted without the lost Welsh corpus, and does the pinned panel verify?",
        method="Variant (a) of PANEL-RECOVERY-2026-12-11: treat the panel as a pinned artifact. Checked three ways in this tree - "
               "load the panel through the same adjudicate module the oracle uses and require nine named registers; recompute the "
               "sha256 of the 9x24389 LE float32 export **from panel.npz** via pyref.expected_lm_sha256(); compare with the "
               "committed panel_lm.f32.",
        result="All three hold: nine registers load (EN_MODERN, EN_KJV, LP1_REAL, LATIN, OE, DE, CY, EN_HALFVOWEL, EN_NOVOWEL), "
               "panel.npz hashes to 8eaee66e..., and the digest recomputed from it equals the committed export's "
               "1281d840ca2848d5ab032c38428252aca494298229d39e2ccdaf3c574df0ae82 to the byte. The round-27 re-score in EXP-646 ran "
               "through this panel, which is the practical proof that it works. Rebuilding from corpora remains blocked on CY.",
        verdict="pass", artifact="analysis/lane_744_panel_pin.json"),
    dict(
        id="EXP-649-FRONT-DOOR-LEGIBILITY", lane="746",
        question="Do the front doors tell a reader the truth about this fork - the CI it runs, the ledger it keeps, what is running, "
                 "and where it diverged?",
        method="Each of the four defects the audit named was fixed and then made checkable: the CI badge URL now names this "
               "repository; README's newcomer file #3 is analysis/map-ledger.jsonl with docs/MAP-STATE.md and LEDGER.json marked as "
               "an archived snapshot; llms.txt, AGENTS.md, the fork README banner and AUDIT-PLAN row 2 now agree with "
               "STATUS-NOW.json (as_of 2026-12-14, running: [], measured with ps); PROVENANCE.md gained a dated 'Divergence of "
               "record' section. A new gate, analysis/check_status_consistency.py, fails if a document drifts from STATUS-NOW.json "
               "or if AUDIT-PLAN calls a lane running while STATUS-NOW says nothing is.",
        result="All four fixed. The guard was seen red before it was green: it flagged liber-primus/README.md for not pointing at "
               "STATUS-NOW.json, which is exactly the drift class it exists for. AUDIT-PLAN row 2 - which called the 16/17/18 "
               "corpus reads 'running' while its own text recorded them finished at 56/56 - now says stopped, with the correction "
               "dated in place instead of being silently edited.",
        verdict="pass", artifact="analysis/check_status_consistency.py"),
]

CLAIMS = [
    dict(
        id="K-INST-297", section="7. Round 27 and the engine", lane="742", epistemic="established",
        text="Round 27's open conflict is resolved by measurement: seed 35563892 was genuinely re-flagged by lane S2 under the "
             "exact relation (pmax 7.6707232992600876, reproduced to the last digit with zero skips in the optimal path), and "
             "STATUS.json's n_claim_bar_hits: 0 is an artifact of an in-memory counter that a restart zeroes and a resume never "
             "restores. S2 at 44.14 % coverage has no live candidate and no adjudication debt.",
        detail="The evidence chain, and the part that is stronger than the audit's reading. Identity of pmax across skip budgets 8, "
               "3 and 0 is not a coincidence to be explained by physics - the decode takes **no skips**, so the skip budget cannot "
               "affect it, and the relation lives only in that budget. The counter's zero is likewise structural, not accidental: "
               "load_lane_state() restores cursors, seeds_done, n_candidates, best_pmax and best_word, and not the hit list, while "
               "the flagged seed sits 284M behind its band's resumed cursor - so no later checkpoint can ever see it again. The "
               "consequence stands: the only claim-bar crosser of S2 is the decode the oracle killed on 2026-09-07, and resuming S2 "
               "requires no adjudication first. Reopens if: a re-score under a relation that changes more than the skip budget "
               "returns a different pmax - which this write-up does not cover.",
        evidence=["analysis/lane_742_round27_rescore.json", "analysis/round27/ROUND27-S2-FLAG-RESOLUTION.md",
                  "analysis/round27/ORACLE-35563892.md"],
        exp="EXP-646-ROUND27-EXACT-RESCORE"),
    dict(
        id="K-INST-298", section="7. Round 27 and the engine", lane="744", epistemic="established",
        text="The round-27 panel is usable on a fresh host without the lost Welsh corpus: panel.npz loads all nine registers and its "
             "recomputed float32 export matches the committed panel_lm.f32 bit for bit. Variant (a) - pin the artifact - is in force "
             "and enforced by preflight; only *rebuilding* the panel remains blocked on CY.",
        detail="What this does and does not settle. It settles that the instrument the bars were computed against is the instrument "
               "present, so R27-S2 is resumable from this tree and the December 'cannot resume here' blocker no longer applies - the "
               "re-score in K-INST-297 ran through this panel. It does not settle reproducibility from corpora: CY (524 561 B) is "
               "still missing, so variant (b) would change every Gumbel bar and is not taken. The distiction to keep straight is "
               "build-versus-use, and it is the reason the blocker was over-read.",
        evidence=["analysis/lane_744_panel_pin.json", "analysis/round27/P1-engine/PANEL-PIN.md"],
        exp="EXP-648-ROUND27-PANEL-PIN"),
    dict(
        id="K-INST-299", section="7. Round 27 and the engine", lane="743", epistemic="bounded",
        text="The engine's hit accounting is patched so that a restart cannot desynchronise the counter from the flag: an append-only "
             "per-lane hits_<lane>.jsonl, a STATUS count read from that file, and a resume that rebuilds the in-memory counter from "
             "it. It compiles clean; it has not been run.",
        detail="Bounded, and why. A clean compile with -Wall -Wextra proves the patch is well-formed C and that its symbols resolve; "
               "the preflight check asserts the five structural pieces are present. It does not prove the log's runtime behaviour - "
               "that would need a live lane against the panel, which this image cannot run. Until such a run exists, the honest status "
               "is 'the defect class is addressed in code and unproven at runtime', and that is what this claim says. Reopens to "
               "established when a resumed lane shows the counter matching the log.",
        evidence=["analysis/lane_743_hits_persistence.py", "analysis/lane_745_grind_compile.json"],
        exp="EXP-647-GRIND27-HITS-PERSISTENCE"),
    dict(
        id="K-INST-300", section="9. Instruments and discipline", lane="746", epistemic="established",
        text="The four legibility defects of 2026-12 are fixed and guarded: CI badge names this fork, the newcomer's ledger pointer is "
             "the live registry rather than the archived snapshot, running-status claims are generated from STATUS-NOW.json and "
             "checked against it, and PROVENANCE.md declares the divergence it demands of itself. The status guard was seen red "
             "before green.",
        detail="Why this is filed as an instrument claim rather than housekeeping. The drift it fixes is the same failure mode the "
               "project wrote PARKED-SWEEPS about, mirrored: prose asserting a state the artifacts contradict, which is how a later "
               "reader skips a live branch or trusts a dead one. The guard makes the class mechanically detectable - it fails if a "
               "document's STATUS-NOW marker date differs from the JSON, if a document stops pointing at the JSON, or if AUDIT-PLAN "
               "calls a lane 'running' while the JSON's running list is empty. AUDIT-PLAN row 2 was corrected in place with a date "
               "rather than quietly, per the project's superseded-culture.",
        evidence=["analysis/check_status_consistency.py", "STATUS-NOW.json", "PROVENANCE.md", "FORK-DELTA.md"],
        exp="EXP-649-FRONT-DOOR-LEGIBILITY"),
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
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
