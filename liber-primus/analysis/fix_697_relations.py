"""Repair two malformed relations this turn wrote: `record_claim(experiment=...)` wants an id, not the record.

`map_ledger.record_claim` stores `{"type": "produced_by", "target": experiment}` verbatim (line 183), and its own
docstring shows `experiment=exp` with `exp` the dict returned by `record_experiment`. Passing the dict therefore
embeds a whole record inside a relation, which is unhashable and crashes `build()`. Nothing epistemic changes here:
the two claims keep their text, and the relation is replaced by the id it was always meant to be.
"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
EXP_ID = "EXP-785-CLEAR-WINDOWS"

rows = [json.loads(l) for l in io.open(LEDGER, encoding="utf-8") if l.strip()]
fixed = 0
for r in rows:
    for rel in r.get("relations") or []:
        t = rel.get("target")
        if isinstance(t, dict):
            rel["target"] = t.get("id", EXP_ID)
            fixed += 1
with io.open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
    for r in rows:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("repaired", fixed, "relation(s); rows", len(rows))
