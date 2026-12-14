#!/bin/bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus || exit 1
rm -f analysis/lane_593_filtered_plant.json
nohup python3 analysis/lane_593_filtered_plant.py > analysis/lane_593.log 2>&1 &
sleep 2
ps aux | grep -c "[l]ane_593_filtered"
