"""Invoke from a fresh Linux build. No network, third-party packages or GPU."""
import csv, json, os, platform, random, statistics, subprocess, sys
from pathlib import Path

exe = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=False)
os.environ['OMP_NUM_THREADS'] = '1'
cases = []
for seed in range(5):
    for load in ('hot','wide','phase'):
        modes = [('base',64),('control',64)] + [(m,w) for m in ('detect','fixed','adaptive') for w in (32,64,128,256,512)]
        random.Random(f'{seed}-{load}').shuffle(modes)
        cases.extend((1024,seed,load,m,w) for m,w in modes)
def run(case, stage):
    try:
        return subprocess.check_output([str(exe),*map(str,case),stage], text=True,
                                       timeout=30).strip().split(',')
    except subprocess.SubprocessError:
        print('Failure:',case,stage,file=sys.stderr)
        raise

def version(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout.splitlines()[0] if r.stdout else 'unknown'

meta = dict(system=platform.platform(),cpu=
            next((s for s in Path('/proc/cpuinfo').read_text().splitlines() if s.startswith('model name')), 'unknown'),
            compiler=version('g++','--version'),commit=version('git','rev-parse','HEAD'),
            threads=1,updates=4096,read_every=16,sparse_read_every=512)
(out/'environment.json').write_text(json.dumps(meta,indent=2))
verified = {case:run(case,'profile') for case in cases}
print('Verified',len(verified),'cases. Timing separate processes.')
data = {}
with (out/'raw.csv').open('w',newline='') as f:
    writer = csv.writer(f)
    writer.writerow('degree seed load mode window folds removed merges base_output_bytes records detection_ns guard_ns packing_ns merge_ns p99_ns writes_per_s peak_kib'.split())
    for case in cases:
        row = run(case,'time')
        writer.writerow([*case,*verified[case],*row])
        data[case] = list(map(float,row))

with (out/'summary.csv').open('w',newline='') as f:
    writer = csv.writer(f)
    writer.writerow('load mode window reference median_p99_change_pct median_write_change_pct median_peak_change_pct'.split())
    for d,seed,load,m,w in cases:
        if seed or m=='base': continue
        for ref in (('base','detect','fixed') if m=='adaptive' else ('base',)):
            rw = w if ref in ('detect','fixed') else 64
            changes = []
            for i in range(3):
                changes.append(round(statistics.median(
                    100*(data[d,s,load,m,w][i]/data[d,s,load,ref,rw][i]-1)
                    for s in range(5)),2))
            writer.writerow([load,m,w,ref,*changes])
print(out/'summary.csv')
