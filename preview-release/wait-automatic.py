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
artifacts=api('/actions/runs/'+str(r['id'])+'/artifacts?per_page=100')['artifacts']
artifacts=[a for a in artifacts if a['name']=='github-pages' and not a['expired']]
assert len(artifacts)==1,'missing precise automatic Pages artifact'
a=artifacts[0]
(E/'automatic-run.json').write_text(json.dumps({'head':head,'run':r['id'],'artifact':a['id'],'digest':a.get('digest'),'deploy_jobs':[j['id'] for j in jobs if j['name']=='deploy']},indent=2))
with open(os.environ['GITHUB_OUTPUT'],'a') as f:
 f.write('run_id='+str(r['id'])+'\nartifact_id='+str(a['id'])+'\n')
