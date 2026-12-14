import pathlib,json,hashlib,os,subprocess,shutil
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
load=lambda p:json.loads(p.read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
VI=R/'_accepted_vi';VII=R/'_accepted_vii'
a=load(VI/'graphics-browser.json');b=load(VII/'browser-report.json');g=load(VII/'report.json')
assert a['pass_'] and not a['errors'] and not a['external_requests'] and a['v_iv_return']
assert a['active_materials']==['brick','darkwood','lacquer','lantern','wood'] and a['vi']['lighting']['materialVariants']==5
assert a['vi']['sceneTriangles']==27640 and a['mobile']['viewport']==[844,390]
assert [v['changed_pixels_gt3'] for v in a['ab']]==[160682,158900,137158,192825]
assert all(v['restore_pixels_gt3']==0 for v in a['ab'])
assert load(VI/'public-before.json')['pass']
assert b['pass'] and not b['errors'] and not b['external'] and b['changed_pixels']==3977 and b['restored_pixels']==0
assert [b['reports'][k]['sceneTriangles'] for k in ('A','B','A2')]==[27640,29488,27640]
assert g['triangles']==29488 and g['baseline_triangles']==27640 and g['unchanged_batches']==20 and g['changed_batches']==['gold|True']
assert sha((VII/'VI.html').read_bytes())=='7c660672420f21659decd6ab81e394a19d7cacf0d85047eae5df8affa27ef000'
assert sha((VII/'VII.html').read_bytes())=='18782cfebe848765b89b00557c29dc521dc234385c10b2ff7334c85ea77b12d7'
# Run only the original deterministic packing and its whole-site byte gates, not WebGL CI.
subprocess.run(['python','graphics-revolution/package.py'],check=True)
site=R/'_site';lock=load(E/'publication-lock.json');stage=load(VI/'publication-lock.json')
assert stage['release']['publisher']=='e008c558ec1f8178fe770f6d400639756507c2d5'
assert {k:v for k,v in lock['files'].items() if k!='preview/release.json'}=={k:v for k,v in stage['files'].items() if k!='preview/release.json'}
assert (site/'preview/graphics/index.html').read_bytes()==(VII/'VI.html').read_bytes()
dest=site/'preview/graphics/vii.html';assert not dest.exists();shutil.copyfile(VII/'VII.html',dest)
hub=site/'preview/index.html';h=hub.read_text();assert h.count('</main>')==1 and 'graphics/vii.html' not in h
h=h.replace('</main>','<a id="graphics-vii-preview" href="graphics/vii.html"><strong>虚实相生 · Three.js VII</strong><span>真实器物参考 · 双耳三足铜香炉 · 独立义庄实验</span></a></main>')
hub.write_text(h)
release=lock['release'];release.update(graphics_vi_candidate='e008c558ec1f8178fe770f6d400639756507c2d5',graphics_vi_run=49196427607,graphics_vi_artifact=16710861422,graphics_vii_candidate='e4db1a444e10736d08710258458a92b028a8f404',graphics_vii_run=49196702905,graphics_vii_artifact=16710477979,graphics_vii_sha256=sha(dest.read_bytes()))
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
old=load(E/'previous-publication-lock.json')['files'];changes={'preview/index.html','preview/release.json'}
assert len(old)==25 and len(files)==28
assert set(files)-set(old)=={'preview/graphics/index.html','preview/graphics/v.html','preview/graphics/vii.html'} and not set(old)-set(files)
assert {k for k in old if old[k]!=files[k]}==changes
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:old[k] for k in old if k not in changes}},indent=2))
(E/'accepted-graphics.json').write_text(json.dumps({'vi':a['ab'],'vii':g,'vii_pixel_change':b['changed_pixels'],'reused_runs':[49196427607,49196702905],'visual_review':'20 actual screenshots independently reviewed; material and censer improvement accepted for experimental preview; Chinese CI fonts unavailable; altar HUD partly covers censer; physical GPU performance unverified'},indent=2))
print('28 site files, 23 previous files byte-preserved, V/VI/VII exact accepted source; no repeated WebGL CI')
