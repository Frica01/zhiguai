import pathlib,hashlib,json,difflib,re
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
hashes={'base':'2124cf09e675704c99bc0983bdef22b2bd8589432543c1538453716b28539207','art':'c3bd0cda25a85495325783206b7ed0d74fd610f1c19d68b70625054473d85e64','coffin':'c57778fbcd3b3c9c2e03cbbb42a5b4fe43c0f72cea7771038ed7a2ed6fe14fc4','grave':'f5534b49efe83376ac773372c0c1cb45e5f3c189289b370218617d40895d5dc1','gaze':'2fceb29f34aef4939826104d58b9209911ce7082bfa6a1afff51d529e650f621','girl':'a87d0467f96d6090fdc0922ad1fd886158e6b81a2560ef29f430cf826e0d47b5','rider':'caca946c7c14c727790f0fed00338a1a81d40e463cc282170ace05ff3f5f55d8'}
S={};R={}
for k,h in hashes.items():
 d=pathlib.Path('_'+k);raw=(d/('G.html' if k=='base' else 'candidate.html')).read_bytes();assert sha(raw)==h,k;S[k]=raw.decode().splitlines(True)
 if k!='base':
  b=json.loads((d/'build.json').read_text());r=json.loads((d/'report.json').read_text());assert b['candidate']==h and r['pass'] and not r['errors'];R[k]=r
assert len(S['base'])==len(S['art'])==1006
assert [i+1 for i,(a,b) in enumerate(zip(S['base'],S['art'])) if a!=b]==[579,597,598,601,813,815]
a=S['art'];changes={};shared={(19,20),(773,774),(817,818),(870,872),(1003,1004)}
def rep(s,x,y):
 assert s.count(x)==1,(x[:70],s.count(x))
 return s.replace(x,y,1)
def add(i,j,lines):
 assert (i,j) not in changes,(i,j)
 changes[i,j]=lines
for k in ('rider','girl','gaze','grave','coffin'):
 base=S['base'] if k in ('grave','coffin') else a
 for op,i,j,u,v in difflib.SequenceMatcher(None,base,S[k],autojunk=False).get_opcodes():
  if op=='equal' or (i,j) in shared:continue
  assert base[i:j]==a[i:j],(k,i,j)
  add(i,j,S[k][u:v])
# Exact independent markup insertions: the embedded engine bytes stay untouched.
marker='<button id="hall-inspect" hidden>'
pre,post=a[19].split(marker,1);extra=''
for k in ('grave','coffin'):
 p,q=S[k][19].split(marker,1);assert p.startswith(pre) and q==post;extra+=p[len(pre):]
add(19,20,[pre+extra+marker+post])
add(773,774,[rep(a[773],'records=[];','records=[],horseParts=[],girlHeadGroups=new Map(),girlEyes=[];let horseRig=null,girlRig=null;')])
# Combine proven separate function bodies, plus their exposed methods.
g=''.join(S['girl']);r=''.join(S['rider'])
girlfunc=g[g.index(' function girlGaze('):g.index(' return {inspect:()=>({boy:plan.boy',g.index(' function girlGaze('))]
start=r.index(' let clock=0,energy=0,bursts=0');end=r.index('\n})();',start)
block=r[start:end];assert block.endswith('};')
block=rep(block,'motionStep,motionReset,stopVoice,whinnyPCM,','girlGaze,girlReset,girlInfo,motionStep,motionReset,stopVoice,whinnyPCM,')
add(817,818,[(girlfunc+block+'\n')])
# Shared lifecycle glue: one tick, one reset, one pause; no new feature.
g=''.join(S['grave']);c=''.join(S['coffin'])
gd=g[g.index('const graveButton='):g.index('function tick(dt){',g.index('const graveButton='))]
cd=c[c.index('const restButton='):c.index('function tick(dt){',c.index('const restButton='))]
gd=rep(gd,'running&&!paused?','running&&!paused&&!resting?')
cd=rep(cd,'resting=true;restCount++;releaseInputs();','resting=true;restCount++;paperSet.stopVoice();graveSync();releaseInputs();')
tick=a[870]
tick=rep(tick,'if(!running||paused)return;','if(!running||paused||resting)return;')
tick=rep(tick,'haunt.step(elapsed);','haunt.step(elapsed);haunt.gaze(dt,x,z);')
tick=rep(tick,'festival.tick(elapsed,x,z);perspective.apply(hop)}','festival.tick(elapsed,x,z);paperSet.motionStep(dt,x,z);paperSet.girlGaze(dt,x,z);perspective.apply(hop);graveSync();restSync()}')
life=a[871]
life=rep(life,'function setPause(v){paused=v;menu.hidden=!v;','function setPause(v){if(resting)wakeRest();paused=v;if(v)paperSet.stopVoice();restSync();menu.hidden=!v;graveSync();')
life=rep(life,'haunt.reset();visitors.reset();','haunt.reset();haunt.gazeReset();visitors.reset();')
life=rep(life,'festival.reset();setPause(false);','festival.reset();paperSet.motionReset();paperSet.girlReset();graveReply=null;restCount=0;restBefore=null;setPause(false);')
add(870,872,[gd+cd+tick+life])
qa=''
for k in ('rider','girl','gaze','grave','coffin'):
 s=''.join(S[k]);qa+=s.split('window.qa={',1)[1].split('moundBudget:',1)[0]
add(1003,1004,[rep(a[1003],'window.qa={moundBudget:','window.qa={'+qa+'moundBudget:')])
last=-1
for i,j in sorted(changes):assert i>=last;last=j
out=a[:]
for (i,j),lines in sorted(changes.items(),reverse=True):out[i:j]=lines
text=''.join(out);raw=text.encode()
(E/'baseline.html').write_text(''.join(S['base']));(E/'G.html').write_bytes(raw)
scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',text,re.I);assert len(scripts)==2
original=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',''.join(S['base']),re.I);assert scripts[0]==original[0]
(E/'syntax.js').write_text(scripts[-1])
sw=pathlib.Path('_base/site/preview/night-road/sw.js').read_bytes()
assert sha(sw)=='6b4864621c20e3b2b24ba8dd019a7a38df8edcb8c67bf2a6de19f09e5a2f555c' and sw.count(hashes['base'].encode())==1
worker=sw.replace(hashes['base'].encode(),sha(raw).encode())
for root in ('live','site'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(raw);(d/'sw.js').write_bytes(worker)
(E/'build.json').write_text(json.dumps({'C':sha(raw),'G':sha(raw),'sw':sha(worker),'inputs':hashes,'merge_edits':len(changes),'expected_triangles':171970},indent=2))
