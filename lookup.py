"""Build the paper overlay or print a bounded one-hop neighborhood."""
import json, sys
from pathlib import Path
out = Path(__file__).resolve().parent / 'graphify-out'
dest = out / 'knowledge.json'
if sys.argv[1:] == ['--build']:
    g = json.loads((out/'graph.json').read_text())
    ids = {n['id'] for n in g['nodes']}
    paper = str(next((out.parent/'article').glob('*.pdf')).relative_to(out.parent))
    for label, section, targets in [
        ('SORT vertex index','§4.6–4.7',['src_sort_sort','optimizer']),
        ('Snapshot-log compaction','Algorithm 2',['insert','logcompaction','createsnapshots']),
        ('Delete-heavy memory','§4.3 Fig. 9',['deleteedge','setexpandrate','logcompaction']),
        ('MVCC concurrent reads','§4.5',['getneighbours','insert']),
        ('Multi-vertex transactions (open problem)','§6',['insert','getneighbours','logcompaction'])]:
        key = 'paper_'+label.split()[0].lower()
        g['nodes'].append(dict(id=key,label=label,source_file=paper,source_location=section))
        for t in targets:
            target = t if t in ids else 'src_radixgraph_radixgraph_'+t
            assert target in ids, target
            g['links'].append(dict(source=key,target=target,relation='related_to',confidence='MANUAL'))
    dest.write_text(json.dumps(g,ensure_ascii=False))
    print(len(g['nodes']),len(g['links']))
    sys.exit()
g=json.loads(dest.read_text())
nodes={n['id']:n for n in g['nodes']}
q=' '.join(sys.argv[1:]).lower()
matches=[k for k,n in nodes.items() if q in n['label'].lower() or q==k]
matches.sort(key=lambda k:nodes[k]['label'].lower().strip('.()')!=q)
for k in matches[:2]:
    n=nodes[k]
    print(n['label'],n.get('source_file'),n.get('source_location'))
    links=[e for e in g['links'] if k in (e['source'],e['target'])]
    for e in sorted(links,key=lambda e:e['relation'] not in ('related_to','calls'))[:10]:
        a,b=e['source'],e['target']
        print('→' if a==k else '←',e['relation'], nodes[b if a==k else a]['label'],e.get('confidence',''),e.get('source_location',''))
if not matches:
    sys.exit('No label found. Try a shorter substring.')
