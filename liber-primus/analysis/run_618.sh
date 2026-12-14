#!/bin/bash
# C20 tiers 1, 2, 3 one after another under identical settings, so the three texts are comparable.
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus
export LP_NO_POWER=1 LP_MAXLEN=10 LP_RESTARTS=1024
for t in 1 2 3; do
  echo "=== tier $t start $(date -u +%H:%M:%S) ==="
  LP_TIER=$t LP_OUT=lane_618_tier${t}_r1024.json python3 analysis/lane_617_c20_tier_read.py
  echo "=== tier $t done $(date -u +%H:%M:%S) exit $? ==="
done
echo ALLDONE
