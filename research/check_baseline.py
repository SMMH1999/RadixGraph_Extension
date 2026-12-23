"""Reproduce the proposal's logical baseline without modifying the saved CSV."""
import csv
import io
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
result = subprocess.check_output([sys.executable, str(root / "replay.py")], text=True)
rows = list(csv.DictReader(io.StringIO(result)))
with (root / "replay.csv").open(newline="") as source:
    if rows != list(csv.DictReader(source)):
        sys.exit("Replay differs from the saved reference. Inspect the change before updating it.")
data = {(int(r["degree"]), r["workload"], r["mode"]): r for r in rows}
if len(rows) != 24 or len(data) != 24:
    sys.exit("Expected 24 distinct aggregated cases")
for degree in (1024, 4096):
    for load in ("hot", "wide", "cycle"):
        base = float(data[degree, load, "base"]["scan_records"])
        fold = float(data[degree, load, "fold64"]["scan_records"])
        print(f"{degree} {load}: {100*(fold/base-1):+.2f}% scan records")
