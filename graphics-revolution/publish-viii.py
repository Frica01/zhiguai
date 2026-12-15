import pathlib,json,hashlib,tarfile,subprocess,os,shutil,math
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
load=lambda p:json.loads(p.read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
P=load(R/'_previous_public/publication-lock.json');after=load(R/'_previous_public/public-after.json')
assert P['release']['publisher']=='786187004363309e2a2c3461214fee26455267f3' and P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert after['pass'] and len(after['attempts'][-1]['rows'])==32 and all(x['pass'] for x in after['attempts'][-1]['rows'])
assert load(E/'pages-mode.json')['build_type']=='workflow'
def remote(ref):return subprocess.check_output(['git','ls-remote','origin','refs/heads/'+ref],text=True).split()[0]
assert remote('main')==P['release']['stable'] and remote('release/preview')==os.environ['GITHUB_SHA']
old=P['files'];site=R/'_site';site.mkdir(exist_ok=True);actual={}
with tarfile.open(R/'_previous_site/artifact.tar') as t:
 for m in t:
  if m.isdir():continue
  n=m.name.removeprefix('./');assert m.isfile() and n in old and n not in actual
  data=t.extractfile(m).read();actual[n]=sha(data);assert actual[n]==old[n]
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
for n,h in old.items():
 if n not in actual:
  assert pathlib.PurePosixPath(n).name=='.nojekyll' and h==sha(b'')
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b'');actual[n]=h
assert actual==old and len(old)==28
(E/'previous-publication-lock.json').write_text(json.dumps(P))
assert b'previewPath' in (site/'sw.js').read_bytes()
B=R/'_accepted_viii';g=load(B/'build-report.json');a=load(B/'browser-report.json');html=(B/'VIII.html').read_bytes()
assert g['base_sha256']==old['preview/graphics/vii.html']=='18782cfebe848765b89b00557c29dc521dc234385c10b2ff7334c85ea77b12d7'
assert sha(html)==g['sha256']=='d0e76a1dc7f863cb1aabd46034dab9909e2c861ad83dcfc84e084a4805976d43' and len(html)==g['bytes']==853599
assert g['triangles']==29488 and g['unchanged_batches']==22 and g['portrait_unchanged'] and g['lanterns']==8 and g['lantern_vertices']==6664 and g['smoke_points']==12
assert a['pass'] and not a['errors'] and not a['external']
assert a['baseline']['sceneTriangles']==a['mobile']['sceneTriangles']==29488 and a['baseline']['meshBatches']==a['mobile']['meshBatches']==22 and a['mobile']['viewport']==[844,390]
assert len(a['frames'])==5 and all(f['enabled'] and f['smoke']==12 and len(f['angles'])==8 and len(f['smokePositions'])==36 for f in a['frames'])
assert max(abs(v) for f in a['frames'] for v in f['angles'])<=.0251 and a['frames'][0]['smokePositions']!=a['frames'][-1]['smokePositions']
assert a['reduced_motion']=={'enabled':False,'smoke':0,'angles':[0]*8,'smokePositions':[]}
assert a['audio_on']['state']=='running' and a['audio_on']['sources']==2 and a['audio_on']['listener'] and not a['audio_on']['error']
assert a['audio_off']['state']=='suspended' and not a['audio_off']['wanted']
assert 'Noto Sans CJK SC' in (B/'font.txt').read_text()
dest=site/'preview/graphics/viii.html';assert not dest.exists();dest.write_bytes(html)
hub=site/'preview/index.html';h=hub.read_text();assert h.count('</main>')==1 and 'graphics/viii.html' not in h
h=h.replace('</main>','<a id="graphics-viii-preview" href="graphics/viii.html"><strong>万籁有灵 · Three.js VIII</strong><span>香烟袅袅、灯影轻曳、空间声与极简界面 · 独立义庄实验</span></a></main>')
hub.write_text(h)
release=dict(P['release']);release.update(publisher=os.environ['GITHUB_SHA'],previous_publisher=P['release']['publisher'],graphics_viii_candidate='c01ba1c67bfdbe4f1763ccbfc95c9fde2f1a760d',graphics_viii_run=49198499035,graphics_viii_artifact=16711765725,graphics_viii_sha256=sha(html))
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
changes={'preview/index.html','preview/release.json'}
assert len(files)==29 and set(files)-set(old)=={'preview/graphics/viii.html'} and not set(old)-set(files)
assert {k for k in old if files[k]!=old[k]}==changes
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:old[k] for k in old if k not in changes}},indent=2))
(E/'accepted-viii.json').write_text(json.dumps({'build':g,'max_angle_degrees':math.degrees(max(abs(v) for f in a['frames'] for v in f['angles'])),'audio_on':a['audio_on'],'audio_off':a['audio_off'],'source_run':49198499035,'visual_review':'five screenshots reviewed, Chinese and HUD clear; smoke extremely subtle; static shadow approximation, actual listening and physical phone FPS not established'},indent=2))
print('29 site files; 26 prior files byte-preserved; exact VIII; no repeat WebGL CI')


