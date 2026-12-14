#!/bin/bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus
export LP_NO_POWER=1 LP_MAXLEN=8 LP_RESTARTS=512
LP_TIER=2 LP_OUT=lane_617_tier2_r512.json python3 analysis/lane_617_c20_tier_read.py > analysis/lane_617_tier2.log 2>&1
LP_TIER=3 LP_OUT=lane_617_tier3_r512.json python3 analysis/lane_617_c20_tier_read.py > analysis/lane_617_tier3.log 2>&1
echo ALLDONE >> analysis/lane_617_tier3.log
