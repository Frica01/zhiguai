"""Compare the actual same-commit automatic Pages package against public bytes.
Recovery is permitted only for the exact old site or proven competing branch build.
"""
import hashlib,json,os,pathlib,subprocess,tarfile,urllib.request,urllib.error,urllib.parse
E=pathlib.Path('preview-evidence');P=json.loads((E/'publication-lock.json').read_text());L=json.loads(pathlib.Path('preview-release/lock.json').read_text())
A=json.loads((E/'automatic-run.json').read_text());head=os.environ['GITHUB_SHA']
assert A['head']==head
refs=dict((line.split()[1],line.split()[0]) for line in subprocess.check_output(['git','ls-remote','origin','refs/heads/main','refs/heads/release/preview'],text=True).splitlines())
assert refs['refs/heads/main']==L['stable'] and refs['refs/heads/release/preview']==head
old=json.loads((E/'previous-publication-lock.json').read_text())['files']
paths=[k for k in old if not k.endswith('.nojekyll')]
auto={}
with tarfile.open('_automatic/artifact.tar') as t:
 for m in t:
  k=m.name.removeprefix('./')
  if k in paths:
   assert m.isfile() and not m.issym() and not m.islnk() and k not in auto,k
   auto[k]=hashlib.sha256(t.extractfile(m).read()).hexdigest()
assert 'index.html' in auto,'automatic archive has no index'
base='https://frica01.github.io/zhiguai/'
def probe(path):
 req=urllib.request.Request(base+path,headers={'User-Agent':'ZHIGUAI-preview-recovery/3','Accept-Encoding':'identity','Cache-Control':'no-cache'})
 try:
  with urllib.request.urlopen(req,timeout=12) as response:
   u=urllib.parse.urlparse(response.url)
   assert u.scheme=='https' and u.hostname=='frica01.github.io' and u.path=='/zhiguai/'+path
   return {'status':response.status,'sha256':hashlib.sha256(response.read()).hexdigest()}
 except urllib.error.HTTPError as e:return {'status':e.code}
rows={k:probe(k) for k in paths}
def match(r,h):return r.get('status')==200 and r.get('sha256')==h if h is not None else r.get('status')==404
old_ok=all(match(rows[k],old[k]) for k in paths)
automatic_ok=all(match(rows[k],auto.get(k)) for k in paths)
result={'head':head,'automatic':A,'old_site_exact':old_ok,'automatic_archive_exact':automatic_ok,'automatic_relevant_files':auto,'observed':rows,'preserved':P['preserved'],'moon_files':P['moon_files']}
(E/'recovery-before.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
assert old_ok or automatic_ok,'public site differs from both prior and same-commit automatic archive'
refs=dict((line.split()[1],line.split()[0]) for line in subprocess.check_output(['git','ls-remote','origin','refs/heads/main','refs/heads/release/preview'],text=True).splitlines())
assert refs['refs/heads/main']==L['stable'] and refs['refs/heads/release/preview']==head
