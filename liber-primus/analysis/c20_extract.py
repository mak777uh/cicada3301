"""Extract the C20 tier files and commitments from the connector's saved payload into analysis/c20/."""
import json
import os

SRC = "/mnt/c/Users/Admin/.vibe/logs/session/unified/29f6cdb4-d395-47cf-48c8-f176da408dec/tool-results/run_typescript-chatcmpl-tool-bd4756520b0f899c-83fe70409c6144d7.json"
DST = "/mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus/analysis/c20"

d = json.load(open(SRC))
os.makedirs(DST, exist_ok=True)
written = []
for entry in d["structured_content"]:
    path = entry["path"]
    texts = []
    for item in entry["payload"]["result"]["content"]:
        if item.get("type") == "resource" and item.get("resource", {}).get("text"):
            texts.append(item["resource"]["text"])
    if not texts:
        continue
    name = os.path.basename(path)
    out = os.path.join(DST, name)
    with open(out, "w") as fh:
        fh.write(texts[0])
    written.append((name, len(texts[0])))
print(written)
