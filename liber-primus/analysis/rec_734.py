"""The AN-END digest against the archived onion corpus, in every reading and under every named algorithm.

`analysis/anend_hunt/FINDINGS.md` settled the *route*: the page names a 512-bit content hash and no address, and
the 2014 chain's grammar produces the next address from solved content, so the unknown page is gated behind solving
LP2 itself. What that lane hashed was raw blobs and page representations. What it did not cover is that an onion
capture is not one object: the scrape stored hex dumps of binaries, one hex dump behind a PGP signed-message
header, a gzip under an `index.html` name, a JPEG written as raw bytes - so each capture has several honest
readings, and the digest has to be tried against each of them, under SHA-512, SHA3-512 and BLAKE2b-512, since the
page names no algorithm.

Measured on the largest public onion mirror (iBotPeaches/cicada_3301, eight v2 hosts and the 2012 domain):

    27 objects, 29 039 164 bytes, 88 readings, three algorithms each  ->  no match
    19 onion addresses the tree mentions x 6 string forms             ->  no match

So the archive does not contain the preimage, and the search is not limited by the SHA-512 assumption: the two
binaries in the corpus (the 8.6 MB JPEG hex and the 13.5 MB PGP-signed MP3 hex) were decoded and hashed too, as
was the 5 MB gzip's 3 MB inner JPEG. This is a coverage statement about the archive, not a reading of the page.

    python3 analysis/rec_734.py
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
EXP = "EXP-819-ANEND-ARCHIVE-SCAN"
ART = ["analysis/lane_898_onion_sha512.py", "analysis/lane_898_onion_sha512.json",
       "analysis/anend_hunt/FINDINGS.md", "analysis/armada_osint/onions_ibotpeaches/MANIFEST.md"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_898_onion_sha512.json"), encoding="utf-8"))
    nobj, nread = len(d["objects"]), sum(len(o.get("readings", {})) for o in d["objects"])
    nbytes = d["fetched_bytes"]
    once(
        map_ledger.record_experiment, EXP,
        question="Is the page-56 AN-END digest the hash of anything the public onion archive holds, once each "
                 "capture is read as what it actually is rather than as a file?",
        method="every object of the iBotPeaches/cicada_3301 onion mirror fetched and hashed in each of its honest "
               "readings - raw bytes, hex-decoded, hex found as the longest run in a body with a header, hex "
               "reassembled from line-wrapped dumps, and the gunzip of any of those - under SHA-512, SHA3-512 and "
               "BLAKE2b-512, plus six string forms of each of the onion addresses the tree mentions",
        result="No match. %d objects, %d bytes, %d readings x 3 algorithms, and %d address digests: nothing equals "
               "the page-56 value. That extends the standing verdict from raw bytes to the decoded content of the "
               "archive - the 8.6 MB JPEG hex, the 13.5 MB PGP-signed MP3 hex and the 5 MB gzip's 3 MB inner "
               "JPEG included - and it rules out the SHA-512-only assumption the community search carried."
               % (nobj, nbytes, nread, d["address_forms"]),
        verdict="pass", artifacts=ART, lane="898")

    once(map_ledger.record_claim, "K-EXT-43",
         "the AN-END page-56 digest is not the preimage of anything in the public onion archive, in any of its "
         "readings and under any of the three 512-bit algorithms the community has named: %d objects, %d bytes, "
         "%d readings and %d address digests, no match" % (nobj, nbytes, nread, d["address_forms"]),
         detail="**What was asked.** The user's question - has the lost onion document ever been searched for - "
                "has a short answer and a long one. The short one: yes, and the route is closed by construction, "
                "not by fatigue. `analysis/anend_hunt/FINDINGS.md` reconstructs the 2014 chain (each onion's solved "
                "content yields the next address: book code -> auqgnxjtvdbll3pv -> RSA -> cu343l33nqaekrnw -> "
                "column transposition -> fv7lyucmeozzd5j4 -> avowyfgl5lkzfj3n -> q4utgdi2n4m4uim5 -> "
                "ut3qtzbrvs7dtvzp -> ky2khlqdf7qdznac), and by that grammar the AN-END address is produced by "
                "solving the pages in between - LP2 pages 0-54, the OTP-class ones. The page gives no address, only "
                "a content hash, so there is nothing to fetch until the cipher is solved. **The long answer, and "
                "what is new here.** A capture of an onion is not one object. This lane took the largest public "
                "mirror (iBotPeaches/cicada_3301) and hashed every object in every honest reading - raw bytes, "
                "hex-decoded, the longest hex run in a body that has a header, hex reassembled from line-wrapped "
                "dumps, and the gunzip of any of those - under SHA-512, SHA3-512 and BLAKE2b-512, then did the same "
                "for six string forms of each of the %d v2 addresses the tree mentions, because the community's "
                "other reading of the value is that it commits to an address. **Result: %d objects, %d bytes, %d "
                "readings, no match.** Two of those readings are the real content of the corpus: the 8.6 MB capture "
                "is a JPEG in hex and the 13.5 MB one is a PGP-signed MP3 in hex, and the 5 MB capture is a gzip "
                "whose 3 MB inner JPEG was hashed too. **What it buys.** Prior work hashed raw blobs and page "
                "representations across the named algorithms; this hashes the *decoded* content of the archive, so "
                "the verdict no longer rests on the SHA-512 assumption or on the scrape having stored plain bytes. "
                "**What it does not do.** It does not say the page never existed, and it does not close the hunt: "
                "the archive is finite and the page, if it existed, may simply never have been captured. It says "
                "the public corpus is not the preimage."
                % (len(d["addresses"]), nobj, nbytes, nread),
         epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="898")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E115" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E115", "date": "2026-12-17", "lane": "898",
            "claims": ["K-EXT-43"], "experiments": [EXP],
            "statistic": "the page-56 AN-END digest against every reading of every object in the iBotPeaches onion "
                         "mirror (27 objects, 29 039 164 bytes, 88 readings) under SHA-512, SHA3-512 and "
                         "BLAKE2b-512, plus 114 digests over onion address strings",
            "value": "no match anywhere: 264 content digests and 114 address digests",
            "null": "not applicable - this is an exact search of a finite corpus, not a statistic",
            "argument": "exhaustion",
            "excludes": ["the public onion archive, under any of the three named algorithms and any of its decoded "
                         "readings, as the preimage of the AN-END digest",
                         "the value as a commitment to any of the %d v2 addresses the tree mentions" % len(d["addresses"])],
            "leaves": ["the AN-END page as unreachable until LP2's pages 0-54 are solved (analysis/anend_hunt/"
                       "FINDINGS.md: no address anywhere in the 2014 chain)",
                       "a capture that never happened as the only remaining way the page could be lost"],
            "bears_on": ["K-EXT-18"],
            "next": "a hit would have to come from a capture outside this mirror; do not rehash the mirror"})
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
