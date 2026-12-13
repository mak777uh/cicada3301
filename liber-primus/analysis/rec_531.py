"""File the library-skip gate: the leg is a re-run, not a rebuild - and start it."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-557-LIBRARY-SKIP-GATE", lane="552",
         question="Row B says every family must be re-read with the interrupter skipped, and the library running key is the "
                  "only positive-capable one. Its stage 1 is a rigid difference between ciphertext and key text at every "
                  "offset. Does that screen still keep a true offset when both sides lose their F runes?",
         method="Plant, both conventions, same key text (kjv.txt), same true offset 400, page 45's own length: as-is "
                "(ciphertext and key with F in place, screen as shipped) and skip-aware (both F-stripped, screen unchanged). "
                "The question is the rank of the true offset in each.",
         result="Both keep it at rank 0: -11.4764 as-is, -11.5015 skip-aware, over spans of 284 922 and 277 122 offsets. "
                "So the leg does not need a skip-aware screen, only a re-run - which is 87 library texts and 21.4 M runes "
                "per page at about 180 s a page, 54 pages, resumable through analysis/lane_553_library_skip_sweep.py. The "
                "first two pages read -13.6425 (page 16, gap 2.1989 against a plant band of -11.4436) and the sweep "
                "continues in the background.",
         verdict="pass", artifact="analysis/lane_552_library_skip_gate.json"),
]

CLAIMS = [
    dict(id="K-INST-216", section="5. External keys and the string-seed class", lane="552", epistemic="established",
         text="The library running key can be re-read under the interrupter-skipped convention at the same cost as the "
              "original read: its rigid stage-1 screen keeps a planted true offset at rank 0 both with F as a normal rune "
              "(-11.4764) and with F stripped from ciphertext and key text (-11.5015). What row B needs is therefore a "
              "re-run of 54 pages at about 180 s each, not a new instrument.",
         detail="Filed because it prices the largest open item on the queue. Without it, row B would have been read as 'the "
                "library instrument predates the convention and must be rebuilt', which is what happened to the mechanism "
                "branch when the doublet null turned out to be unsupported - and that rebuild cost three days. Bounded by "
                "one plant on one page: a single offset surviving a single screen is evidence that the screen is convention-"
                "agnostic in kind, not a measurement of its power on all 54 pages.",
         evidence=["analysis/lane_552_library_skip_gate.json", "analysis/lane_552_library_skip_gate.py"],
         exp="EXP-557-LIBRARY-SKIP-GATE"),
]


def main():
    have = ids()
    for e in EXPERIMENTS:
        if e["id"] in have:
            print("present", e["id"])
            continue
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", str(e["lane"])], check=True)
        print("recorded", e["id"])
    for c in CLAIMS:
        if c["id"] in have:
            print("present", c["id"])
            continue
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", str(c["lane"]),
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
        print("recorded", c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
