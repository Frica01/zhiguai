"""Read-only repository Pages source check; stage never deploys.
Release requires custom workflow source before packaging and again before deploy."""
import json,os,pathlib,urllib.request
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
repo=os.environ['GITHUB_REPOSITORY'];ref=os.environ['GITHUB_REF']
req=urllib.request.Request('https://api.github.com/repos/'+repo+'/pages',headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'ZHIGUAI-fixed-preview-mode'})
try:
 with urllib.request.urlopen(req,timeout=20) as res:
  q=json.load(res)
  result={'status':res.status,'build_type':q.get('build_type'),'source':q.get('source'),'html_url':q.get('html_url'),'ref':ref}
except Exception as e:
 result={'error':str(e),'build_type':'unknown','ref':ref}
(E/'pages-mode.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,ensure_ascii=False))
if ref in ('refs/heads/release/preview','refs/heads/stage/preview-round-final'):
 assert result.get('build_type')=='workflow','Pages must use GitHub Actions, not branch publishing. Stop before deploy.'
