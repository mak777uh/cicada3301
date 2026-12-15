"""Four rows of the elephant map were citing claims the ledger had already retired. The gate caught them; this fixes them.

`elephant_gate.py` refuses a row that cites a superseded claim without saying so, because such a row reads as live evidence to anyone
who does not open the ledger. It found four at the first run:

  * `E31` cited `K-STAT-42`, retired in favour of `K-STAT-43` (suppress-then-permute 0.849 per cent against permute-then-suppress
    0.587-0.602) - the row's power bound stands, its reading of the deficit does not;
  * `E33` cited `K-INST-371`, which the loader finding superseded: the keytexts were "rejected past 17 runes" because the stream
    began with 834 runes of solved plaintext, and 17 is where a correct keystream dies in that stream (`K-INST-388`);
  * `E34` cited `K-INST-372`, retired in favour of `K-INST-378`, and the successor is itself re-opened by the loader finding;
  * `E35` cited both `K-INST-373` and its own successor `K-INST-375`, which is a citation of a correction as if it were a result.

Two are re-pointed at their live successor and two carry the void in their own text, so each row says out loud what state it is in.
"""
import io
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
NOTE_VOID = (" VOID by the loader finding: the corpus those screens hashed began with 834 runes of solved plaintext, so the "
             "rejection is the loader's and not the candidate's (K-COR-87, K-INST-388, E58); the family is re-opened and must be "
             "re-run on the 12 956-run canonical text.")
NOTE_REPOINT = " (row re-pointed at %s, which supersedes the claim this row was written against.)"


def main():
    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    changed = []
    for r in rows:
        if r["id"] == "E31":
            r["claims"] = ["K-STAT-43"]
            r["value"] = (r.get("value") or "") + NOTE_REPOINT % "K-STAT-43"
            changed.append("E31 -> K-STAT-43")
        elif r["id"] == "E33":
            r["value"] = (r.get("value") or "") + NOTE_VOID
            r["next"] = ("re-run the keytext library on the clean corpus before any variant derivation is tried: the earlier "
                         "rejections measured the loader")
            changed.append("E33 voided")
        elif r["id"] == "E34":
            r["claims"] = ["K-INST-378"]
            r["value"] = (r.get("value") or "") + NOTE_REPOINT % "K-INST-378" + NOTE_VOID
            changed.append("E34 -> K-INST-378, voided")
        elif r["id"] == "E35":
            r["claims"] = ["K-INST-375"]
            r["value"] = (r.get("value") or "") + NOTE_REPOINT % "K-INST-375"
            changed.append("E35 -> K-INST-375 only")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    for lane in ("analysis/elephant_map.py", "analysis/elephant_view.py"):
        subprocess.run(["python3", lane], check=True)
    print("; ".join(changed))
    r = subprocess.run(["python3", "analysis/elephant_gate.py"], capture_output=True, text=True,
                       cwd=os.path.dirname(HERE))
    print((r.stdout or r.stderr).strip()[-800:])


if __name__ == "__main__":
    main()