# RETURN VIII reconstruction: preserve the previously published VIII site.
# Reproduce the exact prior release metadata before adding this independent preview.
release_path=site/'preview/release.json'
prior_release=dict(release)
prior_release['publisher']='aa80f5cf6b19da53b7a8ada8e7c0a67e60dfaf4c'
release_path.write_text(json.dumps(prior_release,ensure_ascii=False,indent=2))
prior_files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert len(prior_files)==29
(E/'previous-publication-lock.json').write_text(json.dumps({'release':prior_release,'files':prior_files}))
src=R/'preview-release/night-road/baseline-v07'
engine=b''.join(p.read_bytes() for p in sorted((R/'vendor/babylon').glob('part-*.txt')))
assert len(engine)==8963369
assert sha(engine).startswith('d7d3bb93f01d')
game=(src/'game.js').read_text()
def replace(a,b):
 global game
 assert game.count(a)==1,a[:100]
 game=game.replace(a,b)
replace("const moss=mat('dark grass','#3d4b43');const pine=mat('pine needles','#253c37');","const moss=mat('dark grass','#4d6855');const pine=mat('pine needles','#355247');")
replace("scene.clearColor=new B.Color4(.018,.032,.047,1);scene.fogMode=B.Scene.FOGMODE_EXP2;scene.fogDensity=.017;scene.fogColor=new B.Color3(.032,.045,.059);scene.ambientColor=new B.Color3(.16,.21,.24);","scene.clearColor=new B.Color4(.026,.036,.040,1);scene.fogMode=B.Scene.FOGMODE_EXP2;scene.fogDensity=.016;scene.fogColor=new B.Color3(.038,.053,.053);scene.ambientColor=new B.Color3(.17,.23,.22);")
replace("tree(-8.0,22,11,false);","tree(-8.0,22,11,false);for(const [tx,tz,th] of [[-10,18,14],[10,39,15],[-12,74,16],[11,103,15]]){tree(tx,tz,th,false);tree(tx+1.8,tz-1.3,th*.82,true);}")
replace("q.material=rock;staticMeshes.push(q);if(w>1.1)solids.push({x,z,r:w*.4});}","q.material=rock;staticMeshes.push(q);let cap=ell('moss cap',x+range(-.06,.06),height(x,z)+h*.42,z+range(-.06,.06),w*.74,h*.18,w*.56,moss,5);staticMeshes.push(cap);if(w>1.1)solids.push({x,z,r:w*.4});}for(const [rx,rz,rw,rh] of [[path(18)+4.8,18,2.4,1.1],[path(46)-5.1,46,2.8,1.35],[path(88)+5.6,88,3.0,1.4]]){let q=B.MeshBuilder.CreatePolyhedron('hero mossy boulder',{type:2,size:1},scene);q.position=V(rx,height(rx,rz)+rh*.22,rz);q.scaling=V(rw,rh,rw*.82);q.rotation=V(.08,range(0,6.28),-.06);q.material=rock;staticMeshes.push(q);staticMeshes.push(ell('hero moss cap',rx,height(rx,rz)+rh*.56,rz,rw*.82,rh*.22,rw*.64,moss,6));solids.push({x:rx,z:rz,r:rw*.42});}")
page=(src/'index.html').read_text().replace('华夏志怪 · 荒山夜路','华夏志怪 · 天然造化').replace('華夏志怪 · 独立场景实验 · V0.7 · 官服有魂','華夏志怪 · RETURN VIII RECONSTRUCTION').replace('<h1>荒山夜路</h1>','<h1>天然造化</h1>').replace('睁开眼睛','步入古道')
dest=site/'preview/return-viii';dest.mkdir()
(dest/'index.html').write_text(page)
(dest/'game.js').write_text(game)
(dest/'babylon.js').write_bytes(engine)
subprocess.run(['node','--check',str(dest/'game.js')],check=True)
hub.write_text(hub.read_text().replace('</main>','<a id="return-viii-preview" href="return-viii/"><strong>天然造化 · RETURN VIII 重建试玩</strong><span>古道、苔岩、古树 · 独立室外恢复候选</span></a></main>'))
release=dict(prior_release);release.update(publisher=os.environ['GITHUB_SHA'],previous_publisher=prior_release['publisher'],return_viii='reconstruction-preview',return_viii_source_sha256=sha(game.encode()))
release_path.write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert set(files)-set(prior_files)=={'preview/return-viii/index.html','preview/return-viii/game.js','preview/return-viii/babylon.js'}
assert {k for k in prior_files if files[k]!=prior_files[k]}=={'preview/index.html','preview/release.json'}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:v for k,v in prior_files.items() if k not in ('preview/index.html','preview/release.json')}},indent=2))
print('RETURN VIII reconstruction preview packaged; 27 prior files preserved')
