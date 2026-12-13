import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='e2d38260db507c567a34e08631690ca198f0cec3'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('e2d38260db507c567a34e08631690ca198f0cec3' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
assert sha(candidate)=='cf389326a994e28942211b3e61056c090e0855876cdc77bf8b65639b562a85ee'
assert (B/'site/preview/night-road/index.html').read_bytes()==candidate
worker=(B/'site/preview/night-road/sw.js').read_bytes()
assert sha(worker)=='26d6c620c236928f804489c5b0f1d22d1ecd5ec703ad9e250c94f4571eee1e17'
assert ("const EXPECTED='"+sha(candidate)+"'").encode() in worker
build=json.loads((B/'build.json').read_text())
assert build['C']==build['G']==sha(candidate) and build['sw']==sha(worker)
assert build['base']=='3f9f177af7caf51f1d0e6987885adeb7e182334ae64741e0ba99eff68f875292' and build['track']=='all' and build['expected_triangles']==157116 and build['engine_unchanged'] and build['audio_unchanged']
import re,base64
hero=base64.b64decode(re.search(rb'id="hero-photo"[^>]*src="data:image/jpeg;base64,([^"]+)"',candidate)[1],validate=True)
assert set(build['meta'])=={'hero','retiredTriangles'} and build['meta']['retiredTriangles']==16000 and sha(hero)==build['meta']['hero']['portrait_sha']=='6a0b116e3a49cce37cf01d866f35ec182e65c2f008fda440a18714e76b97510b'
assert {k:v['artifact'] for k,v in build['inputs'].items()}=={'base':16649126438,'procession':16650637488,'realm':16657108383}
for d in ('_arms','_mobile','_story','_audio','_offline','_cross'):
 assert json.loads((pathlib.Path(d)/'build.json').read_text())==build
mobile=json.loads(pathlib.Path('_mobile/report.json').read_text())
assert mobile['pass'] and not mobile['errors'] and mobile['final']['triangles']==157116 and [v['n'] for v in mobile['loading']['history']]==list(range(8))
story=json.loads(pathlib.Path('_story/finale-report.json').read_text())
assert story['pass'] and not story['errors'] and story['final']['triangles']==157116
assert [v['route'] for v in story['routes']]==['rest','exit']
for v in story['routes']:
 assert v['story']['chapterComplete'] and v['story']['completionCount']==1
 for q in v['texts']:
  if q['id'] in ('ending','chapter'):
   assert q['dom']==q['text'] and sha(pathlib.Path('_story',v['route']+'-'+q['id']+'.png').read_bytes())==q['frame']['sha256']
ds=story['dawn']['samples']
assert ds and ds[-1]['progress']==1 and all(x['progress']<=y['progress'] for x,y in zip(ds,ds[1:]))
for name,key in [('night','nightFrame'),('dawn','dawnFrame')]:
 assert sha(pathlib.Path('_story',name+'.png').read_bytes())==story['dawn'][key]['sha256']
assert story['dawn']['nightFrame']['sha256']!=story['dawn']['dawnFrame']['sha256']
import re,base64,io,wave
for var,key,h,n in [('scoreBytes','stem','5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953',864000),('suonaBytes','cue','3810c48e0526ec5079bcb569840f398194bee3955c464c40ad7cbee0ad79e7e9',144000)]:
 raw=base64.b64decode(re.search(rb"const "+var.encode()+rb"='([^']+)'",candidate)[1],validate=True)
 assert sha(raw)==h
 with wave.open(io.BytesIO(raw)) as w:assert w.getnframes()==n and w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
r=json.loads(pathlib.Path('_arms/clearance-report.json').read_text())
assert r['pass'] and not r['errors'] and r['final']['triangles']==157116
hist=r['final']['loading']['history']
assert r['final']['loading']['ready'] and [x['n'] for x in hist]==list(range(8))
assert [v['viewport'] for v in r['views']]==[[844,390],[390,844],[667,375]]
rings=[]
for v in r['views']:
 assert len(v['hop'])==16
 for a in [v['idle']]+v['hop']:
  assert a['first'] and a['fit'] and a['enabled']
  rings.extend(a['rings'])
assert len(rings)==102 and all(x['vertices']==153 and x['minZ']>.055 and x['maxY']<-1.02 for x in rings)
assert r['firstOnly']['mode']=='first' and not r['firstOnly']['avatar'] and not r['firstOnly']['l2']['visible']
assert [c['approach'] for c in r['coffin']]==['front','side']
active=[];margins=[]
for c in r['coffin']:
 assert len(c['frames'])==93 and c['frames'][47]['phase']=='asleep' and c['frames'][-1]['phase']=='idle'
 for v in c['frames']:
  if v['phase']=='idle':continue
  x,y,z=v['camera'];bed=v['bed'];dx=x-bed['x'];dy=y-bed['y'];dz=z-bed['z']
  if dy<.75:
   m=min(dx+.35,-.05-dx,.98-abs(dz),dy-.085);assert m>=.065;margins.append(m)
   if dy<.725:assert not v['hands']
  if v['hands']:
   assert set(v['armFit']['groups'])=={0}
   active.extend(v['armFit']['rings'])
assert len(active)==240 and all(x['vertices']==153 and x['minZ']>.055 and x['maxY']<-1.02 for x in active)
assert min(margins)>=.149
report=json.loads(pathlib.Path('_audio/suona-game-report.json').read_text())
assert report['pass'] and not report['errors']
a,d=report['original']['baseline'],report['original']['G']
assert a['triangles']==171970 and d['triangles']==157116 and {k:v for k,v in a.items() if k!='triangles'}=={k:v for k,v in d.items() if k!='triangles'} and len(d['motion'])==8 and len(d['obstacles'])==15 and len(d['coffins'])==6 and len(d['mounds'])==15
v=report['samples'][-1];c=v['cue']
assert c['ready'] and c['playing'] and c['starts']==1 and c['duck']==.55 and c['last']['contact']==v['contact'] and v['energy']>.52 and abs(v['head'])>.1
assert 22<=c['next']-c['last']['time']<=30 and v['score']['zone']=='paper' and v['score']['starts']==1 and v['score']['target']==.42
assert report['restart']['starts']==0 and not report['restart']['playing']
diag=json.loads(pathlib.Path('_offline/offline-diagnostic.json').read_text())
assert not diag['errors'] and diag['origin_stopped'] and diag['response']=={'status':200,'sw':True}
assert diag['expected_scripts']==diag['actual_scripts'] and diag['sentinel']=='kept'
assert diag['cache']['active']==diag['cache']['controller']=='activated'
assert len(diag['cache']['entries'])==1 and diag['cache']['entries'][0]['sha']==sha(candidate)
assert diag['after']['entries'][0]['sha']==sha(candidate)
assert diag['offline_score']['ready'] and diag['offline_score']['context']=='running' and diag['offline_score']['starts']==1 and abs(diag['offline_score']['duration']-36)<=1/24000
assert diag['offline_suona_play']['playing'] and diag['offline_suona_play']['starts']==1
state=diag['state'];assert state['p']['running'] and state['p']['steps']>0 and state['p']['webgl']==2 and state['p']['triangles']==157116
assert state['h']['altar']['image']['ready'] and len(state['h']['extra']['coffins'])==6 and len(state['h']['altar']['oilLamps'])==2
assert {r['kind'] for r in state['set']['records']}=={'girl','horse'}
assert diag['offlineHero']['open'] and diag['offlineHero']['mode']=='first' and diag['offlineHeroSHA']==build['meta']['hero']['portrait_sha']
cross=json.loads(pathlib.Path('_cross/cross-report.json').read_text())
assert cross['pass'] and not cross['errors'] and cross['final']['triangles']==157116
assert len(cross['graves'])==3 and len({v['svg'] for v in cross['graves']})==3
assert cross['bookDuringParade']['open'] and cross['bookAfterGrave']['open']
horse=cross['horse'];assert horse['far']['energy']>.9 and horse['leave']['energy']>.9 and not horse['far']['active'] and horse['cue']['starts']==1
p=cross['parade'][-1]['parade'];assert p['played'] and p['said'] and p['age']<0 and p['nodes']==0 and p['starts']>0 and sum(q['triangles'] for q in p['figures'])==1608 and len(p['figures'])==10
assert not any(q['enabled'] for q in p['figures'])
assert len(cross['parade'])==47 and p['starts']==28
realm=cross['realm'];assert realm['entered'] and realm['unlocked'] and realm['blend']==1 and realm['moon'] and not realm['originalMoon'] and realm['hidden']==1 and realm['wisps']==8 and realm['triangles']==18 and sum(v['triangles'] for v in realm['canopyBatches'])==3072
assert diag['offlineRealm']['blend']==1 and diag['offlineRealm']['moon'] and diag['offlineRealm']['hidden']==1 and diag['offlineRealm']['wisps']==8 and len(diag['offlineParade']['figures'])==10 and diag['offlineParade']['sign']['ready']
for name,key in [('offline-fresh','offlineFrame'),('offline-realm','offlineRealmFrame')]:assert sha(pathlib.Path('_offline',name+'.png').read_bytes())==diag[key]['sha256']
weather=[q['weather'] for q in cross['parade']]
assert max(q['pulse'] for q in weather)>.3 and weather[-1]['pulse']==0 and all(q['before']==q['after'] for q in weather if q['pulse']==0)
assert any(any(b['intensity']>a['intensity'] for b,a in zip(q['before']['lamps'],q['after']['lamps'])) for q in weather if q['pulse']>.3)
assert any(q['before']['paper']!=q['after']['paper'] for q in weather if q['pulse']>.3)
assert any(any(b['y']>a['y'] for b,a in zip(q['before']['flames'],q['after']['flames'])) for q in weather if q['pulse']>.3)
for n,v in cross['frames'].items():assert sha(pathlib.Path('_cross',n+'.png').read_bytes())==v['sha']
target='preview/night-road/index.html';workerpath='preview/night-road/sw.js'
assert actual[target]==P['release']['night_road_sha256']=='3f9f177af7caf51f1d0e6987885adeb7e182334ae64741e0ba99eff68f875292'
assert actual[workerpath]==P['release']['night_road_sw_sha256']=='2de2b9c7d33e75c2c6dc3b2e4d949537768574f720001ebcc438180c1e9e530d'
(site/target).write_bytes(candidate);(site/workerpath).write_bytes(worker)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('百鬼夜行 · GHOST NIGHT FINAL')==1 and h.count('无名图鉴、纸马不息、墓中有灵、阴兵借道 · 万物有灵')==1
h=h.replace('百鬼夜行 · GHOST NIGHT FINAL','阴阳无界 · YIN YANG FINAL').replace('无名图鉴、纸马不息、墓中有灵、阴兵借道 · 万物有灵','阴司仪仗、血月幽冥 · 一门隔阴阳')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'YIN YANG FINAL','night_road_sha256':sha(candidate),'night_road_sw_sha256':sha(worker),'night_road_candidate':'4a819a93a33a57c767dfa34d27159c23017cf036','night_road_ci':49070739791,'night_road_evidence_ci':49070739791,'night_road_artifact':16658301029,'night_road_offline_artifact':16657449856,'night_road_offline_candidate':'4a819a93a33a57c767dfa34d27159c23017cf036','night_road_clearance_artifact':16658127323,'night_road_mobile_artifact':16657742858,'night_road_loading_artifact':16657742858,'night_road_coffin_artifact':16658127323,'night_road_story_artifact':16657627572,'night_road_cross_artifact':16657743116,'night_road_audio_artifact':16658066760,'night_road_parade_artifact':16650637488,'night_road_environment_artifact':16650637488,'night_road_realm_artifact':16657108383,'night_road_triangles':157116}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in actual if files[k]!=actual[k]}=={target,workerpath,hub,meta} and len(files)==25
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('25 files; 21 exact preserved; four scoped files changed')
