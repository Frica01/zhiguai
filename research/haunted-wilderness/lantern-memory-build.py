"""Offline runtime derivative of exact published Golden Rooster package."""
from pathlib import Path
import json,hashlib,base64,re,shutil,io,urllib.request,urllib.parse,time
from PIL import Image,ImageOps
E=Path('lantern-evidence');E.mkdir(exist_ok=True)
P=Path('_baseline');SITE=Path('docs')
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE={"sw.js":"a0e31474e01be465512359b8d1d90078e5e112bee3cd94b17d8f4d77e518e958","index.html":"efd015be03db81c4e1d627ab727146161d27b1beab11a9e881fb5776b54b9ecb","manifest.json":"3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92","assets/babylon-9.38.1.d7d3bb93f01d.js":"d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c","assets/boot.6645d9fdde3f.js":"6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282","assets/rock.dc7460e71263.js":"dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3","assets/game.0b11a3f1a215.js":"0b11a3f1a215d3eaa07bccadca8c698fb6c3da59f9b59b2f7a3b5f84f02f6c19"}
assert {p.relative_to(P).as_posix():sha(p.read_bytes()) for p in P.rglob('*') if p.is_file()}==BASE
D=Path('research/haunted-wilderness')
source=json.loads((D/'lantern-source.json').read_text())
# A fixed official image link, bounded fetch, no paid API. Runtime never fetches it.
for attempt in range(3):
 try:
  with urllib.request.urlopen(urllib.request.Request(source['image'],headers={'User-Agent':'Mozilla/5.0 Zhiguai research'}),timeout=20) as response:
   final=response.geturl();u=urllib.parse.urlparse(final)
   assert u.scheme=='https' and (u.hostname=='metmuseum.org' or u.hostname.endswith('.metmuseum.org'))
   raw=response.read(16*1024*1024+1);assert 0<len(raw)<=16*1024*1024
  break
 except (OSError,TimeoutError):
  if attempt==2:raise
  time.sleep(2**attempt)
im=Image.open(io.BytesIO(raw));im.load();assert min(im.size)>=128
(E/'source-original').write_bytes(raw)
im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((720,720),Image.Resampling.LANCZOS)
out=io.BytesIO();im.save(out,format='JPEG',quality=90,optimize=True)
photo=out.getvalue();(E/'lantern-reference.jpg').write_bytes(photo)
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.0b11a3f1a215.js';original=old.read_text(encoding='utf-8')
anchor=" const source=document.getElementById('loreSource');source.replaceChildren();"
addition=(D/'lantern-memory.js').read_text(encoding='utf-8').replace('__LAMP_DATA__','data:image/jpeg;base64,'+base64.b64encode(photo).decode())
assert original.count(anchor)==1 and '__LAMP_DATA__' not in addition
s=original.replace(anchor,anchor+addition)
assert s.replace(anchor+addition,anchor)==original
new='game.'+sha(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
p=SITE/'index.html';assert old.name in p.read_text();p.write_text(p.read_text().replace(old.name,new),encoding='utf-8')
p=SITE/'sw.js';sw,n=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-lantern-memory"',p.read_text().replace(old.name,new));assert n==1;p.write_text(sw,encoding='utf-8')
files={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in SITE.rglob('*') if p.is_file()}
assert len(files)==7 and all(files[k]==BASE[k] for k in BASE if k not in ('sw.js','index.html','assets/game.0b11a3f1a215.js'))
Path('asset-lock.json').write_text(json.dumps({k:v for k,v in files.items() if k.startswith('assets/')},indent=2))
(E/'receipt.json').write_text(json.dumps({'base':BASE,'files':files,'source':source,'final_image_url':final,'original_sha256':sha(raw),'derived_sha256':sha(photo),'derived_dimensions':im.size,'exact_reversible_runtime_patch':True},ensure_ascii=False,indent=2))
print(new)
