import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='43924a5631fcc1482abf333444e631e5608fbc5d'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('43924a5631fcc1482abf333444e631e5608fbc5d' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
B=pathlib.Path('_accepted_v');candidate=(B/'V.html').read_bytes()
assert sha(candidate)=='ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
assert (B/'site/preview/night-road/index.html').read_bytes()==candidate
assert sha((site/'preview/night-road/index.html').read_bytes())==P['night_road_sha256']=='7f7c52017987bb64218f55cb680e5491c21ac427ad57b8421ad81c7717b4e82d'
worker=(B/'site/preview/night-road/sw.js').read_bytes()
assert sha(worker)=='ca20cabcc7f4ebbdbf39aaba39d8cf77b603375e36bf8431403716372da22ede'
assert ("const EXPECTED='"+sha(candidate)+"'").encode() in worker
build=json.loads((B/'runtime-build.json').read_text());assert build['V']==sha(candidate) and build['sw']==sha(worker) and build['reversible'] and build['U']=='daf953956ace726fe86fa5c820845c27106e7583a737ea6f1cce1cc680d4abb1'
reg=json.loads((B/'runtime-report.json').read_text());assert not reg['errors'] and len(reg['rows'])==8
rows={q['name']:q for q in reg['rows']}
assert len(rows)==8 and all(q['p']['meshes']==513 and q['p']['triangles']==171750 and q['q']['pixels']<=(800000 if q['q']['choice']=='smooth' else 2000000) for q in rows.values())
assert rows['slow-policy']['q']['ratio']==.75 and rows['recovery-policy']['q']['ratio']==1.5 and rows['smooth']['q']['ratio']==.85 and rows['high']['q']['ratio']==1.5
assert rows['offline-start']['p']['running'] and rows['offline-start']['h']['altar']['image']['ready'] and len(rows['offline-start']['h']['extra']['coffins'])==6 and len(rows['offline-start']['h']['altar']['oilLamps'])==2
assert reg['offline']['cache']['sha']==sha(candidate) and reg['offline']['cache']['scope']=='http://127.0.0.1:8769/preview/night-road/' and reg['offline']['sentinel']=='kept'
workerpath='preview/night-road/sw.js';assert workerpath not in actual;(site/workerpath).write_bytes(worker)
target='preview/night-road/index.html';(site/target).write_bytes(candidate)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('双灯照夜 · V0.29 FINAL')==1 and h.count('六口黑棺、双烛双灯、香火与第一章结尾')==1
h=h.replace('双灯照夜 · V0.29 FINAL','方寸夜行 · V0.30 FINAL').replace('六口黑棺、双烛双灯、香火与第一章结尾','第一章夜有归处、横屏沉浸、自适应画质与离线启动')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'V0.30 V FINAL','night_road_sha256':sha(candidate),'night_road_sw_sha256':sha(worker),'night_road_candidate':'b01393563e9ddd533dea172bacc8df3b77796164','night_road_ci':48759936191,'night_road_evidence_ci':48758842795,'night_road_artifact':16510636721,'channels':{**P['release']['channels'],'night_road':'night-road/'}}
release.pop('night_road_cleanup_artifact',None)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual)|{workerpath} and {k for k in actual if files[k]!=actual[k]}=={target,hub,meta} and len(files)==25
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('25 files; 21 exact preserved; three target files changed; one scoped worker added')
