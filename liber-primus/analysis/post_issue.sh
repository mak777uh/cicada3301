#!/bin/bash
# Post the prepared C20 tier-1 issue in the user's own browser session.
# The prefilled URL carries both the title and the body, so the only browser action needed is the submit click.
set -u
URL=$(tr -d '\r\n' < "/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus/analysis/C20-ISSUE-LINK.txt")
echo "url length ${#URL}"
"/c/Users/Admin/.openclaw-autoclaw/bin/autoglm.exe" run \
  --task "Click the green button labelled Submit new issue to create the issue whose title and body are already filled in" \
  --start-url "$URL"
