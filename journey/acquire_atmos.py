"""Bounded two-asset acquisition, source attribution, real-photo grading.
Do not claim visual approval until downloaded originals and runtime are reviewed."""
from pathlib import Path
import json,hashlib,urllib.request,io,base64,math
from PIL import Image,ImageOps,ImageEnhance,ImageFilter
def make_atmos(root):
 rows=json.loads((root/'journey/atmos-sources.json').read_text())
 evidence=root/'journey-evidence'/'atmos-sources';evidence.mkdir(parents=True,exist_ok=True)
 def digest(data):return hashlib.sha256(data).hexdigest()
 pack={};receipt=[]
 for row in rows:
  rec=dict(row);receipt.append(rec)
  if 'url' not in row:
   rec['status']='reference-only';continue
  try:
   req=urllib.request.Request(row['url'],headers={'User-Agent':'Zhiguai-Art-Study/1.0'})
   with urllib.request.urlopen(req,timeout=25) as f:
    assert f.geturl().startswith('https://upload.wikimedia.org/'),f.geturl()
    raw=f.read(4000001);rec['final_url']=f.geturl()
   assert len(raw)<=4000000
   rec.update({'bytes_received':len(raw),'sha256':digest(raw)})
   assert digest(raw)==row['sha256'],'reviewed source bytes changed'
   if row['id']=='crow':
    assert len(raw)==row['bytes'] and hashlib.sha1(raw).hexdigest()==row['sha1'] and raw[:4]==b'OggS'
    (evidence/'crow-original.ogg').write_bytes(raw)
    pack['crow']='data:audio/ogg;base64,'+base64.b64encode(raw).decode('ascii');pack['crowSha']=digest(raw)
   else:
    im=Image.open(io.BytesIO(raw));assert im.format=='JPEG' and list(im.size)==row['dimensions'];im.load()
    (evidence/'jiuhuashan-original.jpg').write_bytes(raw)
    gray=ImageEnhance.Contrast(ImageOps.grayscale(im)).enhance(.86)
    graded=ImageOps.colorize(gray,'#1c2b2d','#a9b6aa')
    # Preserve geography and original aspect. Edge blending removes hard photo rectangle.
    w,h=graded.size;fog=Image.new('RGB',(w,h),'#344b50')
    mask=Image.new('L',(w,h));mask.putdata([int(255*min(1,x/80,(w-1-x)/80,y/85,(h-1-y)/100)) for y in range(h) for x in range(w)])
    graded=Image.composite(graded,fog,mask)
    buf=io.BytesIO();graded.save(buf,'JPEG',quality=88,optimize=True);data=buf.getvalue()
    assert digest(data)==row['derived_sha256'],'reviewed graded photo drift'
    (evidence/'jiuhuashan-graded.jpg').write_bytes(data)
    pack['photo']='data:image/jpeg;base64,'+base64.b64encode(data).decode('ascii');pack['photoSha']=digest(raw);pack['gradedSha']=digest(data)
    rec['derived_sha256']=digest(data);rec['derived_size']=list(graded.size)
   rec['status']='downloaded'
  except Exception as ex:
   rec['status']='failed';rec['error']=str(ex)
  (evidence/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
 assert all(r['status'] in ('downloaded','reference-only') for r in receipt),'real source acquisition incomplete'
 (evidence/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
 return pack,receipt
