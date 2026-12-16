#!/usr/bin/env python3
"""Read what other people wrote to us on GitHub, and keep a cursor so nothing is read twice.

The other workers on this project reply in threads we opened, and those replies are often the most valuable input we get:
a maintainer answering a review point, a reviewer disputing a claim, a request for a format.  This script turns that into a
feed we can poll: for each repository it asks for issue and pull-request comments and review comments created since the last
cursor, keeps those addressed to us or posted in threads we started, prints them, and advances the cursor.

Addressed to us means: the comment mentions our login, the issue or pull request was opened by us, or we already commented in
that thread.  Comments we wrote ourselves are recorded for the cursor and never printed.

Usage:
    python3 analysis/gh_inbox.py            # read new items, advance the cursor
    python3 analysis/gh_inbox.py --peek     # read new items, leave the cursor alone
    python3 analysis/gh_inbox.py --all      # ignore the cursor, last 30 comments per repository
"""
import json
import os
import subprocess
import sys
import time

REPOS = ["Dukotah/cicada3301",                 # where the challenges and our submissions live
         "mak777uh/cicada3301-lanes",          # our own repository (the old name redirects here)
         "2retooz270703/Liber-Primus-27x27-Map-3-Rune-Nodes-Totient-Decryption"]  # claim we audited as K-EXT-38/39/40
STATE = os.path.expanduser("~/.cache/gh_inbox_state.json")
ME = "mak777uh"
# inside WSL the Linux gh exists but is unauthenticated; the Windows binary reads the same credential store
CANDIDATES = [os.environ.get("GH_BIN", ""), "gh", "/mnt/c/Program Files/GitHub CLI/gh.exe"]


def find_gh():
    for cand in CANDIDATES:
        if not cand:
            continue
        try:
            out = subprocess.run([cand, "api", "user", "--jq", ".login"],
                                 capture_output=True, text=True, timeout=60)
        except Exception:                                        # noqa: BLE001
            continue
        if out.returncode == 0 and out.stdout.strip():
            return cand
    return "gh"


GH = find_gh()


def api(path):
    last = ""
    for attempt in range(3):
        try:
            out = subprocess.run([GH, "api", path], capture_output=True, text=True, timeout=90)
        except Exception as exc:                                 # noqa: BLE001
            last = str(exc)
            time.sleep(2)
            continue
        if out.returncode == 0:
            try:
                return json.loads(out.stdout or "[]")
            except json.JSONDecodeError:
                return []
        last = (out.stderr or out.stdout).strip().splitlines()
        last = last[-1] if last else "failed"
        if "accept4" in last or "AcceptVsock" in last:
            time.sleep(2)
            continue
        break
    print("  ! %s: %s" % (path, last))
    return []


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:                                            # noqa: BLE001
        return {"cursor": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3 * 86400)),
                "seen": [], "threads": {}}


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w"), indent=1)


def thread_key(repo, kind, number):
    return "%s#%s%s" % (repo, kind, number)


def thread_owner(repo, number, cache):
    """Whether we opened this thread, so that any reply in it is addressed to us."""
    if number in cache:
        return cache[number]
    data = api("/repos/%s/issues/%s" % (repo, number))
    owner = ((data.get("user") or {}).get("login", "") if isinstance(data, dict) else "")
    cache[number] = owner == ME
    return cache[number]


def main():
    peek = "--peek" in sys.argv
    full = "--all" in sys.argv
    st = load_state()
    cursor = st["cursor"] if not full else "1970-01-01T00:00:00Z"
    seen = set(st.get("seen", []))
    threads = dict(st.get("threads", {}))
    new_cursor = cursor
    items = []

    for repo in REPOS:
        q = "?per_page=100&sort=created&direction=asc&since=" + cursor
        owners = {}
        for kind, path in (("issue", "/repos/%s/issues/comments" % repo),
                           ("review", "/repos/%s/pulls/comments" % repo)):
            for c in api(path + q):
                cid = "%s:%s" % (repo, c.get("id"))
                created = c.get("created_at", "")
                number = None
                url = c.get("html_url", "")
                if kind == "issue":
                    number = str(c.get("issue_url", "").rstrip("/").split("/")[-1])
                else:
                    number = str(c.get("pull_request_url", "").rstrip("/").split("/")[-1])
                if cid in seen:
                    continue
                seen.add(cid)
                if created > new_cursor:
                    new_cursor = created
                author = (c.get("user") or {}).get("login", "")
                body = (c.get("body") or "").strip()
                key = thread_key(repo, "issue", number)
                ours = (author == ME) or ("@" + ME in body) or threads.get(key, False) \
                    or thread_owner(repo, number, owners)
                threads[key] = threads.get(key, False) or (author == ME)
                if author == ME or not ours:
                    continue
                items.append({"repo": repo, "kind": kind, "number": number, "author": author,
                              "created": created, "url": url, "body": body})

    items.sort(key=lambda x: x["created"])
    if not items:
        print("no new messages since %s" % cursor)
    for it in items:
        print("\n=== %s %s#%s  %s  %s\n%s" % (it["kind"], it["repo"], it["number"], it["author"],
                                              it["created"], it["url"]))
        print(it["body"][:4000])
    print("\n%d new message(s); cursor %s -> %s" % (len(items), cursor, new_cursor))
    if not peek:
        st["cursor"] = new_cursor
        st["seen"] = sorted(seen)[-4000:]
        st["threads"] = {k: v for k, v in list(threads.items())[-800:]}
        save_state(st)
    return 0


if __name__ == "__main__":
    sys.exit(main())
