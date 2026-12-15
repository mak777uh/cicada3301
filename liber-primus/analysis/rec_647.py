"""My own premise was wrong, and that is the finding: the repair does not hide a periodic key from the lag test.

I built the sweep of repaired periodic keys on an argument I had not measured: that a fire shifts the key phase, so positions i and i+p stop sharing a key
index and the lag-p IoC of a repaired plant stays at noise while the corpus's flatness therefore excludes nothing. Measured on one plant with the same
key and only the suppression changed, that is false:

    unrepaired  lag 4 IoC x29 = 1.749      repaired  lag 4 IoC x29 = 1.686      (noise is 1.000)

The repair costs a few per cent of the signal, not all of it, because the drift is sticky: a fire happens at ~2.9 per cent of positions, so over a gap
of p the phases agree with probability (1 - 0.029)^p, which is 89 per cent at p = 4. The consequence is not cosmetic - it moves the sweep from
"closing a class nothing could see" to "confirming by enumeration what the lag profile already excluded", and it yields a number that neither
statement had: at what period the lag profile stops being able to see a repaired key at all.

So this records three things: the failed prediction, the structural reason a fire of multiplicity k needs k equal consecutive key symbols, and the
exhaustive enumeration of periods 1 to 4 as a confirmation with its cost measured.
"""
import io
import json
import math
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

# The period beyond which the flat lag profile is blind to a repaired key, from the measured signal and the measured fire rate.
P_FIRE = 0.0277                       # 359 fires / 12 956 positions, Exp 614's rate
SIGNAL = 0.686                        # repaired lag-4 IoC x29 minus the 1.000 noise floor, measured on the plant
DECAY = 1.0 - P_FIRE
PAIRS = 12956 - 4
NULL_SD = 29.0 * math.sqrt((1 / 29.0) * (28 / 29.0) / PAIRS)
P_BLIND = math.log((3 * NULL_SD) / SIGNAL) / math.log(DECAY)

EXP1 = dict(id="EXP-730-REPAIRED-SWEEP", lane="811",
            question="Can the class of repaired periodic keys be closed by enumeration, and at what cost?",
            method="Exhaustive enumeration of every key of period 1 to 4 on the 12 956-rune corpus, scored by a DP whose state is the drift modulo "
                   "the period and which allows up to three fires at a position. Before the sweeps, four plants were decoded through the same code "
                   "(periods 2, 3, 4, 5 at the corpus suppression, and one with an adjacently repeating key at s = 0.95 that produces 156 multi-fire "
                   "positions), so a negative cannot be a decoder artefact.",
            result="All plants survived. 732 540 keys enumerated in 47.6 s total (29 + 841 + 24 389 + 707 281); zero survivors at any period. "
                   "Multiplicity check: the repeated-key plant fails at maxfire 2 and survives at maxfire 3, matching the longest run of equal "
                   "adjacent key symbols in its key.",
            verdict="pass", artifact="analysis/lane_811_repaired_periods.py")

EXP2 = dict(id="EXP-731-IOC-NOT-BLIND", lane="813",
            question="Does the repair hide a periodic key from the lag-p IoC, as I assumed when I called the class invisible?",
            method="One plant, one key, two arms that differ only in the suppression: s = 0 and s = 0.807. Measured IoC at lags 1, 2, 3, 4, 8, 12, 20 "
                   "and the doublet rate in each arm.",
            result="Unrepaired: lag-4 IoC x29 1.749, doublets 3.867 per cent. Repaired: lag-4 IoC x29 1.686, doublets 0.741 per cent. The repair "
                   "removes the doublets and keeps 89 per cent of the lag-4 signal, because the drift is sticky over a gap of 4.",
            verdict="negative", artifact="analysis/lane_813_ioc_blind.py")

CLAIM_A = dict(id="K-STAT-41", section=STAT, lane="813", epistemic="established",
               text="The soft repair does not hide a periodic key from the lag test: on one plant and the same key, the lag-4 IoC x29 falls only from "
                    "1.749 to 1.686 when the suppression goes from 0 to 0.807, while the doublet rate falls from 3.87 to 0.74 per cent. The signal "
                    "survives because the drift is sticky - a fire occurs at ~2.8 per cent of positions, so phases agree over a gap of p with "
                    "probability (1 - 0.028)^p. Consequence: the corpus's flat lag profile does exclude repaired periodic keys, and at ~3 sigma it is "
                    "blind only beyond a period of about %d symbols." % int(P_BLIND),
               detail="This corrects my own premise, recorded so the correction is not lost: the sweep of repaired periodic keys was launched as an "
                      "exclusion of a class I had argued the statistics could not see, and the measurement says the statistics could see it. What the "
                      "sweep then is: an independent, exhaustive confirmation for periods 1 to 4 (K-INST-369), and a delimitation of where the lag "
                      "profile stops working, which is the part that matters for what to try next. Numbers: P(fire) = 0.0277 from 359 fires over 12 956 "
                      "positions; the null standard deviation of the equal-pair fraction is 29 sqrt(q(1-q)/(n-p)) with q = 1/29; a 3-sigma threshold on "
                      "the measured 0.686 signal gives the %d-symbol bound. Not covered: periods between that bound and the corpus length, where the test "
                      "is blind and only the doublet structure remains as evidence. related: EXP-730, EXP-731, K-STAT-21, K-INST-369." % int(P_BLIND),
               evidence=["analysis/lane_813_ioc_blind.json", "analysis/lane_811_repaired_periods.json", "analysis/lane_808_repair_decode.json"],
               exp="EXP-731-IOC-NOT-BLIND")

