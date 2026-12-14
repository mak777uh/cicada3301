"""Which negatives in the ledger are entitled to be read as evidence.

Adopted from the discipline in mak777uh/marfagenez, PROTOCOL.md: a control must (1) fire where the effect is known to be present,
(2) stay silent where it is known to be absent, and (3) be specific - and a control that cannot fail is fake. The corollary is
the one this project keeps tripping over: a negative from an instrument whose control did not pass is not a measurement, it is
an absence of measurement.

This tool does not police the ledger, it reports on it. Every experiment whose verdict is a negative or a failure is classified
by whether its own write-up shows control evidence - a plant, a positive control, a calibration, a measured power - and the ones
without it are printed as a list to be read as `bounded` rather than `established`. The classification is deliberately crude and
text-based: it can miss a control described in unusual words, which is why its output is a reading list and not a verdict.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "map-ledger.jsonl")

CONTROL_WORDS = ("plant", "control", "positive control", "calibrat", "power", "sensitivity", "false positive",
                 "null rate", "plant-and-recover", "gate")


def load(path=LEDGER):
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def classify(rec):
    text = " ".join(str(rec.get(k, "")) for k in ("question", "method", "result", "detail", "text")).lower()
    return [w for w in CONTROL_WORDS if w in text]




def _add_scope_reference(db: pathlib.Path, task_id: str, spec_name: str) -> None:
    """Добавить в базу версию задачи, которая называет спеку в write_scope (P-107)."""
    payload = json.dumps({"id": task_id, "write_scope": ["docs/designs/" + spec_name]})
    con = sqlite3.connect(db)
    con.execute("create table if not exists task_versions (task_id text, payload_json text)")
    con.execute("insert into task_versions values (?, ?)", (task_id, payload))
    con.commit()
    con.close()

def write_if_changed(path, payload):
    """an artifact that changes only when its content does, so a pinned hash cannot drift on a re-run"""
    text = json.dumps(payload, indent=1)
    try:
        if open(path, encoding="utf-8").read() == text:
            return False
    except FileNotFoundError:
        pass
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return True


def main():
    recs = load()
    exps = [r for r in recs if r.get("kind") == "experiment"]
    negs = [r for r in exps if str(r.get("verdict", "")).lower() in ("negative", "fail", "failed")]
    with_ctl, without = [], []
    for r in negs:
        (with_ctl if classify(r) else without).append(r)

    print("ledger: %d records, %d experiments, %d negative or failed" % (len(recs), len(exps), len(negs)))
    print("negatives whose write-up shows control evidence: %d" % len(with_ctl))
    print("negatives whose write-up shows none:             %d" % len(without))
    if without:
        print("\nread these as bounded, not as evidence:")
        for r in without:
            print("  %-46s %s" % (r.get("id", "?"), str(r.get("question", ""))[:90]))
    thin = [r for r in with_ctl if len(classify(r)) == 1]
    if thin:
        print("\nsingle-keyword control mention (worth a second look): %d" % len(thin))
        for r in thin[:15]:
            print("  %-46s %s" % (r.get("id", "?"), classify(r)[0]))
    out = {"experiments": len(exps), "negatives": len(negs), "with_control": len(with_ctl),
           "without_control": [r.get("id") for r in without],
           "single_keyword": [r.get("id") for r in thin]}
    write_if_changed(os.path.join(HERE, "control_gate.json"), out)
    print("\nwrote control_gate.json")


if __name__ == "__main__":
    main()
