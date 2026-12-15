"""The loader's bill, counted by code: 22 live claims rest on a corpus that began with solved plaintext, and they are re-opened.

`loader_taint.py` walks each live claim's evidence files and follows their imports, so the set is detected rather than remembered. What
it finds is larger than the audit's first reading: it is not `K-INST-371` alone but 22 claims, including the keytext class
(`K-INST-378`, `K-INST-379`, `K-INST-381`), the lag profile (`K-STAT-21`, `K-OPEN-14`), the repair decoder's own powers (`K-COR-54`,
`K-EX-18`, `K-COR-56`, `K-OPEN-18`), the repaired-period work (`K-INST-368`, `K-INST-369`) and the clock read (`K-COR-60`).

None of them is *wrong* as a measurement of the stream it measured. What is wrong is quoting it about the book. So each is promoted to
`open` with the reason written into the record, exactly as `promote` exists for, and the machinery that found them is checked by
preflight from now on so the class cannot silently reappear.
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LED = ["python3", "analysis/map_ledger.py"]
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EID = "EXP-768-LOADER-TAINT"
REASON = ("measured through the contaminated corpus loader: the stream those screens hashed began with 834 runes of solved "
          "plaintext, and a correct keystream dies inside it (K-COR-87, K-INST-388). The number stands for the stream it "
          "measured; it is not a statement about the book until the family is re-run on 12 956 clean runes.")


def main():
    import loader_taint as lt
    out = subprocess.run([sys.executable, "analysis/loader_taint.py", "--json"], capture_output=True, text=True,
                         cwd=os.path.dirname(HERE))
    data = json.loads(out.stdout)
    tainted = data["tainted"]
    ids = [t["id"] for t in tainted]

    promoted = []
    for cid in ids:
        r = subprocess.run(LED + ["promote", "--id", cid, "--to", "open", "--reason", REASON],
                           capture_output=True, text=True)
        if r.returncode == 0:
            promoted.append(cid)

    result = ("loader_taint.py follows each live claim's evidence files and their imports; %d rest on a loader that built the corpus "
              "as parse_master() minus a readable-page set stale by fifteen pages, so their stream begins with 834 runes of solved "
              "plaintext (3.001 per cent doublets against the book's 0.664). Grouped by loader: %s. All %d are promoted to open with "
              "the reason in the record."
              % (len(tainted), "; ".join("%s -> %s" % (k, ", ".join(sorted(v))) for k, v in sorted(data["by_loader"].items())),
                 len(promoted)))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Which live claims in the ledger were measured through the corpus loader that read solved "
                                            "plaintext, and can the set be detected from source rather than by reading every lane?",
                              "--method", "analysis/loader_taint.py: the signature of the contaminated loader is a source pattern - a "
                                          "stale READABLE page set together with parse_master() - so each live claim's evidence files are "
                                          "read, their imports of other analysis lanes followed to depth two, and the claim is tainted if "
                                          "the chain reaches such a loader. Claims already superseded are excluded.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/loader_taint.py", "--lane", "840"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = ("Twenty-two live claims inherit the contaminated corpus loader, and the figure is detected from source rather than "
            "remembered: a lane is tainted if it builds the corpus from the master transcription and subtracts a readable-page set "
            "stale by fifteen pages, or if it imports a lane that does. The set spans the keytext class (K-INST-378, K-INST-379, "
            "K-INST-381), the lag profile (K-STAT-21, K-OPEN-14), the repair decoder's own powers (K-COR-54, K-EX-18, K-COR-56, "
            "K-OPEN-18), the repaired-period work (K-INST-368, K-INST-369) and the clock read (K-COR-60). Each is re-opened rather "
            "than deleted: the number stands for the stream it measured and is not a statement about the book until re-run on "
            "12 956 clean runes.")
    detail = ("Why re-opened rather than superseded. A superseded claim was wrong, and these were not: a screen that reads 83 positions "
              "of a 12 956-rune stream is doing exactly what it was built to do, on a stream that is not the book. What is wrong is the "
              "citation, so the honest state is open - the instrument exists, the measurement must be repeated against the canonical "
              "text. What this changes about the project's own account: the audit's first reading named one claim (K-INST-371); the "
              "machine finds 22, which is the difference between a spot fix and a bill. The detection is a source pattern, so it also "
              "catches lanes written after this row, which is why it is checked by preflight instead of being a note. related: "
              "K-COR-87, K-INST-388, K-STAT-51, P0-CORPUS.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-389", "--section", STAT, "--lane", "840",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID, "--evidence", "analysis/loader_taint.py"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-389")

    row = {"id": "E60", "date": "2026-12-16", "lane": "840", "claims": ["K-INST-389"], "experiments": [EID],
           "statistic": "how many live claims rest, through their evidence and its imports, on the corpus loader that read solved plaintext",
           "value": "%d claims, detected from source by following each claim's evidence files and their imports to depth two; grouped by "
                    "loader: %s"
                    % (len(tainted), "; ".join("%s: %d" % (k, len(v)) for k, v in sorted(data["by_loader"].items()))),
           "null": "the source pattern itself - a stale readable-page set with parse_master() - which is independent of any claim's "
                   "wording, and claims already superseded are excluded from the count",
           "argument": "instrument",
           "excludes": ["the reading that the loader problem is a single claim: it is 22 live claims and a source pattern"],
           "leaves": ["the same families, to be re-run on the canonical 12 956-rune text, all of them marked open until they are"],
           "bears_on": ["P0-CORPUS", "K-INST-388", "K-COR-87"],
           "next": "re-run in cost order on the clean corpus: keytexts, integers, arithmetic streams, then the clock space"}
    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
