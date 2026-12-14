import concurrent.futures as cf,hashlib,json,urllib.request,urllib.parse,io,zipfile,time
from pathlib import Path
from PIL import Image
D=Path("genesis-iii-assets");D.mkdir(exist_ok=True)
def fetch(url):
 for i in range(2):
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"ZhiguaiMaterialResearch/1.0 (personal CC0 art research)"})
   with urllib.request.urlopen(req,timeout=25) as r:
    data=r.read(30*1024*1024+1)
    assert len(data)<=30*1024*1024
    return data
  except Exception:
   if i:raise
   time.sleep(2)
def save(data,path):
 path.write_bytes(data)
 with Image.open(io.BytesIO(data)) as im:
  im.verify()
 with Image.open(io.BytesIO(data)) as im:
  return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"size":im.size}
def poly(name):
 info=json.loads(fetch("https://api.polyhaven.com/files/"+name));result={}
 for channel in ["diff","nor_gl","rough"]:
  variants=info[channel]["1k"]
  f=variants.get("jpg") or variants.get("png")
  url=f["url"];assert urllib.parse.urlparse(url).hostname in ["dl.polyhaven.org","dl.polyhaven.com"]
  data=fetch(url)
  assert len(data)==f["size"],(name,channel,len(data),f["size"])
  rec=save(data,D/(name+"-"+channel+"."+("jpg" if "jpg" in variants else "png")));rec.update(url=url,api_md5=f.get("md5"))
  if f.get("md5"):assert hashlib.md5(data).hexdigest()==f["md5"]
  result[channel]=rec
 return {"license":"CC0","source":"https://polyhaven.com/a/"+name,"maps":result}
def paper():
 name="Paper001";url="https://ambientcg.com/get?file="+name+"_1K-JPG.zip"
 data=fetch(url);z=zipfile.ZipFile(io.BytesIO(data));result={}
 for channel,suffix in [("diff","_Color.jpg"),("nor_gl","_NormalGL.jpg"),("rough","_Roughness.jpg")]:
  match=next(x for x in z.namelist() if x.endswith(suffix))
  rec=save(z.read(match),D/(name+"-"+channel+".jpg"));rec.update(url=url,zip_member=match)
  result[channel]=rec
 return {"license":"CC0","source":"https://ambientcg.com/view?id="+name,"zip_sha256":hashlib.sha256(data).hexdigest(),"maps":result}
jobs={"brick_wall_08":lambda:poly("brick_wall_08"),"wood_plank_wall":lambda:poly("wood_plank_wall"),"grey_tiles":lambda:poly("grey_tiles"),"Paper001":paper}
report={}
with cf.ThreadPoolExecutor(max_workers=4) as ex:
 fs={ex.submit(f):n for n,f in jobs.items()}
 for f in cf.as_completed(fs):
  n=fs[f]
  try:report[n]=f.result()
  except Exception as e:report[n]={"error":repr(e)}
  print(n,report[n],flush=True)
  (D/"sources.json").write_text(json.dumps(report,indent=2))
assert any("maps" in r for r in report.values()),"No complete CC0 set acquired"
