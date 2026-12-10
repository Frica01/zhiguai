"""Observe rooster: nearest existing chicken, direct lore opening and repeat reading."""
from pathlib import Path
import json,hashlib,base64,re,shutil
E=Path('rooster-observe-evidence');E.mkdir(exist_ok=True)
P=Path('_baseline');SITE=Path('docs')
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE={"sw.js":"a0e31474e01be465512359b8d1d90078e5e112bee3cd94b17d8f4d77e518e958","index.html":"efd015be03db81c4e1d627ab727146161d27b1beab11a9e881fb5776b54b9ecb","manifest.json":"3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92","assets/babylon-9.38.1.d7d3bb93f01d.js":"d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c","assets/boot.6645d9fdde3f.js":"6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282","assets/rock.dc7460e71263.js":"dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3","assets/game.0b11a3f1a215.js":"0b11a3f1a215d3eaa07bccadca8c698fb6c3da59f9b59b2f7a3b5f84f02f6c19"}
assert {p.relative_to(P).as_posix():sha(p.read_bytes()) for p in P.rglob('*') if p.is_file()}==BASE
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.0b11a3f1a215.js';s=old.read_text(encoding='utf-8');original=s;patches=[]
def rep(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b);patches.append((a,b))
rep("  const chicken=actors.find(a=>a.kind==='chicken');\n  if(chicken)addLoreSite('rooster','公鸡',()=>chicken.root.position,2.7);", """  const chickens=actors.filter(a=>a.kind==='chicken');
  if(chickens.length)registerInteractable({id:'lore:rooster',label:'公鸡',radius:2.7,position:()=>{
   const p=hero.root.position;
   const distance=a=>Math.hypot(p.x-a.root.position.x,p.z-a.root.position.z);
   return chickens.reduce((a,b)=>distance(b)<distance(a)?b:a).root.position;
  },onObserve:()=>{const fresh=discoverLore('rooster');selectedLore='rooster';openLore();return fresh;}});
""".rstrip())
rep("q.id!=='lore:real-guardian'&&discoveredLore.has(q.id.slice(5))","q.id!=='lore:real-guardian'&&q.id!=='lore:rooster'&&discoveredLore.has(q.id.slice(5))")
undo=s
for a,b in reversed(patches):
 assert undo.count(b)==1
 undo=undo.replace(b,a)
assert undo==original
def payload(t,k):return json.JSONDecoder().raw_decode(t[t.index(k)+len(k):])[0]
for k in ('const voicePack=','const HAUNTED_STATIC=','const GUARDIAN_ASSET='):assert payload(s,k)==payload(original,k)
new='game.'+sha(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
p=SITE/'index.html';p.write_text(p.read_text().replace(old.name,new),encoding='utf-8')
p=SITE/'sw.js';sw,n=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-rooster-observe"',p.read_text().replace(old.name,new));assert n==1;p.write_text(sw,encoding='utf-8')
files={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in SITE.rglob('*') if p.is_file()}
Path('asset-lock.json').write_text(json.dumps({k:v for k,v in files.items() if k.startswith('assets/')},indent=2))
(E/'receipt.json').write_text(json.dumps({'base':BASE,'files':files,'changes':['nearest existing rooster','open selected lore immediately','repeat observation'],'reversible_exact':True,'voice_static_guardian_exact':True},ensure_ascii=False,indent=2))
print(new)
