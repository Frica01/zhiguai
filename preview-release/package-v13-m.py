import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='9a847b905b3ea80e47e20dac0c3dc53c55c93e3d'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('9a847b905b3ea80e47e20dac0c3dc53c55c93e3d' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_m');candidate=(B/'M.html').read_bytes()
assert sha(candidate)=='b4e7a6462e2c97beea4d588279259fde42e9b3a3b513b87a86bdd7bf3c832ef7'
assert sha((B/'B.html').read_bytes())==P['night_road_sha256']=='95abe011acc7ae466eec8fa6290740810edd02537df507f171796ec05d84076c'
reg=json.loads((B/'motion-comparison.json').read_text())
assert not reg['errors'] and reg['audio_sha256']['B']==reg['audio_sha256']['M']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
b,m=reg['rows']['B'],reg['rows']['M'];assert len(b)==len(m)==72
assert m[-1]['g']['landings']==7 and max(d['g']['lift'] for d in m)>.13
for x,y in zip(b,m):
 assert x['g']==y['g'] and x['event']==y['event']
 for k in ('camera','rotation','root','distance','obstructed','avatar'):assert x['v'][k]==y['v'][k]
 for k in ('x','z','steps','triangles','meshes'):assert x['p'][k]==y['p'][k]
 assert abs((x['p']['elapsed']-b[0]['p']['elapsed'])-(y['p']['elapsed']-m[0]['p']['elapsed']))<1e-9
 l=y['v']['l2'];assert l['vertices']==9649 and l['triangles']==16000 and l['textureLoaded'] and l['textureSize']=={'width':2048,'height':1024} and l['textureError'] is None
 assert l['motion']['anchors']<1e-6 and 0<=l['motion']['max']<=.027
 if y['v']['avatar']:assert abs(l['worldMin'][1]-y['v']['root'][1])<.001
assert max(y['v']['l2']['motion']['max'] for y in m)>.012 and m[-1]['v']['l2']['motion']['max']<1e-6
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('尸形入世 · V0.12')==1 and h.count('真实官服三维角色 · 已验收静态版')==1
h=h.replace('尸形入世 · V0.12','尸行有形 · V0.13').replace('真实官服三维角色 · 已验收静态版','真实官服角色 · 连续跳跃与衣袍动态')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.13 M','night_road_sha256':sha(candidate),'night_road_candidate':'1e6c3461a182d6c672e263ab7249b3088e531a33','night_road_ci':48700278629,'night_road_artifact':16480769847,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
