"""The elephant, as a machine: one file that says what we know, what is void, and what to do next - and refuses to be stale.

The audit (`docs/ELEPHANT-AUDIT-2026-12-16.md`) exists because the project's knowledge was spread over a ledger, a closure map, an
elephant map of 58 rows and several megabytes of claim prose, and reading it needed a human. This turns that reading into an
artifact with an `--check` mode, so the picture cannot quietly drift: the corpus invariants are recomputed from the transcription
on every run, the voids are named rather than implied, and the next move is computed from the plan rather than remembered.

    python3 analysis/elephant_view.py            # write analysis/elephant-view.json
    python3 analysis/elephant_view.py --check    # regenerate and fail if the file on disk differs

`analysis/elephant_gate.py` then checks the view against the ledger, and `analysis/next_step.py` reads it to say what to do next.
Together they are the map the project looks at every cycle, in code.

What the view contains, and why each part is machine-readable rather than prose:

  corpus   recomputed invariants of the canonical text, so a contaminated or truncated transcription is visible as a number that
           changed rather than as an argument in a document;
  law      the one model that reproduces the corpus's statistics, with its parameter and its independent check;
  voids    the claims that cannot be cited as exclusions any more, with the reason: superseded by the audit, or resting on the
           doublet statistic, or measured through the loader that read solved plaintext;
  rows     the elephant map's rows by kind of argument, so a sweep of one kind cannot be mistaken for another;
  plan     the ranked moves with their measured hours, so "what next" is a computation.
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "elephant-view.json")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
ROWS = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
AUDIT = os.path.join(os.path.dirname(HERE), "docs", "ELEPHANT-AUDIT-2026-12-16.md")
N = 29
CANON_RUNES = 12956
CANON_DOUBLETS = 86
S_FIT_LEDGER = 0.807
S_FIT_TOL = 0.038

# The claims the audit of 2026-12-16 made uncitable, with the reason each one lost its standing. Kept here as data rather than in
# a document because the gate checks that every id still exists and that its status still agrees with the reason given.
VOIDS = [
    {"id": "K-INST-371", "reason": "loader", "note": "screened the stream that begins with 834 runes of solved plaintext"},
    {"class": "doublet-rate keystream exclusions", "reason": "filter",
     "note": "the doublet rate belongs to the encoder's filter (K-STAT-51), so it excludes only the unfiltered form of a family"},
]


def ledger():
    rows = [json.loads(l) for l in io.open(LEDGER, encoding="utf-8") if l.strip()]
    return rows


def corpus_invariants():
    import corpus_canonical as cc
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    counts = np.bincount(a, minlength=N).astype(np.float64)
    doublets = int((a[1:] == a[:-1]).sum())
    pairs = n - 1
    rate = doublets / pairs
    ioc = float((counts * (counts - 1)).sum() / (n * (n - 1)))
    ent = float(-((counts / n)[counts > 0] * np.log2((counts / n)[counts > 0])).sum())
    lag2_64 = [float((a[:-k] == a[k:]).mean()) for k in range(2, 65)]
    s_fit = (1 - N * rate) / (1 - rate)
    grams2 = len({(int(a[i]), int(a[i + 1])) for i in range(n - 1)})
    return {"runes": n, "pages": len(pages), "alphabet_used": int((counts > 0).sum()),
            "doublets": doublets, "pairs": pairs, "doublet_rate": round(rate, 6),
            "uniform_rate": round(1 / N, 6), "deficit_factor": round((1 / N) / rate, 3),
            "ioc_x_29": round(29 * ioc, 5), "entropy_bits": round(ent, 4), "max_entropy": round(float(np.log2(N)), 4),
            "lag2_to_64_mean": round(float(np.mean(lag2_64)), 5),
            "lag2_to_64_range": [round(float(np.min(lag2_64)), 5), round(float(np.max(lag2_64)), 5)],
            "runs_of_three": int(sum(1 for i in range(n - 2) if a[i] == a[i + 1] == a[i + 2])),
            "distinct_2grams": grams2, "possible_2grams": N * N,
            "filter_strength": round(s_fit, 4),
            "filter_strength_ledger": [S_FIT_LEDGER, S_FIT_TOL]}


def rows_by_argument():
    out = {}
    rws = [json.loads(l) for l in io.open(ROWS, encoding="utf-8") if l.strip()]
    for r in rws:
        out[r.get("argument", "unknown")] = out.get(r.get("argument", "unknown"), 0) + 1
    return out, rws


def plan_rows():
    return [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]


def score(item):
    hours = item.get("hours")
    if not hours:
        return None
    return round(item.get("weight", 0) / hours, 2)


def build():
    cl = ledger()
    claims = [c for c in cl if c.get("kind") == "claim"]
    by_ep = {}
    for c in claims:
        by_ep[c.get("epistemic")] = by_ep.get(c.get("epistemic"), 0) + 1
    superseded = sorted(c["id"] for c in claims if c.get("epistemic") == "superseded")
    doublet_based = sorted(c["id"] for c in claims
                           if c.get("epistemic") in ("bounded", "established", "open")
                           and "doublet" in (c.get("text", "") + " " + c.get("detail", "")).lower())
    rows_by_arg, rws = rows_by_argument()

    plan = plan_rows()
    ranked = sorted([(score(p), p) for p in plan if score(p) is not None], key=lambda t: -t[0])
    top = [{"id": p["id"], "score": s, "hours": p.get("hours"), "probe_status": p.get("probe_status"),
            "hours_basis": (p.get("hours_basis") or "")[:220]} for s, p in ranked[:5]]

    corpus = corpus_invariants()
    view = {
        "generated_by": "analysis/elephant_view.py",
        "audit": os.path.relpath(AUDIT, os.path.dirname(HERE)),
        "corpus": corpus,
        "law": {
            "model": "c_i = (p_i + k_i) mod 29, and if c_i = c_(i-1) then with probability s the keystream advances and c_i is redrawn",
            "free_parameters": 1,
            "parameter": corpus["filter_strength"],
            "same_counter_other_formula": {
                "value": S_FIT_LEDGER, "tolerance": S_FIT_TOL,
                "source": "K-STAT-23 / K-STAT-41, as 1 - observed/expected doublets",
                "honesty": "NOT an independent check: this value and the parameter above are two monotone functions of the same 86 "
                           "doublets, so they agree by construction. The external audit of 2026-12-16 caught this and it is correct "
                           "(K-STAT-59)."},
            "observational_status": "a description, not an identification: a chain cipher with a zero increment of probability r and "
                                    "uniform increments otherwise reproduces every statistic of the ciphertext at r = 86/12955, so no test on "
                                    "the text selects between the readings (K-STAT-52, K-STAT-53, K-STAT-59)",
            "consequence": "on this description the doublet deficit is placed in the encoder's filter rather than in the key",
        },
        "ledger": {"records": len(cl), "claims": len(claims), "by_epistemic": by_ep,
                   "superseded": superseded, "superseded_count": len(superseded)},
        "voids": {"explicit": VOIDS, "superseded_ids": superseded,
                  "claims_resting_on_the_doublet_statistic": {"count": len(doublet_based), "ids": doublet_based[:40]}},
        "rows": {"count": len(rws), "by_argument": rows_by_arg},
        "plan": {"top": top, "items": len(plan)},
    }
    return view


def main(argv):
    view = build()
    text = json.dumps(view, indent=1) + "\n"
    if "--check" in argv:
        old = io.open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if old != text:
            print("analysis/elephant-view.json is stale: regenerate with python3 analysis/elephant_view.py")
            sys.exit(1)
        print("elephant view current: %d runes, %d doublets, filter %.4f, %d superseded, top move %s"
              % (view["corpus"]["runes"], view["corpus"]["doublets"], view["corpus"]["filter_strength"],
                 view["ledger"]["superseded_count"], view["plan"]["top"][0]["id"] if view["plan"]["top"] else "-"))
        return
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("wrote %s: %d runes, %d doublets, filter %.4f, %d superseded claims, top move %s"
          % (os.path.relpath(OUT, os.path.dirname(HERE)), view["corpus"]["runes"], view["corpus"]["doublets"],
             view["corpus"]["filter_strength"], view["ledger"]["superseded_count"],
             view["plan"]["top"][0]["id"] if view["plan"]["top"] else "-"))


if __name__ == "__main__":
    main(sys.argv[1:])
