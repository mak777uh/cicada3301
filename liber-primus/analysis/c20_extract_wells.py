"""Extract the Wells ch. I crib (Project Gutenberg #35) from a saved connector payload."""
import json
import pathlib

SRC = pathlib.Path(
    "/mnt/c/Users/Admin/.vibe/logs/session/unified/"
    "29f6cdb4-d395-47cf-48c8-f176da408dec/tool-results/"
    "run_typescript-chatcmpl-tool-adc8ed31254645e7-e728ac04f243f795.json"
)
OUT = pathlib.Path("analysis/c20/wells.txt")

payload = json.loads(SRC.read_text(encoding="utf-8"))
texts = [c["resource"]["text"] for c in payload["content"] if isinstance(c, dict) and c.get("resource")]
assert len(texts) == 1, len(texts)
txt = texts[0]
OUT.write_text(txt, encoding="utf-8")

start = txt.find("*** START OF THIS PROJECT GUTENBERG")
end = txt.find("*** END OF THIS PROJECT GUTENBERG")
print("chars", len(txt), "start", start, "end", end)
body = txt[start:end if end > 0 else len(txt)]
print("body chars", len(body))
i = body.find("The Time Traveller (for so it will be")
print("anchor at", i)
print(repr(body[max(0, i - 80):i + 400]))
