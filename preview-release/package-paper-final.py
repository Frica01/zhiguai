import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='26671dcbc7fd22cb018b0f42446cfa922e415eeb'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('26671dcbc7fd22cb018b0f42446cfa922e415eeb' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
after=json.loads((R/'public-after.json').read_text());assert after['pass'] and len(after['attempts'][-1]['rows'])==28 and all(x['pass'] for x in after['attempts'][-1]['rows'])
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
assert actual==P['files'] and len(actual)==25
(E/'previous-publication-lock.json').write_text(json.dumps(P))
B=pathlib.Path('_accepted_g')
candidate=(B/'G.html').read_bytes()
assert sha(candidate)=='2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207'
assert (B/'site/preview/night-road/index.html').read_bytes()==candidate
worker=(B/'site/preview/night-road/sw.js').read_bytes()
assert sha(worker)=='6b4864621c20e3b2b24ba8dd019a7a38df8edcb8c67bf2a6de19f09e5a2f555c'
assert ("const EXPECTED='"+sha(candidate)+"'").encode() in worker
build=json.loads((B/'build.json').read_text())
assert build['C']==build['G']==sha(candidate) and build['sw']==sha(worker) and build['reversible'] and build['budget_artifact']==16552040459
diag=json.loads((B/'offline-diagnostic.json').read_text())
assert not diag['errors'] and diag['origin_stopped'] and diag['response']=={'status':200,'sw':True}
assert diag['expected_scripts']==diag['actual_scripts'] and diag['sentinel']=='kept'
assert diag['cache']['active']==diag['cache']['controller']=='activated'
assert len(diag['cache']['entries'])==1 and diag['cache']['entries'][0]['sha']==sha(candidate)
state=diag['state'];assert state['p']['running'] and state['p']['steps']>0 and state['p']['webgl']==2
assert state['p']['meshes']==518 and state['p']['triangles']==171910
assert state['h']['altar']['image']['ready'] and len(state['h']['extra']['coffins'])==6 and len(state['h']['altar']['oilLamps'])==2
assert {r['kind'] for r in state['set']['records']}=={'girl','horse'}
target='preview/night-road/index.html';workerpath='preview/night-road/sw.js'
assert actual[target]==P['release']['night_road_sha256']=='ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
assert actual[workerpath]==P['release']['night_road_sw_sha256']=='ca20cabcc7f4ebbdbf39aaba39d8cf77b603375e36bf8431403716372da22ede'
(site/target).write_bytes(candidate);(site/workerpath).write_bytes(worker)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('方寸夜行 · V0.30 FINAL')==1 and h.count('第一章夜有归处、横屏沉浸、自适应画质与离线启动')==1
h=h.replace('方寸夜行 · V0.30 FINAL','浑然天成 · PAPER ART REBIRTH FINAL').replace('第一章夜有归处、横屏沉浸、自适应画质与离线启动','纸童、纸女与纸马，夜路第一章，无损几何与离线启动')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'PAPER ART REBIRTH FINAL','night_road_sha256':sha(candidate),'night_road_sw_sha256':sha(worker),'night_road_candidate':'543a67ddbc51849db53b41b8649847b8479e7c09','night_road_ci':48833437271,'night_road_evidence_ci':48834984459,'night_road_artifact':16552040459,'night_road_offline_artifact':16551071316,'night_road_offline_candidate':'476558ceb8b57f9850c09d4e4d536f0f451f916c'}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in actual if files[k]!=actual[k]}=={target,workerpath,hub,meta} and len(files)==25
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('25 files; 21 exact preserved; four scoped files changed')
