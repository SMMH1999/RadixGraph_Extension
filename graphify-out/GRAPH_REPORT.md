# Graph Report - RadixGraph_Extension  (2026-12-23)

## Corpus Check
- 43 files · ~19,451 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 368 nodes · 669 edges · 13 communities (11 shown, 2 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 69 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `02d7255c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- RadixGraph
- SORT
- NodeID
- utils.h
- steps
- Bitmap
- SlidingQueue
- pvector
- plot_memory_log.py
- SegmentedBitmap
- optimizer.cpp
- README.md

## God Nodes (most connected - your core abstractions)
1. `RadixGraph` - 33 edges
2. `pvector` - 32 edges
3. `NodeID` - 30 edges
4. `SORT` - 23 edges
5. `Vertex` - 22 edges
6. `SlidingQueue` - 20 edges
7. `WeightedEdgeArray` - 19 edges
8. `Bitmap` - 17 edges
9. `AtomicBitmap` - 17 edges
10. `ART` - 16 edges

## Surprising Connections (you probably didn't know these)
- `APIs` --references--> `Vertex`  [INFERRED]
  README.md → src/utils.h
- `APIs` --references--> `WeightedEdge`  [INFERRED]
  README.md → src/utils.h
- `main()` --calls--> `DOBFS()`  [INFERRED]
  src/test_analytics.cpp → src/GAPBS/bfs.cc
- `main()` --calls--> `DOBFS()`  [INFERRED]
  src/test_gapbs.cpp → src/GAPBS/bfs.cc
- `DeltaStep()` --calls--> `fetch_and_add()`  [INFERRED]
  src/GAPBS/sssp.cc → src/GAPBS/platform_atomics.h

## Import Cycles
- None detected.

## Communities (13 total, 2 thin omitted)

### Community 0 - "RadixGraph"
Cohesion: 0.08
Nodes (24): main(), main(), main(), APIs, Brandes(), ScoreT, ShiloachVishkin(), PageRankPull() (+16 more)

### Community 1 - "SORT"
Cohesion: 0.06
Nodes (22): SORT::SORT(), Optimizer::OptimalFanout(), Optimizer::Prune(), prob(), SORT, cnt, depth, mtx (+14 more)

### Community 2 - "NodeID"
Cohesion: 0.06
Nodes (19): ART, cnt, mtx, tree, vertex_table, Db, from_string_view(), optional_value_view_to_vertex_ptr() (+11 more)

### Community 3 - "utils.h"
Cohesion: 0.05
Nodes (19): main(), get_proc_mem(), GlobalInfo, global_timestamp, is_mixed_workloads, SimpleVertex, next, node (+11 more)

### Community 4 - "steps"
Cohesion: 0.08
Nodes (30): runs-on, steps, strategy, c_compiler, compiler, cpp_compiler, jobs, build (+22 more)

### Community 5 - "Bitmap"
Cohesion: 0.12
Nodes (13): CountT, PBFS(), BitmapToQueue(), BUStep(), DOBFS(), InitParent(), QueueToBitmap(), TDStep() (+5 more)

### Community 6 - "SlidingQueue"
Cohesion: 0.11
Nodes (10): fetch_and_add(), QueueBuffer, in, local_queue, local_size, SlidingQueue, shared, shared_in (+2 more)

### Community 7 - "pvector"
Cohesion: 0.13
Nodes (5): pvector, end_capacity_, end_size_, growth_factor, start_

### Community 10 - "SegmentedBitmap"
Cohesion: 0.17
Nodes (5): SegmentedBitmap, current_size, segment_size, segments, size

### Community 11 - "optimizer.cpp"
Cohesion: 0.29
Nodes (8): ii, ld, ll, main(), prob(), vl, vvl, vvld

### Community 12 - "README.md"
Cohesion: 0.25
Nodes (7): Alternative vertex indexes, Compile, License, RadixGraph, Reproducing full experiments in our paper, SORT related, Test modules

## Knowledge Gaps
- **63 isolated node(s):** `start_`, `end_`, `kBitsPerWord`, `start_`, `end_size_` (+58 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 167 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `NodeID` connect `NodeID` to `RadixGraph`, `SORT`, `utils.h`, `Bitmap`?**
  _High betweenness centrality (0.183) - this node is a cross-community bridge._
- **What connects `start_`, `end_`, `kBitsPerWord` to the rest of the system?**
  _63 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `RadixGraph` be split into smaller, more focused modules?**
  _Cohesion score 0.07993966817496229 - nodes in this community are weakly interconnected._
- **Why does `Vertex` connect `NodeID` to `RadixGraph`, `SORT`, `utils.h`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Should `SORT` be split into smaller, more focused modules?**
  _Cohesion score 0.06274509803921569 - nodes in this community are weakly interconnected._
- **Why does `RadixGraph` connect `RadixGraph` to `Bitmap`, `radixgraph.h`, `SegmentedBitmap`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Should `NodeID` be split into smaller, more focused modules?**
  _Cohesion score 0.06294326241134751 - nodes in this community are weakly interconnected._