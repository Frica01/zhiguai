"""Strict derivative of frozen HORIZON FINAL seven-file artifact."""
from pathlib import Path
import hashlib,json,base64,re,shutil
E=Path('unity-evidence');E.mkdir(exist_ok=True)
P=Path('_baseline');SITE=Path('docs')
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE={"assets/babylon-9.38.1.d7d3bb93f01d.js":"d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c","assets/boot.6645d9fdde3f.js":"6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282","assets/game.f9c564534804.js":"f9c5645348041241dbb49e9e1294b60e15b8633f53e9c9a37cbf993705dfc02e","assets/rock.dc7460e71263.js":"dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3","index.html":"4629721e3bae0d6623af11b2c24c7b738e46315e2b7a22431a446a8e64c175c2","manifest.json":"3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92","sw.js":"b1474a8514567169abd971fa87500451f239e0b4261621c3b7be1f1d0c8469b2"}
assert {p.relative_to(P).as_posix():sha(p.read_bytes()) for p in P.rglob('*') if p.is_file()}==BASE
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.f9c564534804.js';s=old.read_text(encoding='utf-8');original=s
def rep(a,b):
 global s
 assert s.count(a)==1,a[:100]
 s=s.replace(a,b)
rep('function moonWildBuild(){',Path('research/haunted-wilderness/unity.js').read_text(encoding='utf-8')+'\nfunction moonWildBuild(){')
rep('dress.horizon={terrainFaces:faces.length/3,forestFaces:ix.length/3,roots,extent:320};','dress.horizon={terrainFaces:faces.length/3,forestFaces:ix.length/3,roots,extent:320};dress.unity=hauntedUnity(grain);')
rep('extent:320,horizon:q.dress.horizon,dress:', 'extent:320,horizon:q.dress.horizon,unity:q.dress.unity,dress:')
rep(" const source=document.getElementById('loreSource');source.replaceChildren();",""" const note=HAUNTED_NOTES[selectedLore];
 if(v&&note){const p=document.createElement('p');p.id='hauntedStoryNote';p.style.cssText='margin:12px 0 4px;padding:9px 10px;border-left:2px solid #b6a27a;color:#eadcba;background:rgba(112,98,75,.14);line-height:1.65;white-space:normal';const label=document.createElement('strong');label.textContent='荒山手记 · 原创虚构';label.style.cssText='display:block;font-size:12px;color:#d6bc88;margin-bottom:4px';p.append(label,document.createTextNode(note));document.getElementById('loreBody').append(p);}
 const source=document.getElementById('loreSource');source.replaceChildren();""")
def payload(t,k):return json.JSONDecoder().raw_decode(t[t.index(k)+len(k):])[0]
for k in ('const voicePack=','const HAUNTED_STATIC=','const GUARDIAN_ASSET='):
 assert payload(s,k)==payload(original,k),k
assert sha(base64.b64decode(payload(s,'const voicePack=')['narration1']['wav']))=='966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc'
new='game.'+sha(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
p=SITE/'index.html';p.write_text(p.read_text().replace(old.name,new),encoding='utf-8')
p=SITE/'sw.js';sw,n=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-unity-v1"',p.read_text().replace(old.name,new));assert n==1;p.write_text(sw,encoding='utf-8')
files={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in SITE.rglob('*') if p.is_file()}
Path('asset-lock.json').write_text(json.dumps({k:v for k,v in files.items() if k.startswith('assets/')},indent=2))
(E/'receipt.json').write_text(json.dumps({'base':BASE,'files':files,'voice_static_guardian_exact':True,'note':'Real photo derivatives reused, soil procedural, new story explicitly fictional; actual runtime separate'},indent=2))
print(new)
