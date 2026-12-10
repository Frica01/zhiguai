"""Exact Unity FINAL derivative. Original voice, geometry, lore and assets preserved."""
from pathlib import Path
import json,hashlib,base64,re,shutil
E=Path('omen-evidence');E.mkdir(exist_ok=True)
P=Path('_baseline');SITE=Path('docs')
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE={"assets/boot.6645d9fdde3f.js":"6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282","assets/babylon-9.38.1.d7d3bb93f01d.js":"d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c","assets/game.686197668831.js":"686197668831af4f1c1100cd10494c9fec321a83498a3addd903094ca1f6f458","assets/rock.dc7460e71263.js":"dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3","index.html":"37d7fc5ff4ada011e87295bb00112e1accca10eab05e101136cd2b2cf9f452a1","manifest.json":"3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92","sw.js":"1a3d00932d27529161cd070658fb3f78060a03df53ddb0ad475c0de7856b6cea"}
assert {p.relative_to(P).as_posix():sha(p.read_bytes()) for p in P.rglob('*') if p.is_file()}==BASE
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.686197668831.js';s=old.read_text(encoding='utf-8');original=s
def rep(a,b):
 global s
 assert s.count(a)==1,a[:100]
 s=s.replace(a,b)
rep('function moonWildStep(dt){',Path('research/haunted-wilderness/omens.js').read_text(encoding='utf-8')+'\nfunction moonWildStep(dt){')
rep("if(chapter===1)moonWildStep(dt);let targetZ=","if(chapter===1){moonWildStep(dt);omenStep(moonWild,dt,r);}let targetZ=")
rep("extent:320,horizon:q.dress.horizon,unity:q.dress.unity,dress:","extent:320,horizon:q.dress.horizon,unity:q.dress.unity,omen:omenInspect(q),dress:")
def payload(t,k):return json.JSONDecoder().raw_decode(t[t.index(k)+len(k):])[0]
for k in ('const voicePack=','const HAUNTED_STATIC=','const GUARDIAN_ASSET='):assert payload(s,k)==payload(original,k)
assert sha(base64.b64decode(payload(s,'const voicePack=')['narration1']['wav']))=='966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc'
new='game.'+sha(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
p=SITE/'index.html';p.write_text(p.read_text().replace(old.name,new),encoding='utf-8')
p=SITE/'sw.js';sw,n=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-omens-v1"',p.read_text().replace(old.name,new));assert n==1;p.write_text(sw,encoding='utf-8')
files={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in SITE.rglob('*') if p.is_file()}
Path('asset-lock.json').write_text(json.dumps({k:v for k,v in files.items() if k.startswith('assets/')},indent=2))
(E/'receipt.json').write_text(json.dumps({'base':BASE,'files':files,'voice_static_guardian_exact':True,'note':'Optional scene-local story, actual WebGL/interaction separate'},indent=2))
print(new)
