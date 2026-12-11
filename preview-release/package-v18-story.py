import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='3e13c4b9ab9f34c8bd9ba926cb2651ba1b009df7'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('3e13c4b9ab9f34c8bd9ba926cb2651ba1b009df7' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_u');candidate=(B/'U.html').read_bytes()
assert sha(candidate)=='840946a51325e819429e66dda69b3e4ac48112aea1555fc21e22dcb895d0447d'
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='395fed677c4dffe1c5f705cf6ddf895811647fe7ec2a544956fd52fbd9621402'
build=json.loads((B/'merge-build.json').read_text());assert build['U']==sha(candidate) and build['W']==P['night_road_sha256'] and build['patches']==7 and build['reversible']
reg=json.loads((B/'merge-report.json').read_text());assert not reg['errors'] and reg['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
base=json.loads(pathlib.Path('_accepted_t/story-report.json').read_text())['rows'];assert len(base)==len(reg['rows'])==136
for a,b in zip(base,reg['rows']):
 assert all(a[k]==b[k] for k in ('g','v','visitor'))
 for k in ('x','z','yaw','pitch','steps','meshes','triangles'):assert a['p'][k]==b['p'][k]
 for k in ('active','queue','gate','visible','text','remaining'):assert a['story'][k]==b['story'][k]
 assert [(e['id'],e['x'],e['z']) for e in a['story']['history']]==[(e['id'],e['x'],e['z']) for e in b['story']['history']]
assert reg['captures']==['lamp','shrine','guest','gate'] and len(reg['fonts'])==4
for f in reg['fonts']:
 assert any('CJK' in x['familyName'] and x['glyphCount']>0 for x in f['fonts'])
 b=f['box'];assert b['x']>=0 and b['y']>=0 and b['x']+b['width']<=844 and b['y']+b['height']<=390
assert len(reg['wind'])==16 and max(q['light'] for q in reg['wind'])-min(q['light'] for q in reg['wind'])>.12
for q in reg['wind']:
 assert q['level']==1 and q['enabled'] and all(f['enabled'] and .14<=f['scale'][1]<=.20 for f in q['flames'])
cl=json.loads(pathlib.Path('_cleanup/cleanup.json').read_text());assert cl['candidate']==sha(candidate) and cl['reused_run']==48712228999 and cl['reused_artifact']==16485633401 and cl['context_closed'] and cl['browser_disconnected'] and not cl['errors']
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('烛影摇红 · V0.17')==1 and h.count('真实官服、连续跳跃、古龛随风烛火')==1
h=h.replace('烛影摇红 · V0.17','义庄初望 · V0.18').replace('真实官服、连续跳跃、古龛随风烛火','真实官服、随风烛火、夜路情境自语')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.18 U','night_road_sha256':sha(candidate),'night_road_candidate':'c434d2711e8f15c40cf3de83903178cf9e677fe9','night_road_ci':48713513588,'night_road_evidence_ci':48712228999,'night_road_artifact':16485633401,'night_road_cleanup_artifact':16485684306,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
