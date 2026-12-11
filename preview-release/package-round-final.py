import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='f03c7309c6ed5f711370ed0342d017ded1c5870d'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('f03c7309c6ed5f711370ed0342d017ded1c5870d' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_r');candidate=(B/'R.html').read_bytes()
assert sha(candidate)=='30c56203428fe23358d464ae8eb431e4b7c50fdc15ff5ec3f32d2e75a5118c7e'
assert sha((B/'M.html').read_bytes())==P['night_road_sha256']=='b4e7a6462e2c97beea4d588279259fde42e9b3a3b513b87a86bdd7bf3c832ef7'
reg=json.loads((B/'shrine-repair-report.json').read_text());assert not reg['errors'] and reg['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
base=json.loads(pathlib.Path('_accepted_m/motion-comparison.json').read_text())['rows']['M'];assert len(base)==len(reg['rows'])==72
for a,b in zip(base,reg['rows']):
 assert a['g']==b['g'] and a['v']==b['v'] and a['event']==b['event']
 for k in ('x','z','steps','meshes','triangles'):assert a['p'][k]==b['p'][k]
 assert not b['shrine']['enabled']
assert reg['rows'][-1]['g']['landings']==7
pairs=reg['pairs'];assert [x['name'] for x in pairs]==['approach-lit','near-extinguished','depart-relit']
assert [x['pixels_changed'] for x in pairs]==[2000,59,2000] and all(x['return_changed']==0 for x in pairs)
for i,q in enumerate(pairs):
 x=q['states'][1]['shrine'];assert x['level']==(0 if i==1 else 1) and x['enabled']==(i!=1) and all(f['enabled']==(i!=1) for f in x['flames'])
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('尸行有形 · V0.13')==1 and h.count('真实官服角色 · 连续跳跃与衣袍动态')==1
h=h.replace('尸行有形 · V0.13','荒山有灵 · ROUND FINAL').replace('真实官服角色 · 连续跳跃与衣袍动态','真实官服、连续跳跃、古龛烛火回应')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.16 R ROUND FINAL','night_road_sha256':sha(candidate),'night_road_candidate':'a0c2f57e8c0f343d79769b25a01e55bb237bc797','night_road_ci':48706608199,'night_road_artifact':16483788718,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
