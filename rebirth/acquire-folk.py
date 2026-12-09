from pathlib import Path
import json,hashlib,urllib.request,io
from PIL import Image,ImageOps,ImageDraw
root=Path('folk-source-evidence');root.mkdir(exist_ok=True)
sources=json.loads(Path('rebirth/folk-sources.json').read_text())
rows=[];thumbs=[]
for src in sources:
 row=dict(src);rows.append(row)
 try:
  req=urllib.request.Request(src['url'],headers={'User-Agent':'Zhiguai-Art-Research/1.0'})
  with urllib.request.urlopen(req,timeout=25) as f:
   if not f.geturl().startswith('https://'):raise ValueError('non-HTTPS redirect')
   data=f.read(15_000_001);row['final_url']=f.geturl()
  if len(data)>15_000_000:raise ValueError('source exceeds bound')
  with Image.open(io.BytesIO(data)) as im:
   if im.format not in ('JPEG','PNG') or im.width*im.height>30_000_000:raise ValueError('image format or dimensions')
   im.load();row.update({'width':im.width,'height':im.height,'format':im.format,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
   (root/(src['id']+'.'+('jpg' if im.format=='JPEG' else 'png'))).write_bytes(data)
   view=ImageOps.contain(im.convert('RGB'),(440,650));thumbs.append((src['id'],view))
  row['status']='downloaded'
 except Exception as e:
  row['status']='failed';row['error']=str(e)
 (root/'source-receipt.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
if thumbs:
 sheet=Image.new('RGB',(460*len(thumbs),690),'#d4c7a9');draw=ImageDraw.Draw(sheet)
 for i,(name,im) in enumerate(thumbs):
  sheet.paste(im,(i*460+(460-im.width)//2,30));draw.text((i*460+10,10),name,fill='black')
 sheet.save(root/'source-contact.jpg',quality=92)
assert all(r['status']=='downloaded' for r in rows), 'source acquisition incomplete; do not assume assets recovered'
