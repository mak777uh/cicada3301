#!/bin/bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus || exit 1
rm -f analysis/lane_592_smoke.json
LP_TIER=1 LP_MAXLEN=40 LP_RESTARTS=128 LP_OUT=lane_592_c20_tier1.json \
  nohup python3 analysis/lane_592_c20_tier1.py > analysis/lane_592.log 2>&1 &
sleep 2
ps aux | grep -c "[l]ane_592_c20"
