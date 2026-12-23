# RadixGraph Extension

[راهنمای فارسی](README.fa.md) · [Research roadmap](docs/research/repeat-aware.fa.md) · [C++ reference](docs/cpp-baseline.md) · [Paper-to-code map](docs/research/paper-map.md)

Can a dynamic graph store read neighbors faster by combining repeated updates to the same destination? This project studies that question using [RadixGraph](https://github.com/ForwardStar/RadixGraph), an in-memory store for weighted graphs. Its SORT index locates vertices. Each vertex holds a snapshot of its neighbors and a log of recent changes.

**Experimental branch:** [Run the CPU pilot](benchmarks/light/README.md) or inspect the [implementation](docs/research/implementation.fa.md). [First Colab results](docs/research/colab-pilot.fa.md) show a write throughput penalty. The figures below come from the earlier Python model.

## Why destination repetition matters

For a vertex with 4,096 neighbors, the model combined changes in groups of 64. Compared with the default log, the number of records examined per read changed in opposite directions.

| Update pattern | Change in records scanned |
|---|---:|
| Updates confined to 64 destinations | −31.46% |
| Updates sampled across all 4,096 destinations | +17.63% |
| Delete all edges and insert them again | 0.00% |

These are logical record counts. The [experiment notes](docs/research/snapshot-log-l2.fa.md) explain the assumptions and the costs left out of the model.

## Reproduce the model

Clone with an account that has access to this repository. Run the Python commands from the repository root with Python 3.10 or later. They use the standard library.

```sh
git clone https://github.com/SMMH1999/RadixGraph_Extension.git
cd RadixGraph_Extension
python3 research/check_baseline.py
python3 lookup.py LogCompaction
```

The check compares 24 aggregated cases against [the reference CSV](research/replay.csv). The lookup prints a bounded set of code and paper connections from the [knowledge graph](graphify-out/knowledge.json).

## Build the C++ baseline

Use Linux, CMake 3.16+, a C++20 compiler with OpenMP, and oneTBB development files. On Ubuntu, install `build-essential cmake libtbb-dev`. With those packages on the system paths, run the following from the repository root.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target RG --parallel 2
g++ -std=c++20 -O2 -fopenmp examples/single-thread.cpp -Lbuild -lRG -ltbb -o build/single
./build/single
```

The [single-thread example](examples/single-thread.cpp) checks updates, deletion and neighbor IDs with assertions. For custom installations, see the [build notes](docs/cpp-baseline.md). The [parallel](examples/parallel.cpp) and [concurrent](examples/concurrent.cpp) examples cover additional access patterns.

## Project map

| Path | Purpose |
|---|---|
| [src](src) and [examples](examples) | Baseline implementation, benchmark drivers and usage examples |
| [research](research) | Replay model, inputs and reproducibility instructions |
| [docs/research](docs/research) | Persian reports, decisions and baseline checklist |
| [articles](articles) | Six papers reviewed for the proposal |
| [Graph guide](RESEARCH.fa.md) | Search, regenerate and interpret the graph |

## Original work and license

The baseline comes from [ForwardStar/RadixGraph](https://github.com/ForwardStar/RadixGraph). See the [SIGMOD 2026 paper](https://arxiv.org/abs/2601.01444), [poster](poster_sigmod.pdf) and [authors’ experiment repository](https://github.com/NTU-Siqiang-Group/RadixGraph_Exp). The code is distributed under [Apache-2.0](LICENSE).
