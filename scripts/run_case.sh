#!/bin/bash
set -euo pipefail
D=${1:?case dir}; cd "$D"
for t in [0-9]*; do case "$t" in 0|0.*) continue;; esac; [ -d "$t" ] && rm -rf "$t"; done
rm -rf postProcessing
blockMesh > log.blockMesh 2>&1
[ -f system/setExprFieldsDict ] && setExprFields > log.set 2>&1
if ! solidDisplacementFoam > log.run 2>&1; then echo "SOLVER FAILED: $D"; tail -25 log.run; exit 1; fi
grep -q "^End" log.run || { echo "NO End: $D"; exit 1; }
grep -o "Max sigmaEq = .*" log.run | tail -1
echo "OK $D"