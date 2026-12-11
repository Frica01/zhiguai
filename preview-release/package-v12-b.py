import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='c1edaf075e6ebe4a34fe4a8cc86d8720eee380cb'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('c1edaf075e6ebe4a34fe4a8cc86d8720eee380cb' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_b');candidate=(B/'B.html').read_bytes()
assert sha(candidate)=='95abe011acc7ae466eec8fa6290740810edd02537df507f171796ec05d84076c'
assert sha((B/'A.html').read_bytes())==P['night_road_sha256']=='00b9653949605d4dcabb617f1ad3ba278397fd25e450399f0dd7095a4446fb5b'
reg=json.loads((B/'comparison.json').read_text());assert not reg['errors'] and len(reg['rows'])==10
assert len([r for r in reg['rows'] if r['label']=='B' and r['v']['l2']['textureLoaded'] and r['v']['l2']['textureSize']=={'width':2048,'height':1024}])==5
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('<small>推荐手机横屏。两条实验线独立；试玩不代表正式发行。</small>')==1
h=h.replace('<small>推荐手机横屏。两条实验线独立；试玩不代表正式发行。</small>','<a id="night-road-preview" href="night-road/"><strong>尸形入世 · V0.12</strong><span>真实官服三维角色 · 已验收静态版</span></a><small>推荐手机横屏。三条实验线独立；试玩不代表正式发行。</small>')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.12 B','night_road_sha256':sha(candidate),'night_road_candidate':'deb1766a5bada5cdc72bd86bd09d58086640e7ac','night_road_ci':48695776194,'night_road_artifact':16478118026,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
