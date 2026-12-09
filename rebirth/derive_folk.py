"""Rebuild real historical artwork from exact reviewed bytes; no runtime network."""
from pathlib import Path
import base64,hashlib,io,json,urllib.request
from PIL import Image,ImageDraw,ImageFilter
def make_folk(root,out,e):
 records=json.loads((root/'rebirth/guardian-lock.json').read_text())
 folder=out/'assets'/'folk';folder.mkdir(parents=True,exist_ok=True)
 evidence=e/'folk-art';evidence.mkdir(parents=True,exist_ok=True)
 result=[];pack=[]
 # Native 387/388 x 512 coordinates manually inspected; preserve the source person's full body and weapon.
 contours=[
 [(77,99),(84,60),(110,30),(151,14),(190,14),(228,31),(247,60),(254,104),(242,143),(230,164),(254,184),(261,222),(258,253),(241,260),(232,286),(245,330),(253,371),(264,400),(252,415),(251,445),(260,473),(239,486),(196,467),(184,445),(162,467),(143,490),(112,487),(117,464),(124,445),(116,417),(104,399),(107,367),(113,332),(120,285),(108,264),(110,244),(102,218),(111,187),(100,171),(88,152)],
 [(121,48),(146,24),(175,12),(212,14),(245,31),(259,60),(265,99),(250,147),(239,164),(257,191),(264,222),(267,250),(252,264),(251,292),(269,332),(281,375),(288,416),(274,445),(286,466),(291,485),(272,493),(236,473),(223,439),(197,439),(163,460),(137,480),(116,474),(123,454),(109,441),(98,417),(97,393),(101,357),(113,330),(120,295),(109,269),(97,255),(90,230),(89,201),(106,178),(117,160),(122,143),(123,110),(120,84)]
 ]
 # Eyes derived by compressing the original strip, with adjacent original skin filling the gap.
 eye_boxes=[[(153,145,171,153),(172,143,186,151)],[(155,139,168,147),(173,138,186,146)]]
 for i,row in enumerate(records):
  local=root/'rebirth'/'folk-originals'/(row['id']+'.jpg')
  if local.exists(): raw=local.read_bytes()
  else:
   req=urllib.request.Request(row['url'],headers={'User-Agent':'Zhiguai-Art-Research/1.0'})
   with urllib.request.urlopen(req,timeout=25) as f:
    assert f.geturl().startswith('https://')
    raw=f.read(row['bytes']+1)
  assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['id']
  (folder/(row['id']+'.jpg')).write_bytes(raw)
  im=Image.open(io.BytesIO(raw)).convert('RGB')
  assert im.size==((387 if i==0 else 388),512)
  sleep=im.copy()
  for x0,y0,x1,y1 in eye_boxes[i]:
   eye=im.crop((x0,y0,x1,y1));h=y1-y0
   skin=im.crop((x0,y1,x1,y1+2)).resize((x1-x0,h),Image.Resampling.BILINEAR)
   sleep.paste(skin,(x0,y0));sleep.paste(eye.resize((x1-x0,2),Image.Resampling.LANCZOS),(x0,y0+h//2))
  # Source pixel RGB is unchanged for the awakened master. Only framing/resampling/alpha are derived.
  mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).polygon(contours[i],fill=255);mask=mask.filter(ImageFilter.GaussianBlur(.7))
  rgba=im.convert('RGBA');rgba.putalpha(mask)
  variants={}
  for key,source in [('sleep',sleep),('open',im),('relief',rgba)]:
   pic=source.crop((60,0,325,505)).resize((455,940),Image.Resampling.LANCZOS)
   plate=Image.new('RGBA',(512,960),(0,0,0,0) if key=='relief' else (237,228,203,255))
   plate.paste(pic,(28,10))
   buf=io.BytesIO();plate.save(buf,format='PNG',optimize=True);data=buf.getvalue()
   name=row['id']+'-'+key+'.png';(folder/name).write_bytes(data);(evidence/name).write_bytes(data)
   variants[key]='data:image/png;base64,'+base64.b64encode(data).decode('ascii')
  rec={**row,'original_size':list(im.size),'source_crop':[60,0,325,505],'eye_boxes':eye_boxes[i],'contour':contours[i],'derived':{k:hashlib.sha256((folder/(row['id']+'-'+k+'.png')).read_bytes()).hexdigest() for k in variants}}
  result.append(rec);pack.append({'id':row['id'],'sha256':row['sha256'],'images':variants})
 (folder/'provenance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 (evidence/'provenance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 return 'const FOLK_ART='+json.dumps(pack,separators=(',',':'))+';\n'
