#!/bin/bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus || exit 1
rm -f analysis/lane_589_cont_a.json analysis/lane_589_cont_b.json
LP_LENGTHS=2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20 LP_RESTARTS=128 \
  LP_OUT=lane_589_cont_a.json nohup python3 analysis/lane_589_continuous_periodic.py > analysis/lane_589_a.log 2>&1 &
LP_LENGTHS=21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40 LP_RESTARTS=128 \
  LP_OUT=lane_589_cont_b.json nohup python3 analysis/lane_589_continuous_periodic.py > analysis/lane_589_b.log 2>&1 &
sleep 2
ps aux | grep -c "[l]ane_589_continuous_periodic"
