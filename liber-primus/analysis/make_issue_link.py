"""Build the ready-to-post issue: body markdown plus a pre-filled GitHub new-issue URL."""
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
md = (ROOT / "docs" / "C20-TIER1-ISSUE.md").read_text(encoding="utf-8")
title = "C20 tier 1: 15 of 19 committed blocks reproduced — the interrupter convention, not compute"
i = md.index("**Body**")
body = md[i + len("**Body**"):].strip()

LINKS = {
    "- plaintext as runes — `liber-primus/analysis/c20/tier1_read_lane631.txt`":
        "- plaintext as runes — https://github.com/mak777uh/cicada3301/blob/master/liber-primus/analysis/c20/tier1_read_lane631.txt",
    "- plaintext as transliteration — `liber-primus/analysis/c20/tier1_read_lane631_latin.txt`":
        "- plaintext as transliteration — https://github.com/mak777uh/cicada3301/blob/master/liber-primus/analysis/c20/tier1_read_lane631_latin.txt",
    "- the repair lane — `liber-primus/analysis/lane_631_wide2.py`":
        "- the repair lane — https://github.com/mak777uh/cicada3301/blob/master/liber-primus/analysis/lane_631_wide2.py",
    "- full run log and ledger entries — commit `2f95a3b` in `mak777uh/cicada3301`":
        "- full run log and ledger entries — https://github.com/mak777uh/cicada3301/commit/2f95a3b",
}
for old, new in LINKS.items():
    if old not in body:
        raise SystemExit("marker missing: %r" % old)
    body = body.replace(old, new)

url = "https://github.com/Dukotah/cicada3301/issues/new?" + urllib.parse.urlencode({"title": title, "body": body})
(ROOT / "analysis" / "C20-ISSUE-BODY.md").write_text(body + "\n", encoding="utf-8")
(ROOT / "analysis" / "C20-ISSUE-LINK.txt").write_text(url + "\n", encoding="utf-8")
print("body %d chars, url %d chars" % (len(body), len(url)))
print(body[-420:])
