"""Numbers quoted in the prose must equal numbers recomputed from the artifacts.

Adopted from marfagenez's `doc_numbers`: a document is not allowed to say a number the tree does not produce, because the prose
is what people read and the artifacts are what was measured. Each entry here names a document, a phrase it must contain, and how
the value is recomputed - from the tier-1 plaintext, from the step-rule measurement, or from the ledger itself. A mismatch is
printed with both numbers so the reader can see which one moved.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

C20 = os.path.join(HERE, "c20")


def grouped(n):
    """1 881 - the way the prose writes it"""
    return "{:,}".format(n).replace(",", " ")


def recompute():
    """the four numbers the prose leans on, each straight from an artifact or a measurement"""
    out = {}
    out["plaintext_runes"] = len(gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"),
                                                          encoding="utf-8").read()))
    spec = json.load(open(os.path.join(C20, "tier1_spec.json")))
    out["printed_runes"] = spec["printed_runes"]
    out["interrupters"] = len(spec["decoys"])
    try:
        step = json.load(open(os.path.join(HERE, "lane_707_step_rule.json")))
        out["steps_one"] = step["steps"]["1"]
        out["steps_two"] = step["steps"]["2"]
        # the JSON field counts one past the last symbol consumed; what is consumed is plaintext + one per double step
        out["key_symbols"] = out["plaintext_runes"] + out["steps_two"]
        out["doublets_printed"] = step["doublets_printed"]
    except (FileNotFoundError, KeyError, ValueError):
        pass
    with open(os.path.join(HERE, "map-ledger.jsonl"), encoding="utf-8") as fh:
        records = [json.loads(line) for line in fh if line.strip()]
    out["ledger_records"] = len(records)
    out["ledger_claims"] = sum(1 for r in records if r.get("kind") == "claim")
    return out


def phrases(v):
    """(phrase, document) pairs the prose must contain for each recomputed number"""
    return [
        ("%s runes" % grouped(v["plaintext_runes"]), "NOT-CLAIMED.md"),
        ("%s steps of one key symbol" % grouped(v["steps_one"]), "NOT-CLAIMED.md"),
        ("%s of two" % grouped(v["steps_two"]), "NOT-CLAIMED.md"),
        ("%s key" % grouped(v["key_symbols"]), "NOT-CLAIMED.md"),
        ("%d spliced interrupters" % v["interrupters"], "NOT-CLAIMED.md"),
        ("0 of 19", "NOT-CLAIMED.md"),
        ("claims: **%d**" % v["ledger_claims"], "docs/MAP-STATE.md"),
    ]


def main():
    v = recompute()
    print("recomputed: " + ", ".join("%s=%s" % (k, v[k]) for k in sorted(v)))
    problems = []
    checked = 0
    for phrase, doc in phrases(v):
        path = os.path.join(ROOT, doc)
        if not os.path.exists(path):
            problems.append("%s: document missing" % doc)
            continue
        text = open(path, encoding="utf-8", errors="ignore").read()
        checked += 1
        if phrase not in text:
            problems.append("%s: does not contain %r" % (doc, phrase))
    for p in problems:
        print("  %s" % p)
    if problems:
        print("  %d mismatch(es) between prose and artifacts" % len(problems))
        return 1
    print("  %d documented numbers agree with the artifacts" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
