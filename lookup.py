"""Build the paper overlay or print a bounded one-hop neighborhood."""
import json, sys
from pathlib import Path
out = Path(__file__).resolve().parent / 'graphify-out'
dest = out / 'knowledge.json'
def overlay(graph):
    known = {n['id'] for n in graph['nodes']}
    for path in sorted((out.parent/'research/graph').glob('*.json')):
        layer = json.loads(path.read_text())
        for node in layer['nodes']:
            if node['id'] not in known:
                graph['nodes'].append(node)
                known.add(node['id'])
        for a,relation,b in layer['edges']:
            if not {a,b} <= known:
                raise ValueError((path, a, b))
            edge = dict(source=a,target=b,relation=relation,confidence='MANUAL')
            if edge not in graph['links']:
                graph['links'].append(edge)
if sys.argv[1:] == ['--build']:
    g = json.loads((out/'graph.json').read_text())
    ids = {n['id'] for n in g['nodes']}
    paper = str(next((out.parent/'articles').glob('RadixGraph*.pdf')).relative_to(out.parent))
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
    # Keep the AST graph intact. Build a separate, reproducible literature view.
    routes = [
        ('RadixGraph','§3.3 pp.11–14, §4.3 p.19','Snapshot-log and segmented bitmap',
         'Capacity control under deletes',['insert','setexpandrate','createsnapshots','logcompaction']),
        ('Bw-Graph','§5.1–5.2 pp.12–14, Fig.17 p.23','Adaptive delta chain consolidation',
         'Repeat-aware page trigger',['insert','logcompaction','getneighbours']),
        ('LSMGraph','§4.2–4.3 pp.10–15, §5.6 p.22','Multi-level CSR and version index',
         'Bounded intermediate delta',['insert','logcompaction','getneighbours']),
        ('LiveGraph','Fig.1 p.3, §§4–6 pp.5–7','Transactional Edge Log and epochs',
         'Reverse delta then forward snapshot',['getneighbours','logcompaction']),
        ('RapidStore','§5 pp.5–6, Table 6 p.12','Subgraph versions and copy-on-write',
         'Pinned immutable generations',['insert','getneighbours','createsnapshots']),
        ('Revisiting','Fig.8 p.12, Figs.12,14 pp.16,19','Separated container and concurrency tests',
         'Scan and version ablations',['getneighbours','insert','updateedge'])]
    chart = ['# Paper → mechanism → proposed experiment → code', '', 'Graph edges denote research targets. See [evidence](snapshot-log-l2.fa.md).', '', '```mermaid','flowchart LR']
    for name, location, idea, experiment, methods in routes:
        pdf, = (out.parent/'articles').glob(name+'*.pdf')
        key = name.replace('-','_')
        for prefix, label in [('pdf_',name),('idea_',idea),('trial_',experiment)]:
            trial = prefix == 'trial_'
            g['nodes'].append(dict(id=prefix+key,label=label,
                source_file='docs/research/snapshot-log-l2.fa.md' if trial else str(pdf.relative_to(out.parent)),
                source_location=name if trial else location))
        def link(source, target, relation):
            g['links'].append(dict(source=source,target=target,relation=relation,confidence='MANUAL'))
        link('pdf_'+key,'idea_'+key,'describes')
        link('idea_'+key,'trial_'+key,'motivates')
        chart.append(f'  pdf_{key}["{name}"] --> idea_{key}["{idea}"] -.-> trial_{key}["{experiment}"]')
        for method in methods:
            target = 'src_radixgraph_radixgraph_'+method
            assert target in ids
            link('trial_'+key,target,'would_test')
            chart.append(f'  trial_{key} --> {method}')
    link('trial_Bw_Graph','trial_LSMGraph','combine_for_replay')
    chart.extend(['  trial_Bw_Graph -.-> trial_LSMGraph','```',''])
    (out.parent/'docs/research/paper-map.md').write_text('\n'.join(chart))
    overlay(g)
    dest.write_text(json.dumps(g,ensure_ascii=False))
    print(len(g['nodes']),len(g['links']))
    sys.exit()
g=json.loads(dest.read_text())
overlay(g)
nodes={n['id']:n for n in g['nodes']}
q=' '.join(sys.argv[1:]).lower()
matches=[k for k,n in nodes.items() if q in n['label'].lower() or q==k]
matches.sort(key=lambda k:(not k.startswith('pdf_'),nodes[k]['label'].lower().strip('.()')!=q))
for k in matches[:2]:
    n=nodes[k]
    print(n['label'],n.get('source_file'),n.get('source_location'))
    if k.startswith('pdf_'):
        trial='trial_'+k[4:]
        print('  Experiment:',nodes[trial]['label'])
        print('  Targets:',', '.join(nodes[e['target']]['label'] for e in g['links'] if e['source']==trial and e['relation']=='would_test'))
    links=[e for e in g['links'] if k in (e['source'],e['target'])]
    for e in sorted(links,key=lambda e:e['relation'] not in ('related_to','calls'))[:10]:
        a,b=e['source'],e['target']
        print('→' if a==k else '←',e['relation'], nodes[b if a==k else a]['label'],e.get('confidence',''),e.get('source_location',''))
if not matches:
    sys.exit('No label found. Try a shorter substring.')
