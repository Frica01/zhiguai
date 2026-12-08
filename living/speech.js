// SOUND II / character audition. One cancellable voice; encoded audio is shipped in the hashed game JS.
// Existing subtitles are authoritative. No speech API, external fetch, or playback of stale lines.
let speechEpoch=0,speechJob=null,speechBus=null,speechContext=null,speechCache=new Map(),speechSeen=new Set(),speechScene=null,speechStarts={},speechCanceled=0,speechErrors=0;
const speechCaption=()=>document.getElementById('speechCaption');
function speechCancel(kind=null){
 const v=speechJob;if(kind&&v?.kind!==kind)return;
 speechEpoch++;speechJob=null;if(v){speechCanceled++;if(v.timer)clearTimeout(v.timer);if(v.src){try{v.src.stop();}catch(_){}v.src.disconnect();v.gain.disconnect();v.pan?.disconnect();}}
 speechCaption().hidden=true;
}
function speechCtx(ac){
 if(speechContext===ac)return;
 speechCancel();speechBus?.disconnect();speechCache.clear();speechContext=ac;speechBus=ac?ac.createGain():null;if(speechBus)speechBus.connect(uxAudioBus(ac));
}
async function speechDecode(ac,id){
 if(speechCache.has(id)){const b=speechCache.get(id);speechCache.delete(id);speechCache.set(id,b);return b;}
 const raw=Uint8Array.from(atob(voicePack[id].wav??voicePack[id].mp3),c=>c.charCodeAt(0));const b=await ac.decodeAudioData(raw.buffer);
 if(speechContext===ac){speechCache.set(id,b);while(speechCache.size>3)speechCache.delete(speechCache.keys().next().value);}
 return b;
}
function speechFinish(v){if(speechJob!==v)return;speechJob=null;if(v.timer)clearTimeout(v.timer);v.src?.disconnect();v.gain?.disconnect();v.pan?.disconnect();speechCaption().hidden=true;}
function speechRequest(id,kind,text,pos=null){
 const ac=wardAudio;if(ac!==speechContext)speechCtx(ac);
 speechCancel();const entry=voicePack[id];if(!entry)return;
 const epoch=speechEpoch,v={id,kind,text,epoch,scene:outdoor?5:chapter,src:null,gain:null,pan:null,timer:null};speechJob=v;
 if(kind!=='npc'){speechCaption().textContent=text;speechCaption().hidden=false;}
 v.timer=setTimeout(()=>{if(speechJob===v&&!v.src)speechFinish(v);},Math.ceil(entry.duration*1000)+200);
 if(!uxPrefs.voice||!ac||!soundUnlocked||uxGain()===0||document.hidden)return;
 speechDecode(ac,id).then(b=>{
  if(speechJob!==v||speechEpoch!==epoch||ac!==wardAudio||ac.state!=='running'||document.hidden||!uxPrefs.voice||uxGain()===0||!['playing','intro'].includes(mode))return;
  if(kind==='npc'&&!npcOpen())return;
  if(v.timer){clearTimeout(v.timer);v.timer=null;}
  const spatial=(kind==='npc'||kind==='priest')?fxSpatial(pos):{gain:1,pan:0};
  const src=ac.createBufferSource(),gain=ac.createGain(),pan=ac.createStereoPanner?.();src.buffer=b;gain.gain.value=.48*Math.max(.65,spatial.gain);src.connect(gain);if(pan){pan.pan.value=spatial.pan;gain.connect(pan);pan.connect(speechBus);}else gain.connect(speechBus);
  Object.assign(v,{src,gain,pan});src.onended=()=>speechFinish(v);src.start();speechStarts[id]=(speechStarts[id]||0)+1;
 }).catch(()=>{speechErrors++;speechFinish(v);});
}
function speechNpc(q,entry){
 const id=q.id;const norm=s=>s.replace(/[、，]/g,'，');
 if(q.index===0&&voicePack[id]&&norm(entry[1])===norm(voicePack[id].text)){
  const npc=villagers.find(v=>v.id===id);speechRequest(id,'npc',entry[1],npc?.root.position);
 }else speechCancel('npc');
}
function speechSync(){
 const key=outdoor?5:chapter,ac=wardAudio;
 if(speechContext!==ac)speechCtx(ac);
 if(key!==speechScene){speechCancel();speechScene=key;}
 if(document.hidden||!['intro','playing'].includes(mode)||uxGain()===0){if(speechJob)speechCancel();return;}
 if(speechJob?.kind==='npc'&&!npcOpen())speechCancel();
 if(speechJob?.kind==='priest'&&loreOpen())speechCancel();
 if(key<=4&&!speechSeen.has(key)&&!npcOpen()&&!ward?.active&&soundUnlocked&&ac?.state==='running'){
  speechSeen.add(key);const id='narration'+key;speechRequest(id,'narration',voicePack[id].text);
 }
}
function speechDucking(){return !!speechJob?.src;}
function speechReset(){speechCancel();speechSeen.clear();speechScene=null;speechStarts={};speechCanceled=0;speechErrors=0;}
function speechInit(){
 window.addEventListener('pagehide',()=>{speechCancel();speechCache.clear();speechBus?.disconnect();speechBus=null;speechContext=null;});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)speechCancel();});
}
function speechInspect(){return {sourceSha:speechJob?voicePack[speechJob.id]?.sha256??null:null,activeNodes:speechJob?.src?1:0,id:speechJob?.id??null,kind:speechJob?.kind??null,active:!!speechJob?.src,pan:speechJob?.pan?.pan.value??null,gain:speechJob?.gain?.gain.value??null,pending:!!speechJob&&!speechJob.src,starts:{...speechStarts},canceled:speechCanceled,errors:speechErrors,cached:speechCache.size,seen:[...speechSeen],subtitle:speechCaption().hidden?'':speechCaption().textContent};}
async function speechProbe(ms=250){
 if(!speechBus||!speechContext)return {rms:0,peak:0};
 const bus=speechBus,a=speechContext.createAnalyser();a.fftSize=1024;bus.connect(a);let peak=0,sum=0,n=0;
 try{for(let i=0;i<Math.ceil(ms/25);i++){await new Promise(r=>setTimeout(r,25));const x=new Float32Array(a.fftSize);a.getFloatTimeDomainData(x);for(const y of x){peak=Math.max(peak,Math.abs(y));sum+=y*y;n++;}}}
 finally{bus.disconnect(a);a.disconnect();}
 return {rms:Math.sqrt(sum/Math.max(1,n)),peak};
}
