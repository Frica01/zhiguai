import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='278d2306d25e8c0cdb3d611146e0709812edd9a9'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('278d2306d25e8c0cdb3d611146e0709812edd9a9' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
after=json.loads((R/'public-after.json').read_text());assert after['pass'] and len(after['attempts'][-1]['rows'])==27 and all(x['pass'] for x in after['attempts'][-1]['rows'])
site=pathlib.Path('_site');site.mkdir(exist_ok=True);actual={}
with tarfile.open('_previous_site/artifact.tar') as t:
 for m in t:
  if m.isdir():continue
  n=m.name.removeprefix('./');assert m.isfile() and n in P['files'] and n not in actual
  data=t.extractfile(m).read();actual[n]=sha(data);assert actual[n]==P['files'][n]
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
for n,h in P['files'].items():
 if n not in actual:
  assert n.endswith('.nojekyll') and h==sha(b'')
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b'');actual[n]=h
assert actual==P['files'] and len(actual)==24
(E/'previous-publication-lock.json').write_text(json.dumps(P))
B=pathlib.Path('_accepted_w');candidate=(B/'W.html').read_bytes()
assert sha(candidate)=='395fed677c4dffe1c5f705cf6ddf895811647fe7ec2a544956fd52fbd9621402'
assert sha((B/'R.html').read_bytes())==P['night_road_sha256']=='30c56203428fe23358d464ae8eb431e4b7c50fdc15ff5ec3f32d2e75a5118c7e'
reg=json.loads((B/'wind-report.json').read_text());assert not reg['errors'] and reg['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
base=json.loads(pathlib.Path('_accepted_m/motion-comparison.json').read_text())['rows']['M'];assert len(base)==len(reg['rows'])==72
for a,b in zip(base,reg['rows']):
 assert a['g']==b['g'] and a['v']==b['v'] and a['event']==b['event']
 for k in ('x','z','steps','meshes','triangles'):assert a['p'][k]==b['p'][k]
 assert not b['shrine']['enabled']
pairs=reg['pairs'];assert [x['name'] for x in pairs]==['approach-lit','near-extinguished','depart-relit']
assert [x['pixels_changed'] for x in pairs]==[2000,59,2000] and all(x['return_changed']==0 for x in pairs)
for i,q in enumerate(pairs):
 x=q['states'][1]['shrine'];assert x['level']==(0 if i==1 else 1) and x['enabled']==(i!=1) and all(f['enabled']==(i!=1) for f in x['flames'])
wind=[d['shrine'] for d in reg['wind']];assert len(wind)==64
assert reg['wind_roi_pixels']==[1719,1894,1867,1861,1988,88,77]
anchors=[f['anchor'] for f in wind[0]['flames']]
for q in wind:
 assert q['level']==1 and q['enabled'] and .72<=q['pulse']<=1.28
 for f,a in zip(q['flames'],anchors):
  assert f['enabled'] and .14<=f['scale'][1]<=.20 and abs(f['lean'])<=.261 and max(abs(x-y) for x,y in zip(f['anchor'],a))<1e-8
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('荒山有灵 · ROUND FINAL')==1 and h.count('真实官服、连续跳跃、古龛烛火回应')==1
h=h.replace('荒山有灵 · ROUND FINAL','烛影摇红 · V0.17').replace('真实官服、连续跳跃、古龛烛火回应','真实官服、连续跳跃、古龛随风烛火')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.17 W','night_road_sha256':sha(candidate),'night_road_candidate':'f6c53cbe0507795252c44066d1c699db74f6df63','night_road_ci':48710940632,'night_road_artifact':16486310852,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
