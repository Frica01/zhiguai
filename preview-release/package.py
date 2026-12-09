"""Fixed-route Pages publishing. No main merge, no candidate rebuild.
Only the deployed root SW gets a narrowly scoped routing repair."""
import hashlib,json,os,pathlib,tarfile,shutil,subprocess
R=pathlib.Path.cwd();E=R/'preview-evidence';E.mkdir(exist_ok=True)
L=json.loads((R/'preview-release/lock.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]==L['stable'],'main moved; require fresh official lock'
site=R/'_site';site.mkdir(exist_ok=True)
with tarfile.open(R/'_official/artifact.tar') as t:
 actual={}
 for m in t:
  if m.isdir():continue
  assert m.isfile() and not m.issym() and not m.islnk(),m.name
  name=m.name.removeprefix('./')
  assert name in L['root'] and name not in actual,m.name
  data=t.extractfile(m).read();actual[name]=sha(data)
  assert actual[name]==L['root'][name],name
  dest=site/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 assert actual==L['root']
preview=R/'_candidate';assert {p.relative_to(preview).as_posix() for p in preview.rglob('*') if p.is_file()}==set(L['preview'])
for name,h in L['preview'].items():
 p=preview/name;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,name
 dest=site/'preview'/'paper'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
assert json.loads((preview/'version.json').read_bytes())['candidate']==L['candidate']
moon=R/'_moon';assert {p.relative_to(moon).as_posix() for p in moon.rglob('*') if p.is_file()}==set(L['moon']['files'])
for name,h in L['moon']['files'].items():
 p=moon/name;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,name
 dest=site/'preview'/'moon'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
shutil.copyfile(R/'preview-release/hub.html',site/'preview/index.html')
# The original production worker serves cached index.html for EVERY in-scope navigation.
# Exclude preview subtree only, preserve all old official cache keys and file list.
p=site/'sw.js';old=p.read_text()
anchor="if(e.request.mode==='navigate')"
assert old.count(anchor)==1
new=old.replace(anchor,"const previewPath=new URL('preview/',self.registration.scope).pathname;if(u.pathname===previewPath.slice(0,-1)||u.pathname.startsWith(previewPath))return;"+anchor)
# Existing clients adopt the updated worker after the original install cache promise succeeds.
new+="\nself.addEventListener('install',e=>e.waitUntil(self.skipWaiting()));\n"
p.write_text(new)
# Keep the original exact worker in evidence only, not publicly exposed.
(E/'stable-original-sw.js').write_text(old)
(E/'published-sw.js').write_text(new)
release={'publisher':os.environ['GITHUB_SHA'],'stable':L['stable'],'stable_ci':L['stableRun'],'candidate':L['candidate'],'candidate_ci':L['candidateRun'],'channel':'preview','fixed_path':'/zhiguai/preview/','main_merged':False,'moon':L['moon']['candidate'],'moon_ci':L['moon']['run'],'channels':{'moon':'moon/','paper':'paper/'},'source_rights':'Historical 1922 plates are public-domain in the United States per Project Gutenberg #15250; applicability outside the United States has not been independently established. Other source records: ASSET-SOURCES.json. Preview is not the formal release.'}
(site/'preview/paper/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n')
(site/'preview/release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n')
files={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()}
assert all(files[k]==v for k,v in L['root'].items() if k!='sw.js')
assert all(files['preview/paper/'+k]==v for k,v in L['preview'].items())
assert all(files['preview/moon/'+k]==v for k,v in L['moon']['files'].items())
(E/'publication-lock.json').write_text(json.dumps({'release':release,'files':files,'original_root':L['root']},indent=2))
print(json.dumps({'stable_files_unchanged':len(L['root'])-1,'preview_files_exact':len(L['preview']),'sw_only_change':True,'files':files},indent=2))
