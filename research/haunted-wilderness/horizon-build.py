"""Exact accepted preview derivative. No model/voice regeneration or change in collision."""
from pathlib import Path
import json,hashlib,base64,zlib,struct,math,re,shutil
E=Path('horizon-evidence');E.mkdir(exist_ok=True)
P=Path('_baseline');SITE=Path('docs')
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE={"assets/babylon-9.38.1.d7d3bb93f01d.js":"d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c","assets/boot.6645d9fdde3f.js":"6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282","assets/game.39d116873e79.js":"39d116873e797e6b2f85e901b0aefc8f778fe0cdae4922b67dce6e595879e3a7","assets/rock.dc7460e71263.js":"dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3","index.html":"48494a03d781d8dde60c150d8a680caa4e6047224888f696cca228a4c46ee51a","manifest.json":"3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92","sw.js":"b6bbb2b45b079c2316c152c017db334bf3ca8649936a1600afbfaecdbbbb65a5"}
assert {p.relative_to(P).as_posix():sha(p.read_bytes()) for p in P.rglob('*') if p.is_file()}==BASE
# Original seamless grayscale earth grain, no copied photo or historical inscription.
n=256
# Periodic isotropic value-noise octaves. Fixed seed, no directional sin waves.
import random
rng=random.Random(20261210)
levels=[(6,13),(13,8),(29,5),(61,3)]
grids=[(k,amp,[[rng.uniform(-1,1) for _ in range(k)] for _ in range(k)]) for k,amp in levels]
def smooth(t):return t*t*(3-2*t)
def noise(x,y,k,g):
 u=x*k/n;v=y*k/n;i=int(u);j=int(v);a=smooth(u-i);b=smooth(v-j)
 return (1-b)*((1-a)*g[j%k][i%k]+a*g[j%k][(i+1)%k])+b*((1-a)*g[(j+1)%k][i%k]+a*g[(j+1)%k][(i+1)%k])
rows=[]
for y in range(n):
 row=bytearray([0])
 for x in range(n):
  v=max(170,min(235,round(204+sum(amp*noise(x,y,k,g) for k,amp,g in grids))))
  row.extend((v,v,v))
 rows.append(bytes(row))

def chunk(tag,b):return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows),9))+chunk(b'IEND',b'')
(E/'earth-grain.png').write_bytes(png)
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.39d116873e79.js';s=old.read_text(encoding='utf-8')
original=s
def rep(a,b):
 global s
 assert s.count(a)==1,a[:80]
 s=s.replace(a,b)
start=s.index(' // Three continuous concentric terrain bands,',s.index('function moonWildBuild(){'))
end=s.index(' const trees=scene.transformNodes.filter',start)
assert 'const dress=hauntedDress();' in s[start:end]
s=s[:start]+Path('research/haunted-wilderness/horizon-terrain.js').read_text(encoding='utf-8')+s[end:]
rep('function moonWildBuild(){','const HORIZON_GRAIN="data:image/png;base64,'+base64.b64encode(png).decode()+'";\nfunction moonWildBuild(){')
rep("scene.clearColor=B.Color4.FromHexString('#172437ff');scene.fogColor=C('#29384b');scene.fogDensity=.0085;","scene.clearColor=B.Color4.FromHexString('#29394bff');scene.fogColor=C('#29394b');scene.fogDensity=.011;")
rep("cam.target=V(0,1.05,hero.root.position.z-2.0);cam.alpha=Math.PI/2;cam.beta=.92;cam.radius=12.5;","cam.target=V(0,1.05,hero.root.position.z-2.0);cam.alpha=Math.PI/2;cam.beta=k===1?1.16:.92;cam.radius=12.5;")
rep("cam.beta=blendAwake(.92,.92,f);","cam.beta=blendAwake(.92,1.16,f);")
rep("function resetView(){if(cam){cam.alpha=Math.PI/2;cam.beta=.92;cam.radius=12.5;}clearView();}","function resetView(){if(cam){cam.alpha=Math.PI/2;cam.beta=chapter===1?1.16:.92;cam.radius=12.5;}clearView();}")
rep("extent:320,dress:{trees:q.dress.trees,","extent:320,horizon:q.dress.horizon,dress:{trees:q.dress.trees,")
# Prove full voice pack and static model byte payload untouched, original game progression still subject to real route.
def payload(text,key):
 i=text.index(key)+len(key)
 return json.JSONDecoder().raw_decode(text[i:])[0]
assert payload(s,'const voicePack=')==payload(original,'const voicePack=')
assert payload(s,'const HAUNTED_STATIC=')==payload(original,'const HAUNTED_STATIC=')
assert sha(base64.b64decode(payload(s,'const voicePack=')['narration1']['wav']))=='966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc'
new='game.'+sha(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
h=SITE/'index.html';h.write_text(h.read_text().replace(old.name,new),encoding='utf-8')
w=SITE/'sw.js';sw=w.read_text().replace(old.name,new);sw,num=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-horizon-v1"',sw);assert num==1;w.write_text(sw)
files={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in SITE.rglob('*') if p.is_file()}
Path('asset-lock.json').write_text(json.dumps({k:v for k,v in files.items() if k.startswith('assets/')},indent=2))
(E/'receipt.json').write_text(json.dumps({'source':BASE,'files':files,'grain_sha256':sha(png),'voice_pack_unchanged':True,'static_asset_payload_unchanged':True,'expected_terrain_triangles':384,'expected_forest_triangles':384,'camera_beta_chapter1':1.16,'note':'Actual browser tests separate; no production release.'},indent=2))
print(new,files)
