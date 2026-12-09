import hashlib,json,urllib.request,urllib.parse,io,pathlib,time,urllib.error
from PIL import Image
R=pathlib.Path(__file__).resolve().parent;E=pathlib.Path('guardian-reference');E.mkdir(exist_ok=True)
record=json.loads((R/'source.json').read_text())
Image.MAX_IMAGE_PIXELS=30000000
raw=pathlib.Path('_metadata/museum-object.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='50afe72424e377bb554b6f10c778bb6db3be3997391887c143d3e213ccde41b2'
(E/'museum-object.json').write_bytes(raw);o=json.loads(raw)
assert o['objectID']==44797 and o['accessionNumber']=='1979.438' and o['isPublicDomain'] is True
assert set(record['images'])<=set([o['primaryImage'],*o['additionalImages']])
def get(url):
 for i in range(3):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'ZHIGUAI source study/1','Accept':'image/jpeg'})
   with urllib.request.urlopen(req,timeout=30) as r:
    p=urllib.parse.urlparse(r.url);assert p.scheme=='https' and p.hostname=='images.metmuseum.org',p
    b=r.read(20000001);assert 0<len(b)<=20000000
    return b
  except (TimeoutError,ConnectionError,urllib.error.URLError) as e:
   print('official image attempt',i+1,type(e).__name__,str(e),flush=True)
   if i==2 or isinstance(e,urllib.error.HTTPError) and e.code not in (429,500,502,503,504):raise
   time.sleep(2*(i+1))
rows=[]
try:
 for i,url in enumerate(record['images']):
  b=get(url);im=Image.open(io.BytesIO(b));assert im.format=='JPEG';im.verify();im=Image.open(io.BytesIO(b));im.load();assert min(im.size)>=256
  name='met-1979.438-'+str(i)+'.jpg';(E/name).write_bytes(b);rows.append({'file':name,'url':url,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'size':im.size})
finally:
 (E/'source-evidence.json').write_text(json.dumps({'record':record,'images':rows,'metadata_sha256':hashlib.sha256(raw).hexdigest()},ensure_ascii=False,indent=2))
assert len(rows)==2
