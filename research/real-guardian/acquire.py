import hashlib,json,urllib.request,urllib.parse,io,pathlib
from PIL import Image
R=pathlib.Path(__file__).resolve().parent;E=pathlib.Path('guardian-reference');E.mkdir(exist_ok=True)
record=json.loads((R/'source.json').read_text())
Image.MAX_IMAGE_PIXELS=30000000
def get(url,limit,hosts):
 req=urllib.request.Request(url,headers={'User-Agent':'ZHIGUAI source study/1','Accept':'*/*'})
 with urllib.request.urlopen(req,timeout=25) as r:
  p=urllib.parse.urlparse(r.url);assert p.scheme=='https' and p.hostname in hosts,(p.scheme,p.hostname)
  b=r.read(limit+1);assert 0<len(b)<=limit
  return b
rows=[]
try:
 raw=get('https://collectionapi.metmuseum.org/public/collection/v1/objects/44797',1000000,{'collectionapi.metmuseum.org'})
 (E/'museum-object.json').write_bytes(raw);o=json.loads(raw)
 assert o['objectID']==44797 and o['accessionNumber']=='1979.438' and o['isPublicDomain'] is True
 assert set(record['images'])<=set([o['primaryImage'],*o['additionalImages']])
 for i,url in enumerate(record['images']):
  b=get(url,20000000,{'images.metmuseum.org','collectionapi.metmuseum.org'})
  im=Image.open(io.BytesIO(b));assert im.format=='JPEG';im.verify();im=Image.open(io.BytesIO(b));im.load()
  assert min(im.size)>=256
  name='met-1979.438-'+str(i)+'.jpg';(E/name).write_bytes(b);rows.append({'file':name,'url':url,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'size':im.size})
finally:
 (E/'source-evidence.json').write_text(json.dumps({'record':record,'images':rows},ensure_ascii=False,indent=2))
assert len(rows)==2
