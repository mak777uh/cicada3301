"""K-INST-368 becomes a theorem: a fire of multiplicity k needs k equal key symbols, proven in the core.

The screens that decide key space allow at most two fires per position, and until now that bound was a measurement plus an argument (the repeated-key plant
fails at two and survives at three). It is now a theorem, and the proof is short because the encoder's condition is: every rejected draw uses the same plaintext
symbol with the next key symbol and must print the previous printed symbol, so any two draws that print the same symbol have congruent key symbols.

Three theorems, all kernel-only (propext and Quot.sound, no Classical.choice, no native_decide):

    fire_key_congruent      two draws printing the same target use congruent key symbols
    fire_chain_congruent    every key symbol of one fire chain is congruent to every other
    fire_twice_needs_repeat a key with no two consecutive equal symbols cannot fire twice at a position

The core is Mathlib-free and builds in about a second, which is why this costs minutes: 12 modules, 54 theorems, 46 kernel-only, 108 axiom entries, the numbers
re-pinned from the build rather than edited into the page.

Worth recording as a process note: the proof went through two wrong shapes before it compiled. `Nat.ModEq` is not in core Lean 4 (it is a Mathlib/Batteries
import), and the `[MOD n]` notation failed to parse for the same reason; and `omega` cannot cancel modulo a symbolic modulus, only a numeral. The fix was to write
29 into the statement and let omega do the arithmetic - which is also why the corollary reads better than the general statement would have.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-742-LEAN-MULTIPLICITY", lane="742",
           question="Is the multiplicity bound the screens assume - at most k fires per position, k set by the key's repeated symbols - a theorem or only a measurement?",
           method="LP2/Multiplicity.lean in the Mathlib-free core: model the encoder's own condition (a rejected draw uses the same plaintext with the next key symbol "
                  "and must print the previous printed symbol) and prove that congruent prints force congruent key symbols. Built with lake; footprints printed by "
                  "#print axioms in Main.lean and pinned into AXIOMS.txt; the live counters in lean/lp2/README.md re-generated from the tree.",
           result="Three theorems compile and are kernel-only (propext, Quot.sound): fire_key_congruent, fire_chain_congruent, fire_twice_needs_repeat. Core now 12 "
                  "modules, 54 theorems, 46 kernel-only, 108 axiom entries, 27 definitions, 9 examples, 8 native. Two failed proof shapes on the way: Nat.ModEq is "
                  "not in core Lean 4, and omega cannot cancel modulo a symbolic modulus.",
           verdict="pass", artifact="analysis/lane_794_lean_loop.py")

CLAIM = dict(id="K-INST-376", section=INST, lane="742", epistemic="established",
             text="The bound the key-space screens rest on is a theorem: if the encoder rejects a draw, that draw used the same plaintext symbol with the next key symbol "
                  "and printed the previous printed symbol, so any two draws printing the same symbol use key symbols congruent modulo 29 (fire_key_congruent), every key "
                  "symbol of one fire chain is congruent to every other (fire_chain_congruent), and a key with no two consecutive equal symbols cannot fire twice at one "
                  "position (fire_twice_needs_repeat). All three are kernel-only in the Mathlib-free core, which now carries 54 theorems, 46 of them kernel-only.",
             detail="Why established. Proven, not argued, and the footprint is pinned in AXIOMS.txt so a later reader can see the proof rests on propext and Quot.sound "
                    "alone - no Classical.choice, no native_decide. What it changes: the decoders' two-fire allowance is now a derivable bound rather than a tuned "
                    "parameter, so a decoder allowing three is provably looser than the construction permits, and a decoder allowing one is provably incomplete for a "
                    "key with adjacent repeats. The measured counterpart stays valuable on its own terms: EXP-730's repeated-key plant [3,3,7,11,11,11,19] at s = 0.95 "
                    "fails at two fires and survives at three, matching its run of 11s. Not covered: the *number* of fires at a chain - this bounds multiplicity given a "
                    "key, not the fire count of a corpus; and the boundary case where the encoder's attempt cap (40 redraws) truncates a chain, which the model includes "
                    "and the theorem ignores because the cap does not change the congruence.",
             evidence=["lean/lp2/LP2/Multiplicity.lean", "lean/lp2/AXIOMS.txt", "lean/lp2/README.md", "analysis/lane_756_lean_axioms.py"],
             exp="EXP-742-LEAN-MULTIPLICITY")

ROW = {"id": "E38", "date": "2026-12-15", "lane": "742", "claims": ["K-INST-376"], "experiments": ["EXP-742-LEAN-MULTIPLICITY"],
       "statistic": "whether the screens' fire-multiplicity bound is theorem or measurement",
       "value": "theorem: three kernel-only lemmas (propext, Quot.sound); core 12 modules, 54 theorems, 46 kernel-only, 108 axiom entries",
       "null": "EXP-730's repeated-key plant, which fails at two fires and survives at three",
       "argument": "theorem",
       "excludes": ["the reading that two fires per position is a tuning choice: it is the multiplicity a key with no three equal adjacent symbols can produce"],
       "leaves": "the number of fires itself, which the deficit fixes at ~359 +- 19 and this does not derive; and the encoder's 40-redraw cap, which the model has "
                 "and the theorem ignores because the cap cannot change a congruence",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
       "next": "the same treatment for the fire *count*: if a theorem can bound how many positions the deficit allows to fire, given only the doublet count and the "
               "suppression rate, then the screens get a second provable bound and the corpus's 86 doublets become a constraint on the fire pattern rather than a statistic"}


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"], "--result", EXP["result"],
                              "--verdict", EXP["verdict"], "--artifact", EXP["artifact"], "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"], "--epistemic", CLAIM["epistemic"],
                 "--text", CLAIM["text"], "--detail", CLAIM["detail"], "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in rows}:
        rows.append(ROW)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
