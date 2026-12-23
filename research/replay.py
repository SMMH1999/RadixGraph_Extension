"""One writer, latest reads. Count records, not CPU cycles or resident bytes."""
import csv
import random
import sys
from statistics import mean

def replay(degree, workload, mode, seed):
    rng = random.Random(seed)
    truth = dict.fromkeys(range(degree), 1)
    base = truth.copy()
    log, sealed = [], {}
    capacity = 2 * degree + 8  # after non-dense CreateSnapshots
    scans, reserved = [], []
    merges = copied = folded = 0
    deletes = list(truth)
    rng.shuffle(deletes)
    count = degree * 4
    for i in range(count):
        if workload == 'cycle':
            j = i % degree
            key, value = deletes[j], 0 if i // degree % 2 == 0 else i + 2
        else:
            key = rng.randrange(degree if workload == 'wide' else degree // 64)
            value = i + 2
        if mode.startswith('fold') and len(log) == int(mode[4:]):
            folded += len(log)
            sealed.update(log)
            log.clear()
        if len(base) + len(sealed) + len(log) >= capacity:
            base.update(sealed)
            base.update(log)
            base = {k:v for k,v in base.items() if v}
            assert base == truth
            copied += len(base)
            merges += 1
            sealed.clear()
            log.clear()
            # First overflowing writer reserves cap+1, formula in Insert.
            capacity = int((1.25 if mode == 'short' else 2) * len(base)) + 10
        log.append((key,value))
        if value:
            truth[key] = value
        else:
            del truth[key]
        if (i+1) % 64 == 0:
            view = base.copy()
            view.update(sealed)
            view.update(log)
            assert {k:v for k,v in view.items() if v} == truth
            scans.append(len(base)+len(sealed)+len(log))
            reserved.append(capacity)
    return merges, copied, folded, mean(scans), mean(reserved)

if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('degree,workload,mode,merges,base_outputs,fold_inputs,scan_records,capacity_slots'.split(','))
    for degree in (1024,4096):
        for workload in ('hot','wide','cycle'):
            for mode in ('base','short','fold64','fold256'):
                sample = [replay(degree,workload,mode,s) for s in range(5)]
                writer.writerow([degree,workload,mode,*[round(mean(x),2) for x in zip(*sample)]])
