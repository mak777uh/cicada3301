import io

p = "/mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus/analysis/build_plan.py"
s = io.open(p, encoding="utf-8").read()

a = """def render(items):
    blocked = [r for r in items if not r.get("hours")]
    items = [r for r in items if r.get("hours")]"""
b = """def render(items):
    blocked = [r for r in items if not r.get("hours")]
    # Finished work must not keep winning a queue whose whole purpose is to say what to do next: a row with a done_note is a record, not a
    # candidate. It is listed separately so the completion is still visible.
    done = [r for r in items if r.get("done_note")]
    items = [r for r in items if r.get("hours") and not r.get("done_note")]"""
assert a in s, "anchor missing"
s = s.replace(a, b, 1)

a = """    lines += ["", "Weights: " + "; ".join("**%s** — %s" % (k, v) for k, v in sorted(WEIGHTS.items(), reverse=True)), ""]"""
b = """    lines += ["", "Weights: " + "; ".join("**%s** — %s" % (k, v) for k, v in sorted(WEIGHTS.items(), reverse=True)), ""]
    if done:
        lines += ["## Completed, kept as record", ""]
        for it in sorted(done, key=lambda r: r["id"]):
            lines.append("- `%s` — %s _%s_" % (it["id"], it.get("done_note") or "done", it["title"]))
        lines.append("")"""
assert a in s, "anchor 2 missing"
s = s.replace(a, b, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("build_plan: completed rows leave the queue and are listed as record")
