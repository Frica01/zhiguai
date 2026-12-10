"""Preview-only publication from last successful whole-site archive.
Preserve every non-moon byte except the fixed hub index/release metadata.
No official rebuild, no game rebuild, no SW edits."""
import hashlib,json,os,pathlib,tarfile,shutil,subprocess
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
L=json.loads((R/'preview-release/lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==L['stable'],'main moved'
prior=json.loads((R/'_previous_evidence/publication-lock.json').read_text())
assert prior['release']['publisher']==L['previousPublication']['publisher']
assert prior['release']['stable']==L['stable']
assert json.loads((R/'_previous_evidence/public-after.json').read_text())['pass'] is True
old=prior['files']
site=R/'_site';site.mkdir(exist_ok=True)
actual={}
with tarfile.open(R/'_previous/artifact.tar') as t:
 for m in t:
  if m.isdir():continue
  name=m.name.removeprefix('./')
  assert m.isfile() and not m.issym() and not m.islnk() and name in old and name not in actual,name
  data=t.extractfile(m).read();actual[name]=sha(data)
  assert actual[name]==old[name],name
  dest=site/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
# Pages upload tar can omit hidden files. Reconstruct only known empty
# .nojekyll sentinels; all other missing files are hard failures.
missing=set(old)-set(actual)
allowed={k for k,v in old.items() if pathlib.PurePosixPath(k).name=='.nojekyll' and v==sha(b'')}
print(json.dumps({'missing_from_previous_tar':sorted(missing),'allowed_empty_markers':sorted(allowed)}),flush=True)
assert missing<=allowed,sorted(missing-allowed)
for name in sorted(missing):
 dest=site/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b'');actual[name]=sha(b'')
assert actual==old
assert all(old[k]==v for k,v in L['root'].items() if k!='sw.js')
assert all(old['preview/paper/'+k]==v for k,v in L['preview'].items())
# Prior published SW is frozen, not repatched. Preserve root and every paper file incl release.json.
assert b"previewPath" in (site/'sw.js').read_bytes()
(E/'previous-publication-lock.json').write_text(json.dumps(prior,indent=2))
moon=R/'_moon';ev=R/'_moon_evidence'
receipt=json.loads((ev/'receipt.json').read_text())
expected=receipt['files']
names={p.relative_to(moon).as_posix() for p in moon.rglob('*') if p.is_file()}
assert len(names)==7 and names==set(expected),names
assert expected==L['moon']['files']
assert expected['assets/game.0b11a3f1a215.js']==L['moon']['gameSha256']
assert {p.relative_to(moon).as_posix():sha(p.read_bytes()) for p in moon.rglob('*') if p.is_file()}==expected
assert receipt['photo_sha256']==L['moon']['photoSha256'] and sha((ev/'reference.png').read_bytes())==L['moon']['photoSha256']
assert receipt['license']=='CC0' and receipt['model_replacement']=='rejected at one-round fit gate'
assert receipt['only_runtime_change']=='renderLore insertion; reversible exact text equality' and receipt['voice_static_guardian_exact']
regression=json.loads((R/'_regression/soft-chapters/test-results.json').read_text())
assert len(regression['checks'])==263 and all(c['pass'] for c in regression['checks']) and regression['errors']==[]
samples=json.loads((R/'_regression/soft-chapters/rebirth-moon-samples.json').read_text())
assert all(samples[k]['triangles']==49984 and samples[k]['meshes']==428 for k in ('geometry','geometryAfter'))
shutil.rmtree(site/'preview/moon')
for name in sorted(names):
 p=moon/name;assert p.is_file() and not p.is_symlink()
 dest=site/'preview/moon'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
shutil.copyfile(R/'preview-release/hub.html',site/'preview/index.html')
release={**prior['release'],'publisher':os.environ['GITHUB_SHA'],'moon':L['moon']['candidate'],'moon_ci':L['moon']['run'],'moon_artifact':L['moon']['artifact'],'moon_label':'金鸡有灵 FINAL','previous_publisher':L['previousPublication']['publisher']}
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n')
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()}
mutable=lambda k:k.startswith('preview/moon/') or k in ('preview/index.html','preview/release.json')
assert {k:v for k,v in old.items() if not mutable(k)}=={k:v for k,v in files.items() if not mutable(k)}
assert {k.removeprefix('preview/moon/'):v for k,v in files.items() if k.startswith('preview/moon/')}==expected
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'original_root':L['root'],'moon_files':expected,'preserved':{k:v for k,v in old.items() if not mutable(k)}},ensure_ascii=False,indent=2))
print(json.dumps({'prior_files':len(old),'new_files':len(files),'preserved_files':sum(not mutable(k) for k in old),'moon_exact':len(expected),'files':files},indent=2))
