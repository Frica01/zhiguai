"""Build only the integrated Night Road; preserve all other published bytes."""
import hashlib,json,pathlib,tarfile,subprocess,os,shutil
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_public_v09');P=json.loads((R/'publication-lock.json').read_text())
assert P['release']['publisher']=='cc74149af69fcb91477bffc443d1aa659a71241f'
assert P['night_road_sha256']=='1db9abe7906307991ab51f89ffcd7b024fedac5a3128cda49586dd7e706e163b'
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==P['release']['stable']
after=json.loads((R/'public-after.json').read_text())
assert after['pass'] and len(after['attempts'][-1]['rows'])==27 and all(x['pass'] for x in after['attempts'][-1]['rows'])
sha=lambda data:hashlib.sha256(data).hexdigest()
site=pathlib.Path('_site');site.mkdir(exist_ok=True);actual={}
with tarfile.open('_accepted_site/staged-site.tar') as t:
 for m in t:
  if m.isdir():continue
  n=m.name.removeprefix('./');assert m.isfile() and n in P['files'] and n not in actual
  data=t.extractfile(m).read();actual[n]=sha(data);assert actual[n]==P['files'][n]
  dest=site/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
assert actual==P['files'] and len(actual)==24
target=site/'preview/night-road/index.html';old=target.read_bytes();pathlib.Path('_baseline-v09.html').write_bytes(old)
assert sha(old)==P['night_road_sha256']
(E/'previous-publication-lock.json').write_text(json.dumps(P))
work=pathlib.Path('preview-release/night-road')
engine=site/'assets/babylon-9.38.1.d7d3bb93f01d.js'
assert sha(engine.read_bytes())=='d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c'
shutil.copyfile(engine,work/'babylon.js')
subprocess.run(['node','patch-v09.cjs'],cwd=work,check=True)
assert (work/'standalone.html').read_bytes()==old
subprocess.run(['node','patch-integration.cjs'],cwd=work,check=True)
subprocess.run(['node','--check','game.js'],cwd=work,check=True)
target.write_bytes((work/'standalone.html').read_bytes())
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()}
assert set(files)==set(actual) and sum(files[k]!=v for k,v in actual.items())==1 and files['preview/night-road/index.html']!=actual['preview/night-road/index.html']
release={**P['release'],'publisher':os.environ['GITHUB_SHA'],'night_road':'V0.10','previous_publisher':P['release']['publisher'],'night_road_sha256':files['preview/night-road/index.html'],'visitor_ci':48589020829,'art_ci':48589028147}
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'preserved':actual,'night_road_sha256':files['preview/night-road/index.html']},indent=2))
for name in ['runtime-regression.json','public-after.json']:shutil.copyfile(R/name,E/('v09-'+name))
print(json.dumps({'preserved':23,'changed':1,'sha256':release['night_road_sha256']}),flush=True)
