# Snapshot–log replay

[Project](../README.md) · [گزارش آزمایش](../docs/research/snapshot-log-l2.fa.md) · [Roadmap](../docs/research/repeat-aware.fa.md)

Run these commands from the repository root with Python 3.10+ and assertions enabled. No external dataset is required.

```sh
python3 research/check_baseline.py
python3 research/replay.py > /tmp/radixgraph-replay.csv
```

[check_baseline.py](check_baseline.py) reruns the model and compares every row with [replay.csv](replay.csv). Keep the reference file unchanged when testing candidate policies. The second command writes a separate copy for inspection.

[replay.py](replay.py) simulates one vertex, one writer and a latest-state read every 64 changes. Each run applies four times the initial degree in changes. Two degrees (1,024 and 4,096), three workloads and four policies give 24 rows, each averaged over seeds 0 through 4.

| Field | Meaning |
|---|---|
| degree | Initial count of live neighbors |
| workload | `hot` updates the first 1/64 of destinations, `wide` samples all destinations, `cycle` deletes and reinserts all edges twice |
| mode | `base` uses growth factor 2, `short` uses 1.25 after overflow, `fold64` and `fold256` combine completed batches by destination |
| merges | Full base rebuilds during the run |
| base_outputs | Total live entries emitted by full rebuilds |
| fold_inputs | Total changes processed by the intermediate map |
| scan_records | Mean base, intermediate and active records visited per sampled read |
| capacity_slots | Mean logical capacity at sampled reads, excluding map and allocator overhead |

A run ends without a forced final merge. This model cannot establish CPU time, resident memory, concurrent visibility or the benefit of a learned threshold. See the [baseline checklist](../docs/research/README.md) for measurements to collect in C++.
