"""Can our own ledger check fail? Planted defects, one per rule it claims to enforce.

Adopted from marfagenez's `gate_probes`: a check that has never been seen red is not a check, it is a printed sentence. The ledger
validator claims to enforce unique ids, valid epistemic levels, evidence on established claims, valid verdicts, known kinds, and
no citations of superseded claims - so each of those gets a planted defect here, applied to a copy of the real ledger, and the
probe records whether the validator went red. A probe that stays green is a hole, and holes are printed as such.

The first probe is not a mutation at all but the exit code: `check` returns non-zero only under `--strict`, so a routine run is
green whatever it prints. That is measured here rather than assumed.
"""
import copy
import importlib.util
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "map-ledger.jsonl")


def load_validator():
    spec = importlib.util.spec_from_file_location("map_ledger", os.path.join(HERE, "map_ledger.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_check(mod, records, strict):
    """write the records to a temporary ledger and run the validator on it"""
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        with open(path, "w", encoding="utf-8") as fh:
            for r in records:
                fh.write(json.dumps(r) + "\n")
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                rc = mod.check(path, strict=strict)
        except SystemExit as exc:                     # an unreadable line is a legitimate refusal
            return 1, "SystemExit: %s" % exc
        return rc, buf.getvalue().strip().split("\n")[-1] if buf.getvalue().strip() else ""
    finally:
        os.unlink(path)


def first(records, **want):
    for r in records:
        if all(r.get(k) == v for k, v in want.items()):
            return r
    return None


def mutations(records):
    """(name, mutated records) - each one breaks exactly one rule the validator claims to enforce"""
    out = []

    dup = copy.deepcopy(records)
    dup.append(copy.deepcopy(dup[0]))
    out.append(("duplicate id", dup))

    bad_ep = copy.deepcopy(records)
    c = first(bad_ep, kind="claim")
    c["epistemic"] = "probably-true"
    out.append(("bad epistemic level", bad_ep))

    no_ev = copy.deepcopy(records)
    c = first(no_ev, kind="claim", epistemic="established")
    if c is not None:
        c["evidence"] = []
    out.append(("established claim with no evidence", no_ev))

    bad_v = copy.deepcopy(records)
    e = first(bad_v, kind="experiment")
    e["verdict"] = "looks-good"
    out.append(("bad verdict", bad_v))

    bad_kind = copy.deepcopy(records)
    bad_kind[0]["kind"] = "rumour"
    out.append(("unknown kind", bad_kind))

    missing_ev = copy.deepcopy(records)
    c = first(missing_ev, kind="claim", epistemic="established")
    if c is not None:
        c["evidence"] = [{"kind": "file", "source": "analysis/this-file-does-not-exist.py", "sha256": "0" * 64}]
    out.append(("evidence file that does not exist", missing_ev))

    changed_ev = copy.deepcopy(records)
    c = first(changed_ev, kind="claim", epistemic="established")
    if c is not None and c.get("evidence") and isinstance(c["evidence"][0], dict):
        c["evidence"][0]["sha256"] = "0" * 64
    out.append(("evidence changed since the claim was pinned", changed_ev))

    cite_sup = copy.deepcopy(records)
    sup = first(cite_sup, kind="claim", epistemic="superseded")
    if sup is not None:
        victim = first(cite_sup, kind="claim", epistemic="established")
        victim["relations"] = victim.get("relations", []) + [{"target": sup["id"], "type": "supports"}]
    out.append(("claim citing a superseded claim", cite_sup))

    malformed = copy.deepcopy(records)
    c = first(malformed, kind="claim", epistemic="established")
    if c is not None:
        c["evidence"] = ["analysis/some-file.py"]           # the old string shape: should be a clean refusal, not a crash
    out.append(("evidence entry in the old string shape", malformed))

    return out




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
    mod = load_validator()
    with open(LEDGER, encoding="utf-8") as fh:
        records = [json.loads(line) for line in fh if line.strip()]
    print("ledger: %d records" % len(records))

    rc_clean_strict, _ = run_check(mod, records, strict=True)
    rc_clean_lax, msg = run_check(mod, records, strict=False)
    print("baseline, unmutated: --strict exit %d, plain exit %d  %s" % (rc_clean_strict, rc_clean_lax, msg[:60]))
    if rc_clean_strict != 0:
        print("  the ledger itself has problems; probes below cannot be interpreted")
        return

    rows, holes = [], []
    for name, mutated in mutations(records):
        rc, last = run_check(mod, mutated, strict=True)
        caught = rc != 0
        rows.append((name, caught, last))
        print("  %-38s %s" % (name, "RED (caught)" if caught else "GREEN (MISSED)  <- hole"))
        if not caught:
            holes.append(name)

    rc_lax_dup, _ = run_check(mod, mutations(records)[0][1], strict=False)
    print("\nexit-code probe: duplicate id with plain `check` exits %d (0 means a routine run cannot fail)" % rc_lax_dup)

    # the ledger size is deliberately not recorded: a pinned artifact must not drift every time a record is added
    out = {"baseline_strict": rc_clean_strict, "baseline_plain": rc_clean_lax,
           # the validator prints the ledger size, so its text is not recorded: a pinned artifact must not drift
           "probes": [{"mutation": n, "caught": c} for n, c, l in rows],
           "holes": holes, "plain_check_on_broken_ledger": rc_lax_dup}
    write_if_changed(os.path.join(HERE, "gate_probes.json"), out)
    print("\n%d of %d probes caught; %d hole(s); wrote gate_probes.json" % (len(rows) - len(holes), len(rows), len(holes)))
    return 1 if holes else 0


if __name__ == "__main__":
    sys.exit(main())
