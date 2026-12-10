"""One source per failed category: preflight only. No inference until real source/mask review."""
from pathlib import Path
import urllib.request,urllib.parse,urllib.error,hashlib,json,io
from PIL import Image,ImageOps
E=Path('haunted-source-evidence');E.mkdir(exist_ok=True)
sources={'dead-tree':'File:Basking-in-winter-sun-P1370313 (23581948218).jpg','rooster':'File:Lone Rooster.jpg','hen':'File:White crested polish hen.jpg'}
def fetch(url,limit=25*1024*1024):
 assert urllib.parse.urlparse(url).scheme=='https'
 q=urllib.request.Request(url,headers={'User-Agent':'ZHIGUAI-open-art-research/1.0 (Frica01/zhiguai; art prototype)'})
 with urllib.request.urlopen(q,timeout=25) as s:b=s.read(limit+1)
 assert len(b)<=limit
 return b
report={}
for key,title in sources.items():
 d=E/key;d.mkdir(exist_ok=True)
 try:
  q=urllib.parse.urlencode({'action':'query','titles':title,'prop':'imageinfo','iiprop':'url|sha1|extmetadata','format':'json','formatversion':2})
  raw=fetch('https://commons.wikimedia.org/w/api.php?'+q);(d/'metadata.json').write_bytes(raw)
  p=json.loads(raw)['query']['pages'][0];assert not p.get('missing');m=p['imageinfo'][0];license=m['extmetadata']['LicenseShortName']['value'];assert license in ['CC0','CC0 1.0','Public domain','Public Domain'],license
  url=m['url'];assert url.startswith('https://upload.wikimedia.org/');b=fetch(url);expected=m['sha1'];assert int(hashlib.sha1(b).hexdigest(),16)==int(expected,16 if len(expected)==40 else 36)
  (d/'original.bin').write_bytes(b);im=ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert('RGB');im.thumbnail((800,800));im.save(d/'reference.jpg',quality=92)
  report[key]={'status':'source_acquired_pending_subject_review','title':p['title'],'source':m['descriptionurl'],'license':license,'sha256':hashlib.sha256(b).hexdigest(),'sha1':hashlib.sha1(b).hexdigest(),'bytes':len(b),'dimensions':list(im.size)}
 except urllib.error.HTTPError as e:
  report[key]={'status':'blocked_http','code':e.code,'retry_after':e.headers.get('Retry-After'),'title':title}
  if e.code==429:
   report['stop']='Provider rate limit; no further requests in this job';break
 except Exception as e:report[key]={'status':'blocked','error':str(e),'title':title}
(E/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert len(report)==len(sources) and all(x.get('status')=='source_acquired_pending_subject_review' for x in report.values())
