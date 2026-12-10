"""Recovery guard for the observed competing branch-based Pages deployment.
No settings changes, no game rebuild. Fail closed on an unrelated publication.
Wait for the *same* release commit's automatic branch deploy to finish, then
prove the public mismatch is the known branch-build failure signature.
"""
import hashlib,json,os,pathlib,subprocess,time,urllib.request,urllib.error,urllib.parse
E=pathlib.Path('preview-evidence');P=json.loads((E/'publication-lock.json').read_text());L=json.loads(pathlib.Path('preview-release/lock.json').read_text())
repo=os.environ['GITHUB_REPOSITORY'];head=os.environ['GITHUB_SHA']
def api(path):
 req=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'ZHIGUAI-preview-recovery'})
 with urllib.request.urlopen(req,timeout=20) as r:return json.load(r)
def same_heads():
 refs=dict((line.split()[1],line.split()[0]) for line in subprocess.check_output(['git','ls-remote','origin','refs/heads/main','refs/heads/release/preview'],text=True).splitlines())
 assert refs['refs/heads/main']==L['stable'] and refs['refs/heads/release/preview']==head,'main/release moved; stop'
same_heads()
deadline=time.monotonic()+180
while True:
 runs=api('/actions/runs?head_sha='+head+'&per_page=30')['workflow_runs']
 matches=[r for r in runs if r['name']=='pages build and deployment' and r['head_sha']==head and r['head_branch']=='release/preview']
 if len(matches)==1 and matches[0]['status']=='completed':break
 if time.monotonic()>=deadline:raise SystemExit('Cannot establish same-commit automatic Pages completion')
 time.sleep(5)
r=matches[0];assert r['conclusion']=='success',r['conclusion']
jobs=api('/actions/runs/'+str(r['id'])+'/jobs?per_page=100')['jobs']
assert any(j['name']=='deploy' and j['conclusion']=='success' for j in jobs)
same_heads()
# Independently probe the exact failure signature already observed after
# automatic publication on this same fixed release branch.
base='https://frica01.github.io/zhiguai/'
def probe(path):
 req=urllib.request.Request(base+path,headers={'User-Agent':'ZHIGUAI-preview-recovery','Accept-Encoding':'identity','Cache-Control':'no-cache'})
 try:
  with urllib.request.urlopen(req,timeout=12) as response:
   u=urllib.parse.urlparse(response.url)
   assert u.scheme=='https' and u.hostname=='frica01.github.io' and u.path=='/zhiguai/'+path
   return {'status':response.status,'sha256':hashlib.sha256(response.read()).hexdigest()}
 except urllib.error.HTTPError as e:return {'status':e.code}
old=json.loads((E/'previous-publication-lock.json').read_text())['files']
paths=[k for k in old if not k.endswith('.nojekyll')]
rows={k:probe(k) for k in paths}
known='91fe082a88b2cf4804f7001a6e4dba512d3e66c39cb62f6dd293dd6a462c26be'
old_ok=all(rows[k].get('status')==200 and rows[k].get('sha256')==old[k] for k in paths)
known_bad=rows['index.html'].get('sha256')==known and all(rows[k].get('status')==404 for k in paths if k!='index.html')
result={'head':head,'automatic_run':r['id'],'automatic_deploy_jobs':[j['id'] for j in jobs if j['name']=='deploy'],'old_site_exact':old_ok,'known_automatic_failure':known_bad,'observed':rows,'preserved':P['preserved'],'moon_files':P['moon_files']}
(E/'recovery-before.json').write_text(json.dumps(result,indent=2))
print(json.dumps({'automatic_run':r['id'],'old_site_exact':old_ok,'known_automatic_failure':known_bad,'observed':rows},indent=2))
assert old_ok or known_bad,'public site differs from both previous publication and known automatic branch failure; do not overwrite'
same_heads()
