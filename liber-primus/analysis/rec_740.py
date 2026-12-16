"""The two onion addresses on page 56 are one base32 string, and base32 of anything is a valid v2 address.

`AN END` says a page in the deep web hashes to a 512-bit value, and the most repeated community answer is that
the hash carries two Tor v2 addresses, `gy3hoy2zizvuzvdb.onion` and `rxxemt626fcwretk.onion`, obtained from the
first eight hex characters of each printed line. The extraction reproduces exactly, and it means nothing:

    13 of 13 take-k rules over the printed line breaks give a syntactically valid v2 identifier;
    64 of 65 uniform splits do; 1 000 of 1 000 random forty-hex strings do;
    and the two "addresses" are the two halves of one thirty-two character string.

A v2 identifier is eighty bits of a SHA-1 with no check digits, so no arithmetic can confirm or refute one: the
test has zero bits of power, which is why the circulating "coincidence probability of about 1e-22" is a
statement about the base32 alphabet, not about the book. This is recorded so the route is not walked again, and
because it changes the search's shape: the only evidence that could settle page 56 is a page *body* whose hash
matches, not an address that decodes to something readable.

The public record for those bodies was probed at the same time and is empty: the `idclip` greps of the Project
Sonar Tor HTTP scans - the only crawl of onion page bodies from 2014 and 2016 that the community ever published
- are git-lfs pointers, and the object returns 404 on all three repositories that hold them; Rapid7's own
`sonar.tor` endpoint is retired (404).

    python3 analysis/rec_740.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "3. Statistical structure of LP2 as measured"
EXP = "EXP-825-PAGE56-ADDRESSES"
CLAIM = "K-EXT-46"
ART = ["analysis/lane_906_page56_addresses.py", "analysis/lane_906_page56_addresses.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    r = json.load(io.open(os.path.join(HERE, "lane_906_page56_addresses.json"), encoding="utf-8"))
    head = r["headline_rule"]
    probes = r.get("probes", {})

    once(
        map_ledger.record_experiment, EXP,
        question="Does the page-56 hash carry two Tor v2 addresses, and does the published extraction rule test "
                 "anything?",
        method="every take-k rule over the hash's five printed line breaks and over five uniform splits, base32 "
               "encoded and tested for syntactic validity as a v2 identifier, against a control of 1 000 random "
               "forty-hex strings; and a probe of the only published corpora of onion page bodies",
        result="No test exists and there is nothing to test. All %d take-k rules over the printed lines and %d of "
               "%d uniform splits produce a syntactically valid v2 identifier, as do %d of %d random forty-hex "
               "strings, because base32 of twenty bytes is thirty-two characters of the v2 alphabet and a v2 "
               "identifier has no check digits. The two published addresses are the first and second halves of "
               "one string: %s. The corpora that could hold a page body are gone: %s."
               % (r["printed_valid_v2"], r["uniform_valid_v2"], r["uniform_rule_count"],
                  r["control_random_40hex_valid"], r["control_n"], head["base32"], probes),
        verdict="pass", artifacts=ART, lane="906")

    once(map_ledger.record_claim, CLAIM,
         "The two v2 addresses read off page 56 are the two halves of one base32 string, and every extraction of "
         "the same length gives an equally well-formed address, so the reading has zero bits of evidence and "
         "cannot be confirmed or refuted by arithmetic: what the page asks for is a page body whose hash "
         "matches, not an address that looks valid",
         detail="**The arithmetic.** The hash's five printed lines are 26, 25, 25, 27 and 25 hex characters; "
                "taking the first eight of each gives forty hex characters, and base32 of twenty bytes is "
                "thirty-two characters drawn from a-z and 2-7 - which is exactly the v2 alphabet. The result is "
                "%s, whose halves are `%s.onion` and `%s.onion`, so the second address is not a second finding. "
                "**The power of the test.** All %d take-k rules over the printed lines (k = 4 to 16) and %d of "
                "%d uniform splits yield a syntactically valid identifier, and so do %d of %d random forty-hex "
                "strings. A v2 identifier is eighty bits of a SHA-1 of the service's public key with no check "
                "digits, unlike v3, so no arithmetic distinguishes a real address from a random one: the "
                "circulating coincidence probability of about 1e-22 measures the alphabet, not the book. **What "
                "this changes.** The route is closed as an *address* question and stays open only as a *body* "
                "question - a page whose SHA-512, SHA3-512, BLAKE2b-512 or address digest equals the page-56 "
                "value - which is what K-EXT-43 and K-EXT-44 already scanned without a match. **The corpora.** "
                "The only published crawl of onion page bodies from the era is `idclip`, which greps the Project "
                "Sonar Tor HTTP scans of 2014-06-10, 2014-12-23 and 2016: its matched-page files are git-lfs "
                "pointers and the objects return 404 on rtkd/idclip, cicada-solvers/idclip and stikhun/idclip, "
                "while Rapid7's own sonar.tor endpoint is retired. Nothing found, and nothing left to fetch from "
                "that direction."
                % (head["base32"], r["two_published_ids"][0], r["two_published_ids"][1],
                   r["printed_rule_count"], r["uniform_valid_v2"], r["uniform_rule_count"],
                   r["control_random_40hex_valid"], r["control_n"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="906")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E119" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E119", "date": "2026-12-17", "lane": "906",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "syntactic validity of the base32 identifiers extracted from the page-56 hash, against a "
                         "control of random forty-hex strings, and reachability of the published corpora of onion "
                         "page bodies",
            "value": "%d of %d printed-line rules and %d of %d uniform splits valid; %d of %d random forty-hex "
                     "strings valid; two published addresses are halves of %s; lfs objects 404 and sonar.tor 404"
                     % (r["printed_valid_v2"], r["printed_rule_count"], r["uniform_valid_v2"],
                        r["uniform_rule_count"], r["control_random_40hex_valid"], r["control_n"], head["base32"]),
            "null": "uniformly random twenty-byte strings, base32 encoded - every one of them is a well-formed v2 "
                    "identifier",
            "argument": "statistics",
            "excludes": ["the page-56 hash as carrying one or two v2 addresses",
                         "any future claim that a decoded address is evidence about the lost page",
                         "the idclip corpora and Rapid7 sonar.tor as sources of onion page bodies"],
            "leaves": ["a page body whose SHA-512, SHA3-512, BLAKE2b-512 or address digest equals the value - the "
                       "only form in which the AN END route can still be settled"],
            "bears_on": ["K-EXT-43", "K-EXT-44"],
            "next": "stop decoding addresses; if the route is revisited, bring a body corpus, not an address"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("headline", head["base32"])
    print("done")


if __name__ == "__main__":
    main()
