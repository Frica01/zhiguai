import pathlib,json,hashlib,tarfile,subprocess,os
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_previous_public');P=json.loads((R/'publication-lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert P['release']['publisher']=='183218d5028d7a42694979a6dda6ae54efaa4a48'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
ref=subprocess.check_output(['git','ls-remote','origin','refs/heads/release/preview'],text=True).split()[0]
assert ref==('183218d5028d7a42694979a6dda6ae54efaa4a48' if os.environ['GITHUB_REF']!='refs/heads/release/preview' else os.environ['GITHUB_SHA'])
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
assert sha(candidate)=='1cf925e875526cd55abac05f8a21515afee076287f353d5c0dfa0bfbc87b6cd9'
assert (B/'site/preview/night-road/index.html').read_bytes()==candidate
worker=(B/'site/preview/night-road/sw.js').read_bytes()
assert sha(worker)=='c6e1b36a3ecb309a55a551087c38834b8a4f0ad669fac8c78a14c868a101fa78'
assert ("const EXPECTED='"+sha(candidate)+"'").encode() in worker
build=json.loads((B/'build.json').read_text())
assert build['C']==build['G']==sha(candidate) and build['sw']==sha(worker) and build['merge_edits']==17 and build['expected_triangles']==171970
report=json.loads((B/'report.json').read_text())
assert report['pass'] and not report['errors']
a,d=report['rows']['baseline'],report['rows']['G']
assert a['motion']==d['motion'] and len(a['motion'])==24 and a['obstacles']==d['obstacles'] and len(a['obstacles'])==15 and a['coffins']==d['coffins'] and len(a['coffins'])==6 and a['mounds']==d['mounds'] and len(a['mounds'])==15
assert a['p']['triangles']==171910 and d['p']['triangles']==171970 and d['p']['webgl']==2
assert len(report['gazes'])==15 and all(abs(x['actual']['head']-x['target'])<.08 and abs(x['actual']['head'])<=.78 for x in report['gazes'])
import math
frames=report['contacts']; assert len(frames)==104 and len({tuple(x['root']) for x in frames})==1
assert sum(x['rider']['contactDistance'] is not None and math.dist(x['rider']['tip'],x['rider']['rump'])<.025 for x in frames)==4 and max(x['rider']['impact'] for x in frames)>.8
assert report['pcm']['samples']==27599 and .03<report['pcm']['rms']<.5 and {x['id'] for x in report['graves']}=={0,5,10}
assert report['reset']['triangles']==171970 and report['reset']['steps']==0
diag=json.loads((B/'offline-diagnostic.json').read_text())
assert not diag['errors'] and diag['origin_stopped'] and diag['response']=={'status':200,'sw':True}
assert diag['expected_scripts']==diag['actual_scripts'] and diag['sentinel']=='kept'
assert diag['cache']['active']==diag['cache']['controller']=='activated'
assert len(diag['cache']['entries'])==1 and diag['cache']['entries'][0]['sha']==sha(candidate)
state=diag['state'];assert state['p']['running'] and state['p']['steps']>0 and state['p']['webgl']==2 and state['p']['triangles']==171970
assert state['h']['altar']['image']['ready'] and len(state['h']['extra']['coffins'])==6 and len(state['h']['altar']['oilLamps'])==2
assert {r['kind'] for r in state['set']['records']}=={'girl','horse'}
target='preview/night-road/index.html';workerpath='preview/night-road/sw.js'
assert actual[target]==P['release']['night_road_sha256']=='2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207'
assert actual[workerpath]==P['release']['night_road_sw_sha256']=='6b4864621c20e3b2b24ba8dd019a7a38df8edcb8c67bf2a6de19f09e5a2f555c'
(site/target).write_bytes(candidate);(site/workerpath).write_bytes(worker)
hub='preview/index.html';h=(site/hub).read_text()
assert h.count('浑然天成 · PAPER ART REBIRTH FINAL')==1 and h.count('纸童、纸女与纸马，夜路第一章，无损几何与离线启动')==1
h=h.replace('浑然天成 · PAPER ART REBIRTH FINAL','万物有异 · LIVING DETAILS II FINAL').replace('纸童、纸女与纸马，夜路第一章，无损几何与离线启动','纸马奔腾、众目追视、碑中有话、棺中好梦 · 夜路第一章')
(site/hub).write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'night_road':'LIVING DETAILS II FINAL','night_road_sha256':sha(candidate),'night_road_sw_sha256':sha(worker),'night_road_candidate':'8d18519f4914be475f422bbb1a96ca0c43a40e13','night_road_ci':48848197489,'night_road_evidence_ci':48848197489,'night_road_artifact':16556079163,'night_road_offline_artifact':16556079163,'night_road_offline_candidate':'8d18519f4914be475f422bbb1a96ca0c43a40e13'}
meta='preview/release.json';(site/meta).write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)==set(actual) and {k for k in actual if files[k]!=actual[k]}=={target,workerpath,hub,meta} and len(files)==25
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':sha(candidate)},indent=2))
print('25 files; 21 exact preserved; four scoped files changed')
