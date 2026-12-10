"""One source only. No inference until actual foreground review."""
import urllib.request as U, urllib.parse as P, hashlib,json,io
from pathlib import Path
from PIL import Image,ImageOps
import numpy as np,cv2
E=Path("pine-source-evidence");E.mkdir(exist_ok=True)
TITLE="File:Pinus parviflora bonsai - Dawes Arboretum - DSC02992.JPG"
HOSTS={"commons.wikimedia.org","upload.wikimedia.org"}
def allowed(url):
 p=P.urlsplit(url);return p.scheme=="https" and p.hostname in HOSTS and p.port in (None,443) and not p.username and not p.password
class Redirect(U.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  assert allowed(newurl), "unapproved redirect"
  return super().redirect_request(req,fp,code,msg,headers,newurl)
op=U.build_opener(Redirect())
def fetch(url,limit):
 assert allowed(url)
 with op.open(U.Request(url,headers={"User-Agent":"FricaAssetVault/1.8 (single CC0 pine research; https://github.com/Frica01/asset-vault)"}),timeout=25) as r:
  assert allowed(r.geturl());b=r.read(limit+1)
 assert len(b)<=limit;return b
sha=lambda b:hashlib.sha256(b).hexdigest()
q=P.urlencode({"action":"query","titles":TITLE,"prop":"imageinfo","iiprop":"url|sha1|size|extmetadata|timestamp","format":"json","formatversion":2})
meta=fetch("https://commons.wikimedia.org/w/api.php?"+q,1024*1024);(E/"metadata.json").write_bytes(meta)
page=json.loads(meta)["query"]["pages"][0];assert not page.get("missing")
m=page["imageinfo"][0];lic=m["extmetadata"]["LicenseShortName"]["value"];assert lic in ["CC0","CC0 1.0"],lic
url=m["url"];assert P.urlsplit(url).hostname=="upload.wikimedia.org"
raw=fetch(url,16*1024*1024);actual=hashlib.sha1(raw).hexdigest();expected=m["sha1"];assert int(actual,16)==int(expected,16 if len(expected)==40 else 36)
(E/"original.jpg").write_bytes(raw)
im=Image.open(io.BytesIO(raw));assert im.size==(m["width"],m["height"]);im=ImageOps.exif_transpose(im).convert("RGB");im.thumbnail((800,800));im.save(E/"reference.png")
receipt={"title":page["title"],"source":m["descriptionurl"],"url":url,"license":lic,"author":m["extmetadata"].get("Artist",{}).get("value"),"timestamp":m.get("timestamp"),"original_bytes":len(raw),"original_sha256":sha(raw),"source_sha1":actual,"metadata_sha256":sha(meta),"reference_sha256":sha((E/"reference.png").read_bytes()),"original_size":[m["width"],m["height"]],"reference_size":list(im.size),"status":"source_verified_mask_not_reviewed","limits":"Real cultivated Japanese white pine, age unknown; intended as ancient-style form proxy, not Huangshan or verified ancient wild tree. No inference before review."}
(E/"source-lock.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
rgb=np.asarray(im);h,w=rgb.shape[:2];mask=np.zeros((h,w),np.uint8);cv2.setRNGSeed(0)
cv2.grabCut(rgb,mask,(max(1,w//20),max(1,h//20),w-max(2,w//10),h-max(2,h//10)),np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),4,cv2.GC_INIT_WITH_RECT)
fg=(mask==1)|(mask==3);Image.fromarray(fg.astype(np.uint8)*255).save(E/"mask-candidate.png")
canvas=rgb.copy();canvas[~fg]=128;Image.fromarray(canvas).save(E/"foreground-candidate.png")
receipt.update({"mask_pixel_sha256":sha(fg.astype(np.uint8).tobytes()),"mask_ratio":float(fg.mean()),"status":"pending_visual_review"});(E/"source-lock.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2));print(json.dumps(receipt,ensure_ascii=False))
