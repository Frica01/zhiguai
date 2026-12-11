import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='5f7fd4176312ed6100968636e14cd8a1d3636f5b'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('5f7fd4176312ed6100968636e14cd8a1d3636f5b' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_q');candidate=(B/'Q.html').read_bytes()
assert sha(candidate)=='6b40b9eacf58bd339d08ed5f3e79091d4ac40cc98e3071c818703d6e5c276ccf'
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='033f256bbddfd47ed7632434c090bb85ffe6700275cad37a8f5bc546d0646f58'
build=json.loads((B/'visual-build.json').read_text());assert build['Q']==sha(candidate) and build['H']==P['night_road_sha256'] and build['reversible']
assert build['A']=='4aedc6b298d912d09a77b7922bcd51aa05ff699b2dd5166be9ac439321268cfc'
assert sha((B/'sanqing-original.jpg').read_bytes())==build['source']['sha256']=='341197f12be5f5b9c193b135823225a3235513302133ab41d240068e090234b0'
reg=json.loads((B/'visual-report.json').read_text());assert not reg['errors'] and len(reg['motion'])==24
assert len(reg['deltas'])==3 and all(q['changed']>500 and q['return_changed']==0 for q in reg['deltas'])
assert all(q['p']['meshes']==480 and q['p']['triangles']==170494 and q['h']['altar']['image']['ready'] for q in reg['rows']['Q'])
assert all(.82<=f['scale']<=1.18 and .05<f['height']<.135 for frame in reg['motion'] for f in frame)
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('夜有归处 · V0.27')==1 and h.count('红绸聚影、黑棺惊羽、残簿与温馨自语')==1
h=h.replace('夜有归处 · V0.27','三清照夜 · V0.28').replace('红绸聚影、黑棺惊羽、残簿与温馨自语','真实三清画像、双烛香炉、黑棺与温馨自语')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.28 Q','night_road_sha256':sha(candidate),'night_road_candidate':'2bbfacfc2466b8a319462e8f12fdc5b0f3ecf0a5','night_road_ci':48745693429,'night_road_evidence_ci':48744899310,'night_road_artifact':16500877294,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
release.pop('night_road_cleanup_artifact',None)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
