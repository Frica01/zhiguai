import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='419413dc7065b68038d95201ac526f42061d8214'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('419413dc7065b68038d95201ac526f42061d8214' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
assert sha(candidate)=='75adcca0baa34216df1c8a354304befa94530b0458c9d34a1595acb3dc283ef4'
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='ca822961134bb039d1500ea519285196a8554a851413e58389672e1d2c464158'
build=json.loads((B/'red-build.json').read_text());assert build['R']==sha(candidate) and build['H']==P['night_road_sha256'] and build['reversible']
reg=json.loads((B/'red-report.json').read_text());assert not reg['errors'] and len(reg['motion'])==48 and len(reg['walk'])==34
assert len(reg['deltas'])==4 and all(x['changed']>100 and x['return_changed']==0 for x in reg['deltas'])
assert all(x['anchorError']==0 and x['maxDisplacement']<=.111 for v in reg['motion'] for x in v['silk'])
assert all(len(x['f']['red'])==10 and all(r['count']==5 for r in x['f']['red']) and len(x['f']['silk'])==4 and x['p']['meshes']==384 and x['p']['triangles']==165486 for x in reg['rows']['R'])
assert reg['walk'][-1]['p']['z']>=101 and reg['walk'][-1]['story']['gate']
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('白灯照夜 · V0.22')==1 and h.count('惨白灯笼、红灯纸钱、义庄门头与棺中旧事')==1
h=h.replace('白灯照夜 · V0.22','红绸引魂 · V0.23').replace('惨白灯笼、红灯纸钱、义庄门头与棺中旧事','十串红灯、红绸结、惨白灯笼与棺中旧事')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.23 R','night_road_sha256':sha(candidate),'night_road_candidate':'fe53f2d5bd4c262314d01592a2bfa566baa2da3b','night_road_ci':48735000306,'night_road_evidence_ci':48735000306,'night_road_artifact':16496152867,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
release.pop('night_road_cleanup_artifact',None)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
