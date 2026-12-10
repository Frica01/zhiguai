"""Fallback only: real rooster photo inside existing lore, no model or behavior replacement."""
from pathlib import Path
import json,hashlib,base64,re,shutil,io
from PIL import Image
E=Path('rooster-evidence');E.mkdir(exist_ok=True)
P=Path('_baseline');SITE=Path('docs')
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE={"assets/game.8cd02bc90c52.js":"8cd02bc90c523ba984b758e7522ec0a5948dc4ca98dbacd4281f2df74c895bbf","assets/rock.dc7460e71263.js":"dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3","assets/babylon-9.38.1.d7d3bb93f01d.js":"d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c","assets/boot.6645d9fdde3f.js":"6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282","index.html":"989fb9a23b353fd87a22f5a6e6e3ff4e7eaaaabb831c5c92850472bb8a90a138","manifest.json":"3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92","sw.js":"cf02b0f3a4f263aa2621139d60351e7b4afdd1a0698156d55dff59f606383bf6"}
assert {p.relative_to(P).as_posix():sha(p.read_bytes()) for p in P.rglob('*') if p.is_file()}==BASE
photo=Path('_rooster/rooster/input.png').read_bytes()
assert sha(photo)=='aa392674fe32de0b85d3cc430e7288060a77b24ba6ecd6384cfb616e4eaabd6b'
report=json.loads(Path('_rooster/report.json').read_text())['rooster']
assert report['license']=='CC0' and report['input_sha256']==sha(photo)
im=Image.open(io.BytesIO(photo));im.load();assert im.size==(512,512)
(E/'reference.png').write_bytes(photo)
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.8cd02bc90c52.js';s=old.read_text(encoding='utf-8');original=s
anchor=" const source=document.getElementById('loreSource');source.replaceChildren();"
addition="""
 if(v&&selectedLore==='rooster'){
  const f=document.createElement('figure');f.id='roosterLorePhoto';f.style.cssText='margin:8px 0 10px;text-align:center';
  const im=document.createElement('img');im.src='DATA';im.alt='真实公鸡照片，金黄色颈羽、红冠和深色尾羽';im.style.cssText='display:block;width:100%;max-height:35vh;object-fit:contain;border-radius:8px';im.loading='eager';
  const c=document.createElement('figcaption');c.style.cssText='font-size:12px;line-height:1.5;margin:6px 0;color:#d5c6ae';c.textContent='【实】现实公鸡（照片去背景处理） · CC0。游戏生灵为原创卡通演绎。';
  const a=document.createElement('a');a.href='https://commons.wikimedia.org/wiki/File:Rooster_-_Public_Domain.jpg';a.target='_blank';a.rel='noopener noreferrer';a.textContent='真实照片出处 · Wikimedia Commons';a.style.cssText='display:block;font-size:12px';
  f.append(im,c,a);source.append(f);
 }
""".replace('DATA','data:image/png;base64,'+base64.b64encode(photo).decode())
assert s.count(anchor)==1
s=s.replace(anchor,anchor+addition)
assert s.replace(anchor+addition,anchor)==original
def payload(t,k):return json.JSONDecoder().raw_decode(t[t.index(k)+len(k):])[0]
for k in ('const voicePack=','const HAUNTED_STATIC=','const GUARDIAN_ASSET='):assert payload(s,k)==payload(original,k)
assert sha(base64.b64decode(payload(s,'const voicePack=')['narration1']['wav']))=='966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc'
new='game.'+sha(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
p=SITE/'index.html';p.write_text(p.read_text().replace(old.name,new),encoding='utf-8')
p=SITE/'sw.js';sw,n=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-rooster-reference"',p.read_text().replace(old.name,new));assert n==1;p.write_text(sw,encoding='utf-8')
files={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in SITE.rglob('*') if p.is_file()}
Path('asset-lock.json').write_text(json.dumps({k:v for k,v in files.items() if k.startswith('assets/')},indent=2))
(E/'receipt.json').write_text(json.dumps({'base':BASE,'files':files,'photo_sha256':sha(photo),'photo_source':'https://commons.wikimedia.org/wiki/File:Rooster_-_Public_Domain.jpg','license':'CC0','photo_processed':'background removed','model_replacement':'rejected at one-round fit gate','only_runtime_change':'renderLore insertion; reversible exact text equality','voice_static_guardian_exact':True},ensure_ascii=False,indent=2))
print(new)
