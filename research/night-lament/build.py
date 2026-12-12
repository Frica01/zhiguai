import pathlib,hashlib,json,re,base64
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
B=pathlib.Path('_base');raw=(B/'G.html').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='1cf925e875526cd55abac05f8a21515afee076287f353d5c0dfa0bfbc87b6cd9'
stem=pathlib.Path('_score/lament-stem.wav').read_bytes()
report=json.loads(pathlib.Path('_score/report.json').read_text());assert report['stem']['sha256']==sha(stem) and report['stem']['samples']==864000
mixer=pathlib.Path('research/sound-rebirth/mixer.js').read_text()
s=raw.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
glue="""let nightScore=null,scoreReady=null,scoreError=null,scoreLevel=1,scoreLast=-100;
const scoreBytes='BASE64';
function scoreZone(){if(resting)return 'rest';const h=mortuary.inspect(),hx=h.center[0];if(z>=105.82&&z<=112.08&&Math.abs(x-hx)<5.54)return 'hall';return paperSet.inspect().records.some(p=>Math.hypot(x-p.x,z-p.z)<5.1)?'paper':'road'}
function syncNightScore(force=false){if(!nightScore?.source)return false;const zone=scoreZone();if(force||zone!==nightScore.zone||elapsed<scoreLast||elapsed-scoreLast>=.2){scoreLast=elapsed;nightScore.scene(zone,elapsed);}return true;}
function startNightScore(){if(!audio||!master||!windGain||nightScore||scoreReady)return;const m=new NightSoundscape(audio,master,windGain);nightScore=m;const bytes=Uint8Array.from(atob(scoreBytes),v=>v.charCodeAt(0));scoreReady=m.prepare(bytes.buffer).then(()=>{if(nightScore!==m)return;m.musicLevel(scoreLevel,elapsed);m.start();syncNightScore(true)}).catch(e=>{scoreError=String(e);m.dispose();nightScore=null;});}
function scoreInfo(){return {ready:!!nightScore?.source,error:scoreError,context:audio?.state??null,level:scoreLevel,duration:nightScore?.buffer?.duration??null,...nightScore?.info()};}
window.addEventListener('pagehide',e=>{if(!e.persisted&&nightScore){nightScore.dispose();nightScore=null;}});
"""
glue=glue.replace('BASE64',base64.b64encode(stem).decode())
rep('function initSound(){',mixer+'\n'+glue+'function initSound(){')
rep('initSound();tick(0)}start.onclick','initSound();startNightScore();tick(0)}start.onclick')
rep("if(windGain&&audio?.state==='running')windGain.gain.setTargetAtTime(.53+.22*(1+Math.sin(elapsed*.31)),audio.currentTime,.25);","if(windGain&&audio?.state==='running'&&!syncNightScore())windGain.gain.setTargetAtTime(.53+.22*(1+Math.sin(elapsed*.31)),audio.currentTime,.25);")
rep('dream.hidden=false;restSync();};','dream.hidden=false;restSync();syncNightScore(true);};')
rep('<button id="sound">声音：开</button>','<button id="sound">声音：开</button><button id="music-level">音乐：高</button>')
rep("function stageMode(w,h,manual,orientation)","document.getElementById('music-level').onclick=e=>{scoreLevel=scoreLevel===1?.5:scoreLevel===.5?0:1;e.target.textContent='音乐：'+(scoreLevel===1?'高':scoreLevel===.5?'低':'关');if(nightScore?.source){nightScore.musicLevel(scoreLevel,elapsed);syncNightScore(true)}};function stageMode(w,h,manual,orientation)")
rep('window.qa={paperMotionInfo:','window.qa={nightScore:scoreInfo,paperMotionInfo:')
data=s.encode();(E/'baseline.html').write_bytes(raw);(E/'G.html').write_bytes(data)
scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',s,re.I);assert len(scripts)==2
assert scripts[0]==re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',raw.decode(),re.I)[0]
(E/'syntax.js').write_text(scripts[-1])
sw=(B/'site/preview/night-road/sw.js').read_bytes();assert sha(sw)=='c6e1b36a3ecb309a55a551087c38834b8a4f0ad669fac8c78a14c868a101fa78'
assert sw.count(sha(raw).encode())==1
new=sw.replace(sha(raw).encode(),sha(data).encode())
for root in ('live','site'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(data);(d/'sw.js').write_bytes(new)
(E/'build.json').write_text(json.dumps({'C':sha(data),'G':sha(data),'base':sha(raw),'sw':sha(new),'stem':sha(stem),'triangles':171970,'engine_unchanged':True},indent=2))
