"""The AN-END digest against every public archive, not just the onion mirror.

`lane_898` closed the onion mirror under every reading and every named algorithm. The other public collections -
the four the community actually keeps - were never scanned this way, and the page-56 message names no algorithm,
so the only honest shape of the search is: every small object of every collection, in every reading, under
SHA-512, SHA3-512 and BLAKE2b-512.

Collections: krisyotam/cicada3301 (3 962 files, the largest archive), scream314/cicada3301, rtkd/iddqd (the
canonical transcript and images), Leo-Y-Zhang/LiberPrimusAnalysis. Bounded on purpose: text-shaped objects first,
then images and documents, with a byte cap, because the preimage is a *page* and a page is small.

    python3 analysis/lane_899_anend_multiarchive.py --cache /tmp/anend_multi --budget-mb 120
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import urllib.parse
import urllib.request

TARGET = ("36367763ab73783c7af284446c59466b4cd653239a311cb7116d4618dee09a84"
          "25893dc7500b464fdaf1672d7bef5e891c6e2274568926a49fb4f45132c2a8b4")
HERE = os.path.dirname(os.path.abspath(__file__))
REPOS = [("krisyotam/cicada3301", "main"), ("scream314/cicada3301", "master"),
         ("rtkd/iddqd", "master"), ("Leo-Y-Zhang/LiberPrimusAnalysis", "main")]
ORDER = ["txt", "md", "html", "htm", "asc", "json", "csv", "xml", "outguess", "out", "bin", "sgf",
         "pdf", "docx", "py", "log", "sh", "yml", "yaml", "png", "jpg", "jpeg", "gif", "bmp", "svg"]
MAX_FILE = 1 << 20


def tree(repo, ref, cache):
    path = os.path.join(cache, repo.replace("/", "__") + ".tree.json")
    if os.path.exists(path):
        return json.load(open(path))
    url = "https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (repo, ref)
    data = json.load(urllib.request.urlopen(url, timeout=90))
    json.dump(data, open(path, "w"))
    return data


def fetch(url, path, cap):
    if os.path.exists(path):
        return True
    try:
        with urllib.request.urlopen(url, timeout=60) as fh:
            blob = fh.read(cap + 1)
    except Exception:                                        # noqa: BLE001
        return False
    if len(blob) > cap:
        return False
    with open(path, "wb") as fh:
        fh.write(blob)
    return True


def readings(blob):
    out = {"raw": blob}
    text = None
    try:
        text = blob.decode("latin-1")
    except Exception:                                        # noqa: BLE001
        text = None
    if text is not None:
        out["utf8"] = text.encode("utf-8", "ignore")
        out["utf8_no_trailing_nl"] = text.rstrip("\r\n").encode("utf-8", "ignore")
        chunks = [l.strip() for l in text.splitlines()
                  if len(l.strip()) >= 32 and len(l.strip()) % 2 == 0
                  and all(c in "0123456789abcdefABCDEF" for c in l.strip())]
        joined = "".join(chunks)
        if len(joined) >= 256:
            try:
                out["hex_lines"] = bytes.fromhex(joined)
            except ValueError:
                pass
    for name in ("raw", "hex_lines"):
        if name in out and out[name][:2] == b"\x1f\x8b":
            try:
                out["gunzip_of_" + name] = gzip.decompress(out[name])
            except Exception:                                # noqa: BLE001
                pass
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", default="/tmp/anend_multi")
    ap.add_argument("--budget-mb", type=float, default=120.0)
    ap.add_argument("--json", default=os.path.join(HERE, "lane_899_anend_multiarchive.json"))
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)

    queue = []
    for repo, ref in REPOS:
        try:
            data = tree(repo, ref, a.cache)
        except Exception as exc:                             # noqa: BLE001
            print("  ! tree %s: %s" % (repo, exc))
            continue
        files = [x for x in data.get("tree", []) if x.get("type") == "blob" and 0 < (x.get("size") or 0) <= MAX_FILE]
        for x in files:
            ext = x["path"].rsplit(".", 1)[-1].lower() if "." in x["path"].rsplit("/", 1)[-1] else "(none)"
            rank = ORDER.index(ext) if ext in ORDER else len(ORDER)
            queue.append((rank, repo, ref, x["path"], x.get("size") or 0))
    queue.sort()
    print("  %d candidate objects under 1 MiB across %d collections" % (len(queue), len(REPOS)))

    budget = a.budget_mb * 1e6
    spent, done, hits, missing = 0.0, [], [], []

    # the network is latency-bound, not bandwidth-bound: fetch in parallel, hash in one pass afterwards
    selected, skipped = [], 0
    for item in queue:
        size = item[4]
        if spent + size > budget:
            skipped += 1
            continue
        spent += size
        selected.append(item)
    spent = 0.0

    def _one(item):
        rank, repo, ref, path, size = item
        local = os.path.join(a.cache, repo.replace("/", "__") + "__" + path.replace("/", "__"))
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (repo, ref, urllib.parse.quote(path))
        return item, local, fetch(url, local, MAX_FILE)

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=8) as pool:
        fetched = list(pool.map(_one, selected))
    print("  fetched %d of %d selected objects (%d left out by the byte budget)"
          % (sum(1 for _i, _l, ok in fetched if ok), len(selected), skipped), flush=True)

    for item, local, ok in fetched:
        rank, repo, ref, path, size = item
        if not ok:
            missing.append("%s:%s" % (repo, path))
            continue
        blob = open(local, "rb").read()
        spent += len(blob)
        row = {"repo": repo, "path": path, "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
        for name, data in readings(blob).items():
            for alg, fn in (("sha512", hashlib.sha512), ("sha3_512", hashlib.sha3_512),
                            ("blake2b512", lambda b: hashlib.blake2b(b, digest_size=64))):
                if fn(data).hexdigest() == TARGET:
                    hits.append({"repo": repo, "path": path, "reading": name, "algorithm": alg})
        done.append(row)
        if len(done) % 500 == 0:
            print("    %d objects hashed, %.0f MB" % (len(done), spent / 1e6), flush=True)

    print()
    print("  scanned %d objects, %.1f MB from %d collections" % (len(done), spent / 1e6, len(REPOS)))
    print("  readings x 3 algorithms per object; %d unreadable" % len(missing))
    if hits:
        print("  HIT: %s" % json.dumps(hits))
    else:
        print("  no reading of any scanned object is the page-56 digest")
    json.dump({"target": TARGET, "budget_mb": a.budget_mb, "objects": done, "hits": hits,
               "missing_count": len(missing), "missing_sample": missing[:20], "bytes": spent,
               "repos": [r for r, _ in REPOS]}, open(a.json, "w"), indent=1)
    print("  wrote %s" % os.path.relpath(a.json, os.path.dirname(HERE)))


if __name__ == "__main__":
    main()
