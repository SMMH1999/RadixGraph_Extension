#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1
base=f6ab2a2591313748b8925ff5a5cb65f546847af2
mkdir -p build/v2
if ! git cat-file -e "$base^{commit}" 2>/dev/null; then
    git fetch --depth=1 https://github.com/SMMH1999/RadixGraph_Extension.git "$base"
fi
git archive "$base" src | tar -x -C build/v2
for path in build/v2/src src; do
    flags=()
    name=original
    if [[ $path == src ]]; then flags=(-DRG_REPEAT_EXPERIMENT); name=modified; fi
    g++ -std=c++20 -O3 -DNDEBUG -fopenmp -pthread "${flags[@]}" -I"$path" benchmarks/v2/main.cpp \
        "$path"/{radixgraph,sort,utils,vertex_array}.cpp -ltbb -o build/v2/$name
done
python3 benchmarks/v2/run.py
