import pathlib,hashlib,json,base64,re
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
B=pathlib.Path('_lament');raw=(B/'G.html').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='a1296379de2be09f53ba9bc85c228faf048d4a4a5ef75cd075f3000f42d23416'
assert json.loads((B/'game-audio-report.json').read_text())['pass']
diag=json.loads((B/'offline-diagnostic.json').read_text());assert diag['origin_stopped'] and not diag['errors'] and diag['response']=={'status':200,'sw':True}
cue=pathlib.Path('_cue/suona-bright.wav').read_bytes();cr=json.loads(pathlib.Path('_cue/report.json').read_text());assert cr['cue']['sha256']==sha(cue)=='3810c48e0526ec5079bcb569840f398194bee3955c464c40ad7cbee0ad79e7e9' and cr['cue']['samples']==144000
assert json.loads(pathlib.Path('_cue/spatial-report.json').read_text())['pass']
s=raw.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
glue="""let suona=null,suonaPromise=null,suonaError=null;
const suonaBytes='CUE_BASE64';
function startSuona(){if(!audio||!master||suona||suonaPromise)return;const q=new SpatialSuona(audio,master,()=>syncNightScore(true));suona=q;const bytes=Uint8Array.from(atob(suonaBytes),v=>v.charCodeAt(0));suonaPromise=q.prepare(bytes.buffer).catch(e=>{suonaError=String(e);q.dispose();suona=null;});}
function suonaTick(){if(suona)suona.update(elapsed,x,z,yaw,paperSet.cueState(),running&&!paused&&!resting&&!document.hidden);}
function suonaInfo(){return {error:suonaError,duck:suona?.nodes?.s? .55:1,...suona?.info()};}
window.addEventListener('pagehide',e=>{if(!e.persisted)suona?.dispose();});
""".replace('CUE_BASE64',base64.b64encode(cue).decode())
rep('function initSound(){',pathlib.Path('research/night-suona/spatial.js').read_text()+'\n'+glue+'function initSound(){')
rep('initSound();startNightScore();tick(0)','initSound();startNightScore();startSuona();tick(0)')
rep('nightScore.scene(zone,elapsed);}return true;','nightScore.scene(zone,elapsed);if(suona?.nodes){const t=audio.currentTime;nightScore.bus.gain.cancelScheduledValues(t);nightScore.bus.gain.setTargetAtTime(nightScore.target*.55,t,.16);}}return true;')
rep('whinnyPCM,motionInfo:','whinnyPCM,cueState:()=>({x:horseRig.x,z:horseRig.z,energy,active,contacts:contactCount,head:riderHead}),motionInfo:')
rep('paperSet.motionStep(dt,x,z);paperSet.girlGaze(dt,x,z);perspective.apply(hop)','paperSet.motionStep(dt,x,z);paperSet.girlGaze(dt,x,z);suonaTick();perspective.apply(hop)')
rep('if(v)paperSet.stopVoice();','if(v){paperSet.stopVoice();suona?.stop();}')
rep('restCount++;paperSet.stopVoice();','restCount++;paperSet.stopVoice();suona?.stop();')
rep('paperSet.motionReset();paperSet.girlReset();','paperSet.motionReset();paperSet.girlReset();suona?.reset();')
rep('master.gain.value=on?0:.18;','master.gain.value=on?0:.18;if(on)suona?.stop();')
rep('window.qa={nightScore:scoreInfo,','window.qa={nightScore:scoreInfo,suona:suonaInfo,')
data=s.encode();assert re.search(rb"const scoreBytes='([^']+)'",data)[1]==re.search(rb"const scoreBytes='([^']+)'",raw)[1]
(E/'baseline.html').write_bytes(raw);(E/'G.html').write_bytes(data)
scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',s,re.I);assert len(scripts)==2 and scripts[0]==re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',raw.decode(),re.I)[0]
(E/'syntax.js').write_text(scripts[-1])
sw=(B/'site/preview/night-road/sw.js').read_bytes();assert sha(sw)=='161877ff1570c2529604c870e9c87ee40de0d330b4fa30939f7bb1bff17a0dd8' and sw.count(sha(raw).encode())==1
new=sw.replace(sha(raw).encode(),sha(data).encode())
for root in ('live','site'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(data);(d/'sw.js').write_bytes(new)
(E/'build.json').write_text(json.dumps({'C':sha(data),'G':sha(data),'base':sha(raw),'sw':sha(new),'cue':sha(cue),'stem':'5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953','triangles':171970,'engine_unchanged':True},indent=2))
