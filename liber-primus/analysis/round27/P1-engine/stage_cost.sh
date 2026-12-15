#!/usr/bin/env bash
# Where the 59 microseconds of one seed actually go.
#
# The gate knows two weights: keystream 9.2%, beam+panel 90.8%. That is not actionable, because "beam and panel" is one number covering the
# dynamic-programming decode and the nine-register gather. This builds four binaries from the same source and times them on the same
# 200 000 seeds, single-threaded, so the split is a measurement rather than a guess:
#
#   full        everything                                    -> the reference rate
#   no_panel    decode only (GRIND27_STAGE_SKIP_PANEL)        -> full - no_panel = the gather's price
#   mt_only     keystream only (mt_only.c, already in tree)   -> full - mt_only  = decode's price
#
# Nothing here changes the shipping binary: the flag exists only in the diagnostic build, and the screening build is rebuilt without it
# afterwards and re-verified with --self-test.
set -euo pipefail
cd "$(dirname "$0")"
SEEDS=${1:-200000}
FLAGS="-O3 -march=native -fopenmp -std=gnu17 -ffp-contract=off"

echo "building stage-cost binaries (single-thread runs, $SEEDS seeds each)"
gcc $FLAGS -o grind27.stagefull grind27.c -lm
gcc $FLAGS -DGRIND27_STAGE_SKIP_PANEL -o grind27.stagenopanel grind27.c -lm
[ -f mt_only.c ] && gcc $FLAGS -o mt_only mt_only.c -lm || true

echo
echo "full:"
./grind27.stagefull --bench "$SEEDS" --threads 1 | grep -E '^bench'
echo "no_panel:"
./grind27.stagenopanel --bench "$SEEDS" --threads 1 | grep -E '^bench'
echo "mt_only:"
./mt_only "$SEEDS" | grep -E '^bench|seeds/s' || true

rm -f grind27.stagefull grind27.stagenopanel
