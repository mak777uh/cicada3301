import json, re
rows = [json.loads(l) for l in open("analysis/map-ledger.jsonl", encoding="utf-8") if l.strip()]
pref = {}
for r in rows:
    m = re.match(r"(K-[A-Z]+)-(\d+)$", r["id"])
    if m:
        pref[m.group(1)] = max(pref.get(m.group(1), 0), int(m.group(2)))
print(pref)
print("exp max", max(int(re.match(r"EXP-(\d+)", r["id"]).group(1)) for r in rows if r["id"].startswith("EXP-")))
print("rows", len(rows))
er = [json.loads(l) for l in open("analysis/elephant.jsonl", encoding="utf-8") if l.strip()]
print("elephant rows", len(er), "last", er[-1]["id"])
