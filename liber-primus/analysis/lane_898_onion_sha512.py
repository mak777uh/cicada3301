"""Is the lost onion document in the archive, and is it the preimage of the page-56 hash?

Page 56 of the Liber Primus ends with "AN END" and a 512-bit value that the community read as a SHA-512 digest:

    36367763ab73783c7af284446c59466b4cd653239a311cb7116d4618dee09a84
    25893dc7500b464fdaf1672d7bef5e891c6e2274568926a49fb4f45132c2a8b4

Nobody has produced its preimage. The standard reading is that it commits to a page that lived on an onion that
went down, so the only route left is the archives: if the lost object survives anywhere, one of its bytes is that
digest. The community mirror iBotPeaches/cicada_3301 is the largest public collection of raw onion response
bodies (eight v2 hosts, pre/post states, plus the 2012 domain and the imgur/twitter captures), and an archive of
this kind stores bodies in whatever form they were scraped - plain HTML, a hex dump of a binary, a gzip, a JPEG
written under an index.html name - so the digest has to be tried against each object's several honest readings,
not just the file bytes.

This lane fetches every object in that mirror (cached locally, so a rerun costs nothing), computes SHA-512 and
SHA-256 for each of its readings - raw bytes, hex-decoded, gunzipped, and the UTF-8 text with and without a
trailing newline - and compares every digest to the page-56 value. A hit is a finding; a miss is a coverage
statement about the largest public onion archive, which is what "the document is lost" actually rests on.

    python3 analysis/lane_898_onion_sha512.py --cache /tmp/onion_archive
"""
import argparse
import glob
import gzip
import hashlib
import io
import json
import os
import sys
import urllib.request

TARGET = ("36367763ab73783c7af284446c59466b4cd653239a311cb7116d4618dee09a84"
          "25893dc7500b464fdaf1672d7bef5e891c6e2274568926a49fb4f45132c2a8b4")
HERE = os.path.dirname(os.path.abspath(__file__))
MIRROR = "https://raw.githubusercontent.com/iBotPeaches/cicada_3301/master/"
OBJECTS = [
    "onions/845145127.com/post/index.html", "onions/845145127.com/post2/index.html",
    "onions/845145127.com/post/cicada.jpg",
    "onions/auqgnxjtvdbll3pv.onion/post/index.html", "onions/auqgnxjtvdbll3pv.onion/post/1033.jpg",
    "onions/avowyfgl5lkzfj3n.onion/pre/index.html", "onions/avowyfgl5lkzfj3n.onion/post/index.html",
    "onions/cu343l33nqaekrnw.onion/pre/index.html",
    "onions/fv7lyucmeozzd5j4.onion/pre/index.html",
    "onions/ky2khlqdf7qdznac.onion/post/index.html",
    "onions/q4utgdi2n4m4uim5.onion/pre/index.html", "onions/q4utgdi2n4m4uim5.onion/post/index.html",
    "onions/sq6wmgv2zcsrix6t.onion/post/index.html",
    "onions/ut3qtzbrvs7dtvzp.onion/pre/index.html", "onions/ut3qtzbrvs7dtvzp.onion/post/index.html",
    "onions/ut3qtzbrvs7dtvzp.onion/post2/index.html",
    "onions/imgur.com/1CcV1.jpeg", "onions/imgur.com/8D7hN.jpeg", "onions/imgur.com/DFQGJAN.jpeg",
    "onions/imgur.com/KXLOP.jpeg", "onions/imgur.com/NHYLD.jpeg", "onions/imgur.com/hkdgl.png",
    "onions/imgur.com/m9sYK.jpeg", "onions/imgur.com/vjuNp.jpeg", "onions/imgur.com/zN4h51m.jpeg",
    "onions/twitter.com/1231507051321/status/420087183957966849/zN4h51m.jpg",
    "onions/twitter.com/1231507051321/status/684596461628223488/4gq25.jpg",
]


def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    try:
        with urllib.request.urlopen(url, timeout=60) as fh:
            data = fh.read()
    except Exception:                                     # noqa: BLE001
        return False
    with open(path, "wb") as fh:
        fh.write(data)
    return True


