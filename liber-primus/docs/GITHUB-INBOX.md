# Reading what other people write to us

The other workers on this project reply in threads we opened, and those replies carry the most useful input we get: a
maintainer confirming one finding and disputing another, a reviewer pointing at a real defect, a request for a submission
format. That relationship should not depend on anyone remembering to look, so it is a tool.

## The two pieces

`analysis/gh_inbox.py` is the reader. It asks both repositories for issue comments and pull-request comments created after a
cursor stored in `~/.cache/gh_inbox_state.json`, keeps only those addressed to us — our login mentioned, the thread opened by
us, or we already commented there — prints them, and advances the cursor. Nothing is read twice.

```
python3 analysis/gh_inbox.py            # new items, advance the cursor
python3 analysis/gh_inbox.py --peek     # new items, keep the cursor
python3 analysis/gh_inbox.py --all      # ignore the cursor, last 100 comments per repository
```

Inside WSL the Linux `gh` exists but has no credentials; the script finds the Windows binary
(`/mnt/c/Program Files/GitHub CLI/gh.exe`), which reads the same credential store. If `gh` is not where it expects, set
`GH_BIN`.

`analysis/push_and_read.sh` is the habit. It pushes `HEAD` to `master` and the audit branch, then reads the inbox, so reading
happens as part of pushing rather than as a separate intention.

```
bash analysis/push_and_read.sh              # push, then read
bash analysis/push_and_read.sh --no-push    # read only
bash analysis/push_and_read.sh --peek       # push, read without advancing
```

A twenty-minute loop runs the reader and answers: where a claim is disputed, verify it first and reply second; when the other
side is right, withdraw the claim and file the correction as `superseded` in `analysis/map-ledger.jsonl`.

## What this has already caught

`K-INST-266` exists because of it. An external reviewer disputed our claim that a 343 896-phase pass of the bash-4.2
generator covers about forty percent of its state space, on the grounds that 868 183 was a first-collision step and not a
cycle length. Re-running Brent's here settled it in the reviewer's favour: lambda 343 896 from all three seeds they named,
mu 210 014 / 499 658 / 439 365, and no proper divisor of lambda periodic over a full cycle. The claim is withdrawn; what
survives is the narrower point about seeds whose transient is long, which is a statement about seeds and not about the phase
space.

That is the pattern worth keeping: a message that contradicts us is worth more than one that agrees, because the agreeing
ones cost nothing to be right about.
