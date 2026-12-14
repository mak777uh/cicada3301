#!/bin/bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus || exit 1
rm -f analysis/lane_591_smoke.json analysis/lane_591_continuity_pair.json
LP_SEEDS=25 LP_WORKERS=8 LP_OUT=lane_591_continuity_pair.json \
  nohup python3 analysis/lane_591_continuity_pair.py > analysis/lane_591.log 2>&1 &
sleep 2
ps aux | grep -c "[l]ane_591_continuity_pair"
