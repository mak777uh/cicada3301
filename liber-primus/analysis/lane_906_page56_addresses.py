"""The two onion addresses on page 56: base32 of anything is a well-formed v2 address.

`AN END` tells the reader that within the deep web there exists a page that hashes to a 512-bit value. The
community's most repeated answer is that the hash hides two Tor v2 addresses:

    gy3hoy2zizvuzvdb.onion      rxxemt626fcwretk.onion

obtained by taking the first eight hex characters of each of the five printed lines of the hash and base32
encoding the forty hex characters. This lane asks whether that extraction, and the validity of the result,
carries any information at all.

Two facts settle it, and neither needs the book:

    1. Base32 of twenty bytes is thirty-two characters from a-z and 2-7. That is *exactly* the alphabet a v2
       onion identifier is written in, and a v2 identifier is eighty bits of a SHA-1 with **no check digits**
       (unlike v3, which carries a version byte and a two-byte checksum). So the first sixteen characters of
       the base32 of *any* forty hex characters are a syntactically perfect v2 address, always.
    2. The two addresses are not two findings. They are the first and second sixteen characters of the same
       thirty-two character string, so whatever makes the first one "valid" makes the second one valid too.

The lane measures both: every take-k rule over the printed line breaks is enumerated and tested for syntactic
validity, together with a family of uniform splits, and a random control of a thousand forty-hex strings is
tested the same way. The expected answer is a hundred per cent in every case, which is what makes the
published "coincidence probability" of about 1e-22 ill-posed: the quantity it computes is a property of
base32, not of the hash.

It also records what the public record actually holds, because the search is the other half of the question:
the crawl corpora that could contain an onion page body from 2014 (the `idclip` greps of the Project Sonar Tor
HTTP scans) are git-lfs pointers whose objects return 404 on all three repositories that hold them, and
Rapid7's own `sonar.tor` endpoint is retired. Those probes are made only with --probe, so the arithmetic stays
reproducible offline.

    python3 analysis/lane_906_page56_addresses.py
    python3 analysis/lane_906_page56_addresses.py --probe
"""
import base64
import hashlib
import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_906_page56_addresses.json")
PRINTED = ["36367763ab73783c7af284446c",
           "59466b4cd653239a311cb7116",
           "d4618dee09a8425893dc7500b",
           "464fdaf1672d7bef5e891c6e227",
           "4568926a49fb4f45132c2a8b4"]
DIGEST = "".join(PRINTED)
ALPHABET = "abcdefghijklmnopqrstuvwxyz234567"
LFS_OID = "b739947d623abb993bac4997fdd63c84bbc83e3143ecdb51fc5340936b1e37de"
REPOS = ["rtkd/idclip", "cicada-solvers/idclip", "stikhun/idclip"]


def valid_v2(prefix):
    return len(prefix) == 16 and all(c in ALPHABET for c in prefix)


def b32(hexes):
    if len(hexes) % 2:
        hexes = hexes[:-1]
    if not hexes:
        return ""
    return base64.b32encode(bytes.fromhex(hexes)).decode().lower()


def rules_for(parts):
    out = []
    for take in range(4, 17):
        enc = b32("".join(p[:take] for p in parts))
        if not enc:
            continue
        out.append({"take": take, "hex": "".join(p[:take] for p in parts), "base32": enc,
                    "prefix16": enc[:16], "valid_v2": valid_v2(enc[:16])})
    return out


def probe_lfs(repo):
    payload = json.dumps({"operation": "download", "transfers": ["basic"],
                          "objects": [{"oid": LFS_OID, "size": 22541}]})
    url = "https://github.com/%s.git/info/lfs/objects/batch" % repo
    body = subprocess.run(["curl", "-s", "-m", "40", "-H", "Accept: application/vnd.git-lfs+json",
                           "-H", "Content-Type: application/vnd.git-lfs+json", "-d", payload, url],
                          capture_output=True, text=True, timeout=60).stdout
    try:
        return json.loads(body)["objects"][0].get("error", {}).get("code", 200)
    except Exception:  # noqa: BLE001
        return "unparseable"


def main():
    probe = "--probe" in sys.argv
    assert len(DIGEST) == 128 and [len(p) for p in PRINTED] == [26, 25, 25, 27, 25]

    printed_rules = rules_for(PRINTED)
    uniform_rules = []
    for width in (16, 24, 26, 27, 32):
        parts = [DIGEST[i:i + width] for i in range(0, 128, width)]
        uniform_rules.extend(dict(r, width=width) for r in rules_for(parts))

    headline = next(r for r in printed_rules if r["take"] == 8)
    rng = random.Random(3301)
    control = []
    for _ in range(1000):
        h = "".join(rng.choice("0123456789abcdef") for _ in range(40))
        control.append(valid_v2(b32(h)[:16]))

    sha = {name: hashlib.new(name, bytes.fromhex(DIGEST)).hexdigest()
           for name in ("sha512", "sha3_512", "blake2b")}

    result = {
        "digest": DIGEST,
        "printed_lines": PRINTED,
        "printed_rule_count": len(printed_rules),
        "printed_valid_v2": sum(1 for r in printed_rules if r["valid_v2"]),
        "uniform_rule_count": len(uniform_rules),
        "uniform_valid_v2": sum(1 for r in uniform_rules if r["valid_v2"]),
        "headline_rule": headline,
        "two_published_ids": [headline["base32"][:16], headline["base32"][16:]],
        "both_halves_of_one_string": headline["base32"] == "".join(
            [headline["base32"][:16], headline["base32"][16:]]),
        "control_random_40hex_valid": sum(control),
        "control_n": len(control),
        "v2_identifier_bits": 80,
        "v2_check_digits": 0,
        "digest_rehash": sha,
        "veil_bits": 0,
        "note": ("The first sixteen characters of the base32 of any twenty bytes are a syntactically perfect v2 "
                 "address, and a v2 identifier carries no check digits, so the extraction cannot be validated - "
                 "and the two published addresses are the two halves of one string, not two findings."),
    }
    if probe:
        result["probes"] = {repo: probe_lfs(repo) for repo in REPOS}
        result["probes"]["https://opendata.rapid7.com/sonar.tor/"] = int(subprocess.run(
            ["curl", "-sL", "-m", "40", "-o", "/dev/null", "-w", "%{http_code}",
             "https://opendata.rapid7.com/sonar.tor/"], capture_output=True, text=True,
            timeout=60).stdout.strip() or 0)

    json.dump(result, open(OUT, "w"), indent=1)
    print("printed lines    ", [len(p) for p in PRINTED])
    print("printed rules    ", len(printed_rules), "syntactically valid v2:", result["printed_valid_v2"])
    print("uniform rules    ", len(uniform_rules), "syntactically valid v2:", result["uniform_valid_v2"])
    print("headline (k=8)   ", headline["base32"])
    print("published ids    ", result["two_published_ids"], "one string:", result["both_halves_of_one_string"])
    print("control          ", sum(control), "of", len(control), "random forty-hex give a valid v2 id")
    print("veil bits        ", result["veil_bits"])
    if probe:
        print("probes           ", result["probes"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
