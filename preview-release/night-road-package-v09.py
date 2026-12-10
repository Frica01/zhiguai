"""Independent Night Road preview; preserve every previously published byte."""
import hashlib,json,os,pathlib,tarfile,shutil,subprocess
R=pathlib.Path.cwd(); E=R/'preview-evidence'; E.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
prior=json.loads((R/'_previous_evidence/publication-lock.json').read_text())
assert prior['release']['publisher']=='8810cff73d421ca22130f2e4f67f110e050d098f'
assert prior['release']['stable']=='e72da1ba33d0ac8bdd0d96ffd52530d94262656e'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==prior['release']['stable']
verified=json.loads((R/'_previous_evidence/public-after.json').read_text())
assert verified['pass'] is True and len(verified['attempts'][-1]['rows'])==25
old=prior['files']; assert len(old)==23
site=R/'_site'; site.mkdir(exist_ok=True); actual={}
with tarfile.open(R/'_previous/artifact.tar') as t:
 for m in t:
  if m.isdir():continue
  name=m.name.removeprefix('./')
  assert m.isfile() and not m.issym() and not m.islnk() and name in old and name not in actual,name
  data=t.extractfile(m).read();actual[name]=sha(data);assert actual[name]==old[name],name
  dest=site/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
missing=set(old)-set(actual)
allowed={k for k,v in old.items() if pathlib.PurePosixPath(k).name=='.nojekyll' and v==sha(b'')}
assert missing<=allowed
for name in sorted(missing):
 dest=site/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b'');actual[name]=sha(b'')
assert actual==old
assert b'previewPath' in (site/'sw.js').read_bytes()
(E/'previous-publication-lock.json').write_text(json.dumps(prior,indent=2))
work=R/'preview-release/night-road'
engine=site/'assets/babylon-9.38.1.d7d3bb93f01d.js'
assert sha(engine.read_bytes())=='d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c'
shutil.copyfile(engine,work/'babylon.js')
subprocess.run(['node','patch-v08.cjs'],cwd=work,check=True)
subprocess.run(['node','--check','game.js'],cwd=work,check=True)
assert sha((work/'game.js').read_bytes())=='4d4f4fc13b2f8dba01f8a711e21a4d1e213b3f021d10178fa4bb98aab2914162'
html=(work/'standalone.html').read_bytes()
assert sha(html)=='9f20130d9c3fe90892eb6727382c9722ae13c9cd35828a6f14ccc608d3db7b2b'
target=site/'preview/night-road/index.html'; target.parent.mkdir(parents=True,exist_ok=True); before=target.read_bytes() if target.exists() else None
if before is not None: assert before==html
(E/'baseline-v08.html').write_bytes(html)
subprocess.run(['node','patch-v09.cjs'],cwd=work,check=True)
subprocess.run(['node','--check','game.js'],cwd=work,check=True)
html=(work/'standalone.html').read_bytes();target.write_bytes(html)
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()}
assert all(files[k]==v for k,v in old.items() if k!='preview/night-road/index.html') and set(files)-set(old)<={'preview/night-road/index.html'}
release={**prior['release'],'publisher':os.environ['GITHUB_SHA'],'night_road':'V0.9','night_road_path':'preview/night-road/','night_road_sha256':sha(html),'previous_publisher':prior['release']['publisher']}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':old,'night_road_sha256':sha(html)},ensure_ascii=False,indent=2))
print(json.dumps({'preserved_files':len(old),'new_files':len(files),'night_road_sha256':sha(html)}),flush=True)
