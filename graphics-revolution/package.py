import hashlib,json,pathlib,tarfile,subprocess,os,shutil,re
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
P=json.loads((R/'_previous_public/publication-lock.json').read_text())
after=json.loads((R/'_previous_public/public-after.json').read_text())
assert P['release']['publisher']=='301e954c0334453bc241e2c541522517914a7c87'
assert P['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert after['pass'] and all(x['pass'] for x in after['attempts'][-1]['rows'])
assert json.loads((E/'pages-mode.json').read_text())['build_type']=='workflow'
def remote(ref):return subprocess.check_output(['git','ls-remote','origin','refs/heads/'+ref],text=True).split()[0]
assert remote('main')==P['release']['stable']
assert remote('release/preview')==(os.environ['GITHUB_SHA'] if os.environ['GITHUB_REF']=='refs/heads/release/preview' else P['release']['publisher'])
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
assert actual==old and len(old)==25
(E/'previous-publication-lock.json').write_text(json.dumps(P))
assert b'previewPath' in (site/'sw.js').read_bytes()
g=site/'preview/graphics';g.mkdir()
src=R/'graphics-revolution/Three-V-offline.html';v=src.read_bytes()
assert len(v)==841854 and sha(v)=='9e9f711413cb82b92ff44829ce87bec50f640b1ac829eb66b9071125c050f0e3'
shutil.copyfile(src,g/'v.html')
subprocess.run(['python','graphics-revolution/build-vi.py',str(src),str(g/'index.html')],check=True)
vi=(g/'index.html').read_bytes()
assert len(vi)==844592 and sha(vi)=='7c660672420f21659decd6ab81e394a19d7cacf0d85047eae5df8affa27ef000'
a,b=[re.findall(rb'<script>(.*?)</script>',x,re.S) for x in [v,vi]]
assert len(a)==len(b)==6 and a[1]==b[1] and a[2]==b[2]
for j,s in enumerate(b):
 f=E/('script-'+str(j)+'.js');f.write_bytes(s);subprocess.run(['node','--check',str(f)],check=True);f.unlink()
hub=site/'preview/index.html';h=hub.read_text();assert h.count('</main>')==1 and 'graphics/' not in h
h=h.replace('</main>','<a id="graphics-preview" href="graphics/"><strong>万物有质 · Three.js 美术实验</strong><span>独立义庄 · VI 材质 / V 烛影对照 · 非完整游戏</span></a></main>')
hub.write_text(h)
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'previous_publisher':P['release']['publisher'],'graphics_engine':'Three.js R180','graphics_v_sha256':sha(v),'graphics_vi_sha256':sha(vi),'graphics_status':'experimental micro-scene'}
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2))
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
changed={'preview/index.html','preview/release.json'}
assert set(files)-set(old)=={'preview/graphics/index.html','preview/graphics/v.html'} and not set(old)-set(files)
assert {k for k in old if old[k]!=files[k]}==changed
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':{k:old[k] for k in old if k not in changed}},indent=2))
print('25 previous files, 23 byte-preserved, 2 hub metadata changes, 2 new graphics files')