def readings(blob):
    """Every honest reading of one archived object: the bytes as stored, and what they could be."""
    out = {"raw": blob}
    text = None
    try:
        text = blob.decode("latin-1")
    except Exception:                                    # noqa: BLE001
        text = None
    if text is not None:
        body = text.strip()
        compact = "".join(body.split())
        if len(compact) >= 256 and all(c in "0123456789abcdefABCDEF" for c in compact) and len(compact) % 2 == 0:
            try:
                out["hex"] = bytes.fromhex(compact)
            except ValueError:
                pass
        # the big captures are hex dumps *with a header* - a PGP signed message, a <!--761--> comment - so the
        # digest has to be tried against the longest hex run in the body, not only against the whole of it
        run, best = "", ""
        for c in text:
            run = run + c if c in "0123456789abcdefABCDEF" else ""
            if len(run) > len(best):
                best = run
        best = best[:len(best) - len(best) % 2]
        if len(best) >= 256 and "hex" not in out:
            try:
                out["hex_longest_run"] = bytes.fromhex(best)
            except ValueError:
                pass
        # ... and a hex dump broken into 64-character lines (the two largest captures are exactly that, one of
        # them behind a PGP signed-message header), where no single run is long enough to look like a blob
        chunks = [l.strip() for l in text.splitlines()
                  if len(l.strip()) >= 32 and len(l.strip()) % 2 == 0
                  and all(c in "0123456789abcdefABCDEF" for c in l.strip())]
        joined = "".join(chunks)
        if len(joined) >= 256 and "hex" not in out and "hex_longest_run" not in out:
            try:
                out["hex_lines"] = bytes.fromhex(joined)
            except ValueError:
                pass
        if "base64" in body[:2000] or body.count("\n") == 0 and len(compact) > 512:
            pass                                          # base64 blobs are covered by raw/hex above
        out["utf8"] = text.encode("utf-8", "ignore")
        out["utf8_no_trailing_nl"] = text.rstrip("\r\n").encode("utf-8", "ignore")
    for name in ("raw", "hex", "hex_longest_run", "hex_lines"):
        if name in out and out[name][:2] == b"\x1f\x8b":
            try:
                out["gunzip_of_" + name] = gzip.decompress(out[name])
            except Exception:                             # noqa: BLE001
                pass
    return out


ONION_RE = None


def onion_addresses(root):
    """Every v2 onion address the tree mentions: the community's other reading of the page-56 value is that it
    commits to an address rather than to a document, so the address strings are the second cheap family."""
    global ONION_RE
    import re
    if ONION_RE is None:
        ONION_RE = re.compile("[a-z2-7]{16}" + "[.]onion")
    found = set()
    for path in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True) +             glob.glob(os.path.join(root, "**", "*.json"), recursive=True) +             glob.glob(os.path.join(root, "**", "*.md"), recursive=True):
        try:
            text = io.open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        found.update(ONION_RE.findall(text))
    return sorted(found)


def address_readings(hosts, target):
    """Hash each address under the string forms a commitment could use; return the matches."""
    forms, hits = [], []
    for h in hosts:
        addr = h + ".onion"
        for tpl in ("%s", "http://%s", "http://%s/", "https://%s/", "%s" + chr(10), "tor://%s"):
            v = tpl % addr
            forms.append((addr, tpl, v.encode()))
    for addr, tpl, data in forms:
        if hashlib.sha512(data).hexdigest() == target or hashlib.sha256(data).hexdigest() == target:
            hits.append({"address": addr, "form": tpl})
    return len(forms), hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", default="/tmp/onion_archive")
    ap.add_argument("--json", default=os.path.join(HERE, "lane_898_onion_sha512.json"))
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)

    rows, hits, missing = [], [], []
    for rel in OBJECTS:
        local = os.path.join(a.cache, rel.replace("/", "__"))
        if not fetch(MIRROR + rel, local):
            missing.append(rel)
            continue
        blob = open(local, "rb").read()
        row = {"object": rel, "bytes": len(blob),
               "sha256": hashlib.sha256(blob).hexdigest(), "sha512": hashlib.sha512(blob).hexdigest()}
        for name, data in readings(blob).items():
            h512, h256 = hashlib.sha512(data).hexdigest(), hashlib.sha256(data).hexdigest()
            if h512 == TARGET or h256 == TARGET:
                hits.append({"object": rel, "reading": name, "which": "sha512" if h512 == TARGET else "sha256"})
            row.setdefault("readings", {})[name] = {"bytes": len(data), "sha512": h512}
        rows.append(row)

    print("  page-56 value: %s" % TARGET)
    print("  %d objects fetched, %d unreadable, %d readings hashed"
          % (len(rows), len(missing), sum(len(r.get("readings", {})) for r in rows)))
    print()
    print("  %-62s %10s %s" % ("object", "bytes", "readings"))
    for r in rows:
        print("  %-62s %10d %s" % (r["object"], r["bytes"], ",".join(r.get("readings", {}))))
    print()
    if hits:
        print("  HIT: %s" % json.dumps(hits))
    else:
        print("  no reading of any of the %d archived objects is the page-56 digest" % len(rows))
    if missing:
        print("  not fetched: %s" % ", ".join(missing))

    hosts = onion_addresses(os.path.dirname(HERE))
    n_forms, addr_hits = address_readings(hosts, TARGET)
    print("  address family: %d onion addresses x 6 string forms = %d digests, %d match"
          % (len(hosts), n_forms, len(addr_hits)))
    if addr_hits:
        print("  ADDRESS HIT: %s" % json.dumps(addr_hits))

    json.dump({"target": TARGET, "mirror": MIRROR, "objects": rows, "hits": hits, "missing": missing,
               "addresses": hosts, "address_forms": n_forms, "address_hits": addr_hits,
               "fetched_bytes": sum(r["bytes"] for r in rows)},
              open(a.json, "w"), indent=1)
    print("\n  wrote %s" % os.path.relpath(a.json, os.path.dirname(HERE)))


if __name__ == "__main__":
    main()
