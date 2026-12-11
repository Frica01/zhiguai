import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='f8d465ef46da9311687f78471fc2537e8c77da6a'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('f8d465ef46da9311687f78471fc2537e8c77da6a' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_h');candidate=(B/'H.html').read_bytes()
assert sha(candidate)=='ca822961134bb039d1500ea519285196a8554a851413e58389672e1d2c464158'
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='840946a51325e819429e66dda69b3e4ac48112aea1555fc21e22dcb895d0447d'
build=json.loads((B/'pale-build.json').read_text());assert build['H']==sha(candidate) and build['reversible']
reg=json.loads((B/'pale-report.json').read_text());assert not reg['errors'] and reg['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
assert len(reg['journey'])==65 and len(reg['clues'])==2 and reg['clues'][-1]['hall']['linked']
assert max(x['active'] for x in reg['motion'])>=14 and all(x['changed']>100 and x['return_changed']==0 for x in reg['deltas'])
n=reg['uniform']['N'];m=reg['uniform']['M'];assert n['mean']>=m['mean']+25 and 215<=n['mean']<=248 and n['std']<8 and n['rgb'][2]>=n['rgb'][0]-2
assert all(x['p']['meshes']==332 and x['p']['triangles']==157646 for x in reg['rows']['H'])
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('义庄初望 · V0.18')==1 and h.count('真实官服、随风烛火、夜路情境自语')==1
h=h.replace('义庄初望 · V0.18','白灯照夜 · V0.22').replace('真实官服、随风烛火、夜路情境自语','惨白灯笼、红灯纸钱、义庄门头与棺中旧事')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.22 H','night_road_sha256':sha(candidate),'night_road_candidate':'9ea12b27aaf0d83eb0b8100ec4522e329e07aa13','night_road_ci':48731466189,'night_road_evidence_ci':48731466189,'night_road_artifact':16495560716,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
release.pop('night_road_cleanup_artifact',None)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
