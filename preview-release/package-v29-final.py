import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='1209029eaf7b0135e55f30184eb282e1195be7b6'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('1209029eaf7b0135e55f30184eb282e1195be7b6' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
assert sha(candidate)=='7f7c52017987bb64218f55cb680e5491c21ac427ad57b8421ad81c7717b4e82d'
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='6b40b9eacf58bd339d08ed5f3e79091d4ac40cc98e3071c818703d6e5c276ccf'
build=json.loads((B/'pair-build.json').read_text());assert build['M']==sha(candidate) and build['reversible'] and build['N']=='7ccbf8eb61791df35f303fd2f516a53f1111a8a82c9f97ea6d0c8de25eb67b3e'
assert build['portrait_sha256']=='341197f12be5f5b9c193b135823225a3235513302133ab41d240068e090234b0'
reg=json.loads((B/'pair-report.json').read_text());assert not reg['errors'] and len(reg['motion'])==24 and len(reg['story'])==100 and len(reg['walk'])==6
assert len(reg['deltas'])==3 and all(q['changed']>100 and q['return_changed']==0 for q in reg['deltas'])
assert all(q['p']['meshes']==513 and q['p']['triangles']==171750 and q['h']['altar']['image']['ready'] and len(q['h']['altar']['oilLamps'])==2 and len(q['h']['extra']['coffins'])==6 for q in reg['rows']['M'])
assert all(len(frame)==4 and all(.82<=f['scale']<=1.18 and .05<f['height']<.135 for f in frame) for frame in reg['motion'])
assert reg['captures']==['register','ending','chapter'] and reg['story'][-1]['s']['chapterComplete']
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('三清照夜 · V0.28')==1 and h.count('真实三清画像、双烛香炉、黑棺与温馨自语')==1
h=h.replace('三清照夜 · V0.28','双灯照夜 · V0.29 FINAL').replace('真实三清画像、双烛香炉、黑棺与温馨自语','六口黑棺、双烛双灯、香火与第一章结尾')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.29 M FINAL','night_road_sha256':sha(candidate),'night_road_candidate':'72dcec54e574a7144bb6374c746efa7631fafbdb','night_road_ci':48757158496,'night_road_evidence_ci':48748224988,'night_road_artifact':16507393366,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
release.pop('night_road_cleanup_artifact',None)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
