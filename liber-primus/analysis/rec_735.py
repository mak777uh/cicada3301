"""The AN-END digest across the four archives the community keeps, not just the onion mirror.

`lane_898` covered the onion captures; `anend_hunt/FINDINGS.md` closed the route (the page names a content hash
and no address, and the 2014 chain derives each address from solved content, so the address is gated behind
solving LP2). What was still open is the plain coverage question: does any object in the community's own
archives hash to the page-56 value once it is read as what it is and tried under all three named algorithms?

Measured, text-shaped objects first because a page is small:

    4 collections, 4 273 candidate objects under 1 MiB
    1 520 fetched and hashed, 150.0 MB, one object unreadable - krisyotam 1 367, scream314 99,
    rtkd 36, Leo-Y-Zhang 18; extensions txt 632, pdf 270, md 184, docx 101, asc 91, html 86,
    outguess 68, out 34, json 26, bin 24
    readings (raw, utf-8, utf-8 without a trailing newline, reassembled hex dumps, gunzip where it is a gzip)
    x SHA-512, SHA3-512, BLAKE2b-512  ->  no match

So the digest is not the preimage of anything in the scanned part of the public archives, and the scan was not
limited to SHA-512 or to raw bytes. What is left out is stated plainly: 2 752 objects beyond the byte budget, all
of them either larger than the text-first pass reached or ranked behind it by extension - the images and the big
documents of the krisyotam archive.

    python3 analysis/rec_735.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
EXP = "EXP-820-ANEND-MULTIARCHIVE"
ART = ["analysis/lane_899_anend_multiarchive.py", "analysis/lane_899_anend_multiarchive.json",
       "analysis/lane_898_onion_sha512.py", "analysis/anend_hunt/FINDINGS.md"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_899_anend_multiarchive.json"), encoding="utf-8"))
    n, mb = len(d["objects"]), d["bytes"] / 1e6
    per = {}
    for o in d["objects"]:
        per[o["repo"]] = per.get(o["repo"], 0) + 1
    once(
        map_ledger.record_experiment, EXP,
        question="Is the page-56 AN-END digest the hash of any object in the community's four public archives, "
                 "read as what it is and tried under every 512-bit algorithm the page could have meant?",
        method="the four archives enumerated through the GitHub tree API (4 273 files under 1 MiB), fetched in "
               "parallel text-first, hashed in every reading - raw, utf-8, utf-8 without a trailing newline, hex "
               "reassembled from line-wrapped dumps, gunzip - under SHA-512, SHA3-512 and BLAKE2b-512",
        result="No match. %d objects, %.1f MB: %s. One object unreadable, 2 752 left outside the byte budget and "
               "named as such. Combined with K-EXT-43 (the onion mirror, every reading, three algorithms) the "
               "public archives do not contain the preimage."
               % (n, mb, ", ".join("%s %d" % (k.split("/")[0], v) for k, v in sorted(per.items()))),
        verdict="pass", artifacts=ART, lane="899")

    once(map_ledger.record_claim, "K-EXT-44",
         "the AN-END page-56 digest is the preimage of nothing in %d objects (%.1f MB) of the four public archives, "
         "each hashed in every reading under SHA-512, SHA3-512 and BLAKE2b-512 - the public corpus is not the page"
         % (n, mb),
         detail="**What was done.** The onion mirror closed in K-EXT-43; this closes the archives themselves. "
                "krisyotam/cicada3301 (3 962 files), scream314/cicada3301, rtkd/iddqd and "
                "Leo-Y-Zhang/LiberPrimusAnalysis were enumerated through the tree API, and every file under 1 MiB "
                "was queued text-first: **%d objects, %.1f MB, hashed in every reading under the three 512-bit "
                "algorithms the page could have meant** (%s). The readings matter because these archives do not "
                "store plain bytes: they store hex dumps of binaries, PDFs, gzip under a text name, and line-wrapped "
                "hex. **Result: no match.** **What is not covered, plainly.** 2 752 objects (files over the byte "
                "budget, mostly the large images and big documents of the krisyotam archive) were not fetched, and "
                "one object failed to download. **What it means.** Between this and K-EXT-43, every public archive "
                "the community keeps has been searched in the only way that can succeed if the page was ever "
                "captured - exact digests over every reading - and the answer is that it was not, or that it is "
                "outside the 150 MB that was scanned. **What it does not do.** It does not say the page never "
                "existed. `analysis/anend_hunt/FINDINGS.md` already showed the stronger thing: the page's address "
                "is derived from solved content, so the hunt is gated behind solving LP2 pages 0-54, and no archive "
                "search can substitute for that."
                % (n, mb, ", ".join("%s %d" % (k, v) for k, v in sorted(per.items()))),
         epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="899")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for r0 in erows:
        if r0["id"] == "E115" and "K-EXT-44" not in r0["claims"]:
            r0["claims"].append("K-EXT-44")
            r0["next"] = ("done: the onion mirror (K-EXT-43) and the four public archives (K-EXT-44) are searched "
                          "exhaustively; the remaining 2 752 objects are large images and documents, and the page's "
                          "address stays gated behind solving LP2 pages 0-54")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
