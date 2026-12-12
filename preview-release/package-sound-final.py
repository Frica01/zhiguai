import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='8b8057f1ce58d575cec1497811c399fa575856b5'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('8b8057f1ce58d575cec1497811c399fa575856b5' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
after=json.loads((R/'public-after.json').read_text());assert after['pass'] and len(after['attempts'][-1]['rows'])==28 and all(x['pass'] for x in after['attempts'][-1]['rows'])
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
assert actual==P['files'] and len(actual)==25
(E/'previous-publication-lock.json').write_text(json.dumps(P))
B=pathlib.Path('_accepted_g')
candidate=(B/'G.html').read_bytes()
assert sha(candidate)=='8db4334e233d4cd41f5033279b9fdabe681b0bf22a7a26c961814293af103ffd'
assert (B/'site/preview/night-road/index.html').read_bytes()==candidate
worker=(B/'site/preview/night-road/sw.js').read_bytes()
assert sha(worker)=='52ac2e3f37c2c02b67ba022b5e75f7b04e0017d280d1bf95cd888d1f268c6e91'
assert ("const EXPECTED='"+sha(candidate)+"'").encode() in worker
build=json.loads((B/'build.json').read_text())
assert build['C']==build['G']==sha(candidate) and build['sw']==sha(worker)
assert build['base']=='a1296379de2be09f53ba9bc85c228faf048d4a4a5ef75cd075f3000f42d23416' and build['triangles']==171970 and build['engine_unchanged']
import re,base64,io,wave
for var,key,h,n in [('scoreBytes','stem','5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953',864000),('suonaBytes','cue','3810c48e0526ec5079bcb569840f398194bee3955c464c40ad7cbee0ad79e7e9',144000)]:
 raw=base64.b64decode(re.search(rb"const "+var.encode()+rb"='([^']+)'",candidate)[1],validate=True)
 assert sha(raw)==build[key]==h
 with wave.open(io.BytesIO(raw)) as w:assert w.getnframes()==n and w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
report=json.loads((B/'suona-game-report.json').read_text())
assert report['pass'] and not report['errors']
a,d=report['original']['baseline'],report['original']['G']
assert a==d and d['triangles']==171970 and len(d['motion'])==8 and len(d['obstacles'])==15 and len(d['coffins'])==6 and len(d['mounds'])==15
v=report['samples'][-1];c=v['cue']
assert c['ready'] and c['playing'] and c['starts']==1 and c['duck']==.55 and c['last']['contact']==v['contact'] and v['energy']>.52 and abs(v['head'])>.1
assert 22<=c['next']-c['last']['time']<=30 and v['score']['zone']=='paper' and v['score']['starts']==1 and v['score']['target']==.42
assert report['restart']['starts']==0 and not report['restart']['playing']
diag=json.loads((B/'offline-diagnostic.json').read_text())
assert not diag['errors'] and diag['origin_stopped'] and diag['response']=={'status':200,'sw':True}
assert diag['expected_scripts']==diag['actual_scripts'] and diag['sentinel']=='kept'
assert diag['cache']['active']==diag['cache']['controller']=='activated'
assert len(diag['cache']['entries'])==1 and diag['cache']['entries'][0]['sha']==sha(candidate)
assert diag['after']['entries'][0]['sha']==sha(candidate)
assert diag['offline_score']['ready'] and diag['offline_score']['context']=='running' and diag['offline_score']['starts']==1 and abs(diag['offline_score']['duration']-36)<=1/24000
assert diag['offline_suona_play']['playing'] and diag['offline_suona_play']['starts']==1
state=diag['state'];assert state['p']['running'] and state['p']['steps']>0 and state['p']['webgl']==2 and state['p']['triangles']==171970
assert state['h']['altar']['image']['ready'] and len(state['h']['extra']['coffins'])==6 and len(state['h']['altar']['oilLamps'])==2
assert {r['kind'] for r in state['set']['records']}=={'girl','horse'}
target='preview/night-road/index.html';workerpath='preview/night-road/sw.js'
assert actual[target]==P['release']['night_road_sha256']=='1cf925e875526cd55abac05f8a21515afee076287f353d5c0dfa0bfbc87b6cd9'
assert actual[workerpath]==P['release']['night_road_sw_sha256']=='c6e1b36a3ecb309a55a551087c38834b8a4f0ad669fac8c78a14c868a101fa78'
(site/target).write_bytes(candidate);(site/workerpath).write_bytes(worker)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('万物有异 · LIVING DETAILS II FINAL')==1 and h.count('纸马奔腾、众目追视、碑中有话、棺中好梦 · 夜路第一章')==1
h=h.replace('万物有异 · LIVING DETAILS II FINAL','荒山唤魂 · SOUND REBIRTH III FINAL').replace('纸马奔腾、众目追视、碑中有话、棺中好梦 · 夜路第一章','悲弦入魂、高亢唢呐、纸马奔腾与众目追视 · 夜路第一章')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'SOUND REBIRTH III FINAL','night_road_sha256':sha(candidate),'night_road_sw_sha256':sha(worker),'night_road_candidate':'0fb09f2a04b27717a76fd1b680c29510f75de8e6','night_road_ci':48929942396,'night_road_evidence_ci':48929942396,'night_road_artifact':16597237835,'night_road_offline_artifact':16597237835,'night_road_offline_candidate':'0fb09f2a04b27717a76fd1b680c29510f75de8e6'}
release.update(night_road_stem_sha256='5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953',night_road_suona_sha256='3810c48e0526ec5079bcb569840f398194bee3955c464c40ad7cbee0ad79e7e9',night_road_spatial_artifact=16596479357,night_road_lament_artifact=16598100135)
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in actual if files[k]!=actual[k]}=={target,workerpath,hub,meta} and len(files)==25
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('25 files; 21 exact preserved; four scoped files changed')
