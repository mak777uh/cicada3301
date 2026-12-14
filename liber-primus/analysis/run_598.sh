#!/bin/bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus || exit 1
LP_TIER=1 LP_MAXLEN=14 LP_RESTARTS=512 LP_OUT=lane_598_c20_pages.json \
  nohup python3 analysis/lane_598_c20_pages.py > analysis/lane_598.log 2>&1 &
sleep 2
ps aux | grep -c "[l]ane_598"