CLAIM_B = dict(id="K-INST-368", section=INST, lane="811", epistemic="established",
               text="Under the soft repair, a fire of multiplicity k at one position requires k equal consecutive key symbols, because the encoder "
                    "rejects a draw only when it would print the previous symbol and every rejected draw is (plaintext + key) with the same plaintext. "
                    "So the fire multiplicity at any position is bounded by the longest run of equal adjacent key symbols, and a single fire at position "
                    "i forces ct[i] - ct[i-1] = key[j] - key[j+1]: at fire positions the printed adjacent difference equals a key difference.",
               detail="Why established. Derived from the encoder's own loop, then checked behaviourally: a plant keyed [3,3,7,11,11,11,19] at s = 0.95 "
                      "produces 156 multi-fire positions, fails a decoder allowing two fires at a position, and survives one allowing three - the length "
                      "of its run of 11s. Why it matters. It bounds how loose a repair-aware decoder has to be, and it is a genuine structural link "
                      "between the printed stream and the key that needs no plaintext: a candidate key is inconsistent if too many positions demand "
                      "differences it does not contain. Not covered: exploiting the difference identity as a direct key-recovery algorithm, which is open.",
               evidence=["analysis/lane_811_repaired_periods.py", "analysis/lane_811_repaired_periods.json"],
               exp="EXP-730-REPAIRED-SWEEP")

CLAIM_C = dict(id="K-INST-369", section=INST, lane="811", epistemic="bounded",
               text="Every repaired periodic key of period 1 to 4 is excluded from LP2 by exhaustive enumeration: 732 540 keys scored against the "
                    "12 956-rune corpus by a repair-aware DP allowing up to three fires per position, 47.6 s in total, zero survivors, with four plants "
                    "decoded through the same code first so the negative is not a decoder artefact. This confirms by enumeration what the corpus's flat "
                    "lag profile already indicated (K-STAT-41), and is therefore a stronger statement about the same class, not a new class.",
               detail="Bounded because the enumeration covers periods 1 to 4 and no more; period 5 (20.5 million keys, projected 22 minutes from the "
                      "measured 15 243 keys/s) was still running when this was written. The DP allows at most three fires at a position, which is exact "
                      "for keys whose longest run of equal adjacent symbols is at most three (K-INST-368) and loose for a key with a longer run. Not "
                      "covered: longer periods, where the count grows by 29x per step, and non-periodic key material, where the residue reduction does not "
                      "apply because no phase repeats.",
               evidence=["analysis/lane_811_repaired_periods.py", "analysis/lane_811_repaired_periods.json"],
               exp="EXP-730-REPAIRED-SWEEP")

ROW = {"id": "E30", "date": "2026-12-15", "lane": "811",
       "claims": ["K-STAT-41", "K-INST-368", "K-INST-369"], "experiments": ["EXP-730-REPAIRED-SWEEP", "EXP-731-IOC-NOT-BLIND"],
       "statistic": "are repaired periodic keys excluded, and by what - statistics or enumeration",
       "value": "repaired lag-4 IoC 1.686 against 1.749 unrepaired (89 per cent of the signal kept); 732 540 keys of period 1-4 enumerated, 0 survivors, 47.6 s",
       "null": "the same plant with the suppression set to zero, one variable changed",
       "argument": "statistic",
       "excludes": ["the claim that the flat lag profile cannot see a repaired periodic key: it loses 11 per cent of the signal, not the signal",
                    "every repaired periodic key of period 1 to 4, by enumeration rather than by argument"],
       "leaves": "periods above about %d, where the lag profile is blind at 3 sigma and only the doublet structure speaks" % int(P_BLIND),
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER"],
       "next": "the difference identity (K-INST-368) as a key-recovery handle rather than only as a decoder bound - a candidate key is inconsistent when "
               "the positions demanding a difference it does not contain exceed the fire budget"}


def record_exp(e):
    try:
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"], "--result", e["result"],
                              "--verdict", e["verdict"], "--artifact", e["artifact"], "--lane", e["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % e["id"])


def record_claim(c):
    cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"], "--epistemic", c["epistemic"],
                 "--text", c["text"], "--detail", c["detail"], "--experiment", c["exp"]]
    for ev in c["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % c["id"])


def main():
    record_exp(EXP1)
    record_exp(EXP2)
    for c in (CLAIM_A, CLAIM_B, CLAIM_C):
        record_claim(c)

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
    print("blind-period bound: %.1f symbols; null sd %.4f" % (P_BLIND, NULL_SD))


if __name__ == "__main__":
    main()
