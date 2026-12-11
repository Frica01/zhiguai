import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
A=pathlib.Path('_arms');B=pathlib.Path('_paper');R=pathlib.Path('_runtime')
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
V=(A/'V.html').read_text();K=(A/'K.html').read_text();P=(B/'P.html').read_text()
assert V==(B/'V.html').read_text()==(R/'V.html').read_text()
assert sha(V)=='ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
assert sha(K)=='56d0e66986378acb3578fcfcb6c6c1eb131512efb3c75ccde1cafccfb3f3246a'
assert sha(P)=='3eabd40e390f4f861cd8e7c6a6fc3babb32a0f3c6d9a381fd01c8c2deca90965'
ar=json.loads((A/'report.json').read_text());pr=json.loads((B/'report.json').read_text())
assert not ar['errors'] and not pr['errors'] and all(len(ar['rows'][m])==48 for m in ('first','steady','third'))
assert all(r['changed']==0 for r in ar['visibility'] if r['view'].startswith('third'))
assert all(r['new_blue_pixels']>=max(2500,r['old_blue_pixels']*.45) for r in ar['visibility'] if not r['view'].startswith('third'))
assert len(pr['deltas'])==4 and all(r['changed']>100 and r['return']==0 for r in pr['deltas']) and all(len(w)==40 for w in pr['walk'])
a='const gait=(()=>{';b='window.qa={';d=b+'paperSet:()=>paperSet.inspect(),'
art=P[P.index('\n// V0.32:'):P.index(a)]
assert K.count(a)==K.count(b)==1 and P.count(art+a)==P.count(d)==1
assert P.replace(art+a,a,1).replace(d,b,1)==V
C=K.replace(a,art+a,1).replace(b,d,1)
assert C.replace(art+a,a,1).replace(d,b,1)==K
assert sha(C)=='a443615ccac3366bbba9fd421b7c2bc845a436634cee9209f47f025fc35b158a'
sw=(R/'site/preview/night-road/sw.js').read_text();assert sha(sw)=='ca20cabcc7f4ebbdbf39aaba39d8cf77b603375e36bf8431403716372da22ede' and sw.count(sha(V))==1
new=sw.replace(sha(V),sha(C));assert sha(new)=='2f82625283bb6d9df66f74557c9b80f332e998a42387691947c2251f2e5c416d' and new.replace(sha(C),sha(V))==sw
for n,s in [('V',V),('K',K),('P',P),('C',C)]: (E/(n+'.html')).write_text(s)
site=E/'site/preview/night-road';site.mkdir(parents=True,exist_ok=True)
(site/'index.html').write_text(C);(site/'sw.js').write_text(new)
live=E/'live/preview/night-road';live.mkdir(parents=True,exist_ok=True)
(live/'index.html').write_text(V);(live/'sw.js').write_text(sw)
(E/'build.json').write_text(json.dumps({'V':sha(V),'K':sha(K),'P':sha(P),'C':sha(C),'sw':sha(new),'previous_sw':sha(sw),'reversible':True,'scope':'exact independent K and P edits, only worker shell hash changes'},indent=2))
