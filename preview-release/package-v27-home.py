import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='7781ee5c3c46184ca4239a8372a3a94a25cccd31'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('7781ee5c3c46184ca4239a8372a3a94a25cccd31' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
assert sha(candidate)=='033f256bbddfd47ed7632434c090bb85ffe6700275cad37a8f5bc546d0646f58'
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='75adcca0baa34216df1c8a354304befa94530b0458c9d34a1595acb3dc283ef4'
build=json.loads((B/'merge-build.json').read_text());assert build['H']==sha(candidate) and build['commutes'] and build['reversible']
assert build['F']=='f60905daf9e5c2ed24d8f47f0db36ac8ea5d667640bad4777b60614da9fcc8fc'
assert build['L']=='322dd61806871bf5192d31b83b9faef1455d6b43e6412046e2bb72d7b0285449'
assert build['W']=='8fe42fe29fc0d821886110dd2f466a1dd8ae36dcc8e5a445e4e78acfdf0e1d18'
reg=json.loads((B/'merge-report.json').read_text());assert not reg['errors'] and len(reg['rows'])==61
assert reg['captures']==['night','white','home','bat','register'] and len(reg['deltas'])==4 and all(q['changed']==0 for q in reg['deltas'])
assert reg['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
assert all(q['p']['meshes']==421 and q['p']['triangles']==167666 for q in reg['rows'])
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('红绸引魂 · V0.23')==1 and h.count('十串红灯、红绸结、惨白灯笼与棺中旧事')==1
h=h.replace('红绸引魂 · V0.23','夜有归处 · V0.27').replace('十串红灯、红绸结、惨白灯笼与棺中旧事','红绸聚影、黑棺惊羽、残簿与温馨自语')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.27 H','night_road_sha256':sha(candidate),'night_road_candidate':'d54b3fecb7081d1777eca287aea37ce56ec6147c','night_road_ci':48743132111,'night_road_evidence_ci':48743132111,'night_road_artifact':16500250900,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
release.pop('night_road_cleanup_artifact',None)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in files if files[k]!=actual[k]}=={target,hub,meta}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('24 files; 21 exact preserved; three target files changed')
