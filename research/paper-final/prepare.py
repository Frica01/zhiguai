import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
A=pathlib.Path('_budget');R=pathlib.Path('_runtime');O=pathlib.Path('_offline')
sha=lambda b:hashlib.sha256(b).hexdigest()
b=json.loads((A/'build.json').read_text());r=json.loads((A/'report.json').read_text());o=json.loads((O/'offline-diagnostic.json').read_text())
assert b['reversible'] and b['G']=='2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207'
assert len(r['budget'])==15 and sum(x['zero']+x['tiny'] for x in r['budget'])==420
assert len(r['deltas'])==22 and all(x['changed']==0 for x in r['deltas']) and r['motion'][0]==r['motion'][1] and not r['errors']
assert all(x['p']['triangles']==171910 and x['p']['meshes']==518 for x in r['rows']['G'])
assert o['origin_stopped'] and o['response']=={'status':200,'sw':True} and o['expected_scripts']==o['actual_scripts'] and o['sentinel']=='kept' and not o['errors']
g=(A/'G.html').read_bytes();assert sha(g)==b['G']
sw=(R/'site/preview/night-road/sw.js').read_bytes()
v=b'ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
assert sha(sw)=='ca20cabcc7f4ebbdbf39aaba39d8cf77b603375e36bf8431403716372da22ede' and sw.count(v)==1
new=sw.replace(v,b['G'].encode());assert sha(new)=='6b4864621c20e3b2b24ba8dd019a7a38df8edcb8c67bf2a6de19f09e5a2f555c' and new.replace(b['G'].encode(),v)==sw
for root in ('live','site'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(g);(d/'sw.js').write_bytes(new)
(E/'G.html').write_bytes(g)
(E/'build.json').write_text(json.dumps({'C':b['G'],'G':b['G'],'sw':sha(new),'L':b['L'],'reversible':True,'budget_artifact':16552040459,'prior_offline_artifact':16547294677},indent=2))
