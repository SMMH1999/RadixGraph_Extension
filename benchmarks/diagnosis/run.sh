#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1
cmake -S . -B build/light -DCMAKE_BUILD_TYPE=Release -DRG_REPEAT_EXPERIMENT=ON
cmake --build build/light --target repeat_light --parallel 2
python3 lookup.py Diagnosis
python3 benchmarks/diagnosis/run.py build/light/repeat_light "build/light/results-$(date +%Y%m%d-%H%M%S)"
