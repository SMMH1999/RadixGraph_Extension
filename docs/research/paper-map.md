# Paper → mechanism → proposed experiment → code

Graph edges denote research targets. See [evidence](snapshot-log-l2.fa.md).

```mermaid
flowchart LR
  pdf_RadixGraph["RadixGraph"] --> idea_RadixGraph["Snapshot-log and segmented bitmap"] -.-> trial_RadixGraph["Capacity control under deletes"]
  trial_RadixGraph --> insert
  trial_RadixGraph --> setexpandrate
  trial_RadixGraph --> createsnapshots
  trial_RadixGraph --> logcompaction
  pdf_Bw_Graph["Bw-Graph"] --> idea_Bw_Graph["Adaptive delta chain consolidation"] -.-> trial_Bw_Graph["Repeat-aware page trigger"]
  trial_Bw_Graph --> insert
  trial_Bw_Graph --> logcompaction
  trial_Bw_Graph --> getneighbours
  pdf_LSMGraph["LSMGraph"] --> idea_LSMGraph["Multi-level CSR and version index"] -.-> trial_LSMGraph["Bounded intermediate delta"]
  trial_LSMGraph --> insert
  trial_LSMGraph --> logcompaction
  trial_LSMGraph --> getneighbours
  pdf_LiveGraph["LiveGraph"] --> idea_LiveGraph["Transactional Edge Log and epochs"] -.-> trial_LiveGraph["Reverse delta then forward snapshot"]
  trial_LiveGraph --> getneighbours
  trial_LiveGraph --> logcompaction
  pdf_RapidStore["RapidStore"] --> idea_RapidStore["Subgraph versions and copy-on-write"] -.-> trial_RapidStore["Pinned immutable generations"]
  trial_RapidStore --> insert
  trial_RapidStore --> getneighbours
  trial_RapidStore --> createsnapshots
  pdf_Revisiting["Revisiting"] --> idea_Revisiting["Separated container and concurrency tests"] -.-> trial_Revisiting["Scan and version ablations"]
  trial_Revisiting --> getneighbours
  trial_Revisiting --> insert
  trial_Revisiting --> updateedge
  trial_Bw_Graph -.-> trial_LSMGraph
```
