// SOUND I: original scores and synthetic soundscapes, no downloaded samples or external API.
// Each scene has a 32-beat stereo loop. Notes and echoes wrap across the loop boundary.
const soundScores={
 1:{name:'荒山无名',beat:.90,root:43,voice:'breath',melody:[0,3,7,10,7,3,0,-2,0,3,5,7,10,7,5,0],bass:[0,-5,-2,0],air:'night'},
 2:{name:'灯火人间',beat:.72,root:55,voice:'pluck',melody:[0,4,7,9,7,4,2,4,9,7,4,2,0,2,4,0],bass:[0,-5,-3,0],air:'village'},
 3:{name:'竹深有灵',beat:.79,root:57,voice:'flute',melody:[0,2,7,9,12,9,7,2,4,7,9,14,12,9,7,0],bass:[0,-5,-3,0],air:'bamboo'},
 4:{name:'山门问道',beat:.95,root:48,voice:'bell',melody:[0,7,12,7,3,5,7,0,0,10,7,5,3,7,5,0],bass:[0,-5,-2,0],air:'temple'},
 5:{name:'一盏暖灯',beat:.84,root:53,voice:'silk',melody:[0,4,7,4,2,4,9,7,4,2,0,2,4,7,4,0],bass:[0,-5,-3,0],air:'room'}
};
const SOUND_RATE=22050,SOUND_TAU=2*Math.PI;
function synthSound(key){
 const p=soundScores[key],n=Math.round(32*p.beat*SOUND_RATE),seconds=n/SOUND_RATE;
 const music=[new Float32Array(n),new Float32Array(n)],air=[new Float32Array(n),new Float32Array(n)];
 let seed=9471+key*177,noise=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2147483648-1;};
 function voice(target,start,duration,midi,amp,pan,type){
  const hz=440*2**((midi-69)/12),off=Math.round(start*SOUND_RATE),len=Math.round(duration*SOUND_RATE),l=Math.sqrt((1-pan)/2),r=Math.sqrt((1+pan)/2);
  for(let j=0;j<len;j++){
   const t=j/SOUND_RATE,phase=SOUND_TAU*hz*t,attack=type==='pluck'||type==='bell'?.008:.15,env=Math.min(1,t/attack)*Math.min(1,(duration-t)/.24);
   let v;
   if(type==='bell')v=(Math.sin(phase)+.28*Math.sin(phase*2.01)*Math.exp(-t*2)+.13*Math.sin(phase*3.37)*Math.exp(-t*3))*Math.exp(-t*1.4);
   else if(type==='pluck')v=(Math.sin(phase)+.36*Math.sin(phase*2)*Math.exp(-t*5)+.16*Math.sin(phase*3)*Math.exp(-t*8))*Math.exp(-t*2.5);
   else if(type==='drum')v=Math.sin(phase*(1+.12*Math.exp(-t*12)))*Math.exp(-t*7);
   else if(type==='breath'||type==='flute'){const q=phase+.26*Math.sin(SOUND_TAU*4.7*t);v=(Math.sin(q)+.17*Math.sin(q*2)+.055*Math.sin(q*3))*(.85+.15*Math.sin(SOUND_TAU*2.1*t));}
   else v=(Math.sin(phase)+.21*Math.sin(phase*2)+.08*Math.sin(phase*3))*(.88+.12*Math.sin(SOUND_TAU*3.2*t));
   v*=amp*env;const i=(off+j)%n;target[0][i]+=v*l;target[1][i]+=v*r;
   if(target===music){const e=(i+Math.round(.27*SOUND_RATE))%n;target[0][e]+=v*r*.10;target[1][e]+=v*l*.10;}
  }
 }
 for(let j=0;j<16;j++){
  const t=2*j*p.beat, dur=(j%4===3?1.20:1.78)*p.beat;
  if(key!==1||[0,2,5,8,11,14].includes(j))voice(music,t,key===1?dur*1.13:dur,p.root+12+p.melody[j],key===1?.070:.095,j%2?.22:-.22,p.voice);
  if((key===2||key===3)&&j%4===1)voice(music,t+1.25*p.beat,.62*p.beat,p.root+12+p.melody[(j+1)%16],.037,.45,p.voice);
  if(j%2===0&&(key!==1||j%4===0))voice(music,t,3.65*p.beat,p.root+p.bass[Math.floor(j/4)],key===1?.030:.048,-.12,key===4?'bell':key===1?'pluck':'silk');
  if(j%4===0)voice(music,t,2.8*p.beat,p.root+7+p.bass[Math.floor(j/4)],key===1?.015:.025,.35,key===1?'pluck':'silk');
 }
 let a=0,b=0,c=0;
 const level={night:.065,village:.023,bamboo:.065,temple:.033,room:.015}[p.air];
 for(let i=0;i<n;i++){
  const t=i/SOUND_RATE,x=noise();a+=.035*(x-a);b+=.006*(x-b);c+=.017*(noise()-c);
  const wave=.65+.25*Math.sin(SOUND_TAU*2*t/seconds)+.10*Math.sin(SOUND_TAU*5*t/seconds);
  const edge=Math.min(1,i/(SOUND_RATE*.065),(n-1-i)/(SOUND_RATE*.065));
  air[0][i]=(a*level*2.6+b*level*3.1)*wave*edge;air[1][i]=(c*level*2.8+b*level*2.8)*wave*edge;
  if(key===1){const th=SOUND_TAU*t/seconds,wind=(.45+.55*(.5+.5*Math.cos(3*th-1))**2),drone=(.020*Math.sin(1120*th)+.012*Math.sin(1680*th))*(.7+.3*Math.sin(th)**2);music[0][i]+=drone;music[1][i]+=drone*.9;air[0][i]+=(x-a)*.027*wind*edge;air[1][i]+=(x-c)*.019*wind*edge;}
  if(key===3){const flow=(x-a)*.011*(.7+.3*Math.sin(SOUND_TAU*3*t/seconds))*edge;air[0][i]+=flow;air[1][i]+=flow*.72;}
 }
 // Synthetic birds/insects, distant wooden knocks, wind chimes and indoor low creaks.
 function chirp(t,hz,d,amp,pan){
  const off=Math.round(t*SOUND_RATE),len=Math.round(d*SOUND_RATE);
  for(let j=0;j<len;j++){const u=j/len,tt=j/SOUND_RATE,v=Math.sin(SOUND_TAU*hz*(tt+.16*tt*u))*Math.sin(Math.PI*u)**2*amp,i=(off+j)%n;air[0][i]+=v*Math.sqrt((1-pan)/2);air[1][i]+=v*Math.sqrt((1+pan)/2);}
 }
 if(key===2||key===3){for(let j=0;j<(key===3?12:9);j++){const t=(j+.3)*seconds/(key===3?12:9);chirp(t,key===3?1280+180*(j%3):2180+100*(j%4),.12,.016,j%2?.65:-.65);chirp(t+.19,key===3?1550:2320,.09,.010,j%2?.65:-.65);}}
 if(key===1)for(const t of [7.4,7.82,23.2]){voice(air,t,.24,44,.025,-.55,'breath');voice(air,t+.07,.19,38,.014,-.52,'drum');}
 if(key===2)for(const t of [4.2,4.55,18.3,18.65])voice(air,t,.22,43,.065,-.62,'drum');
 if(key===4)for(const t of [2,12,24])voice(air,t,2.2,66,.036,.55,'bell');
 if(key===5)for(const t of [7,19])voice(air,t,.55,39,.017,-.35,'silk');
 return {music,air,seconds,n};
}
let soundScene=0,soundCurrent=null,soundFading=null,soundCache=new Map(),soundGate=null,soundUnlocked=false,soundBlocked=false,soundStarts=0,soundSuspended=false,soundAudible=null,soundDuck=null;
const soundMusic=.58,soundAmbience=.80;
function soundBuffers(ac,key){
 if(soundCache.has(key)){const v=soundCache.get(key);soundCache.delete(key);soundCache.set(key,v);return v;}
 const p=synthSound(key),make=a=>{const b=ac.createBuffer(2,p.n,SOUND_RATE);for(let i=0;i<2;i++)b.copyToChannel(a[i],i);return b;};
 const v={music:make(p.music),air:make(p.air),seconds:p.seconds};soundCache.set(key,v);while(soundCache.size>2)soundCache.delete(soundCache.keys().next().value);return v;
}
function soundStop(v){if(!v)return;for(const s of v.nodes){try{s.stop();}catch(_){}s.disconnect();}v.gain.disconnect();}
function soundClear(){soundStop(soundCurrent);soundStop(soundFading);soundCurrent=null;soundFading=null;soundScene=0;soundAudible=null;soundDuck=null;}
function soundInit(ac){
 if(soundGate?.context===ac)return;
 soundClear();soundCache.clear();soundGate=ac.createGain();soundGate.gain.value=0;soundGate.connect(uxAudioBus(ac));
}
let soundAttempt=0,soundStatusError='',soundPreviewEpoch=0,soundPreviewNodes=[],soundPreviewCount=0,soundPreviewTimer=null;
function soundStatusRefresh(){
 const el=uxEl('soundStatus'),button=uxEl('soundMode');if(!el||!button)return;
 const available=!!(window.AudioContext||window.webkitAudioContext),running=wardAudio?.state==='running',enabled=!uxPrefs.muted;
 let label=!available?'此浏览器不支持声音':!enabled?'已静音':uxPrefs.volume===0?'音量为 0%':running&&!soundBlocked?'音频引擎已启动':soundBlocked?'启动失败 · 点击重试':wardAudio?'等待声音解锁':'尚未启动 · 点击开启';
 button.textContent=!enabled?'开启声音':!running||soundBlocked?'重试声音':'静音';button.setAttribute('aria-pressed',String(enabled&&running&&!soundBlocked));button.disabled=!available;
 el.textContent=label;el.title=soundStatusError;
 const test=uxEl('soundPreview');if(test)test.disabled=!available;
}
async function soundTry(){
 if(document.hidden)return false;
 const AC=window.AudioContext||window.webkitAudioContext;if(!AC){soundBlocked=true;soundStatusError='AudioContext unavailable';soundStatusRefresh();return false;}
 const attempt=++soundAttempt;
 try{
  if(!wardAudio||wardAudio.state==='closed'){
   const ac=new AC();wardAudio=ac;ac.addEventListener('statechange',()=>{if(wardAudio===ac){if(ac.state==='running'){soundBlocked=false;soundStatusError='';soundSync();}soundStatusRefresh();}});
  }
  const ac=wardAudio;soundInit(ac);soundUnlocked=true;
  if(ac.state!=='running'){
   soundStatusRefresh();
   // resume() must be invoked within the trusted event, not after an awaited task.
   let timer;try{await Promise.race([ac.resume(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('音频启动超时')),1800);})]);}finally{clearTimeout(timer);}
  }
  if(ac!==wardAudio||document.hidden)return false;
  if(ac.state!=='running')throw Error('音频状态 '+ac.state);
  soundBlocked=false;soundStatusError='';soundSync();soundStatusRefresh();return !soundBlocked;
 }catch(e){if(attempt===soundAttempt){soundBlocked=true;soundStatusError=String(e.message||e);soundStatusRefresh();}return false;}
}
function soundUnlock(e){
 if(!e.isTrusted||document.hidden||e.target?.closest?.('#soundMode,#soundPreview'))return;
 if(!wardAudio||wardAudio.state!=='running'||soundBlocked)void soundTry();
}
function soundPreviewStop(){
 soundPreviewEpoch++;clearTimeout(soundPreviewTimer);soundPreviewTimer=null;
 for(const v of soundPreviewNodes){try{v.o.stop();}catch(_){}v.o.disconnect();v.g.disconnect();}
 soundPreviewNodes=[];const b=uxEl('soundPreview');if(b)b.textContent='试听声音';
}
async function soundPreview(e){
 if(!e.isTrusted)return;
 soundPreviewStop();const token=soundPreviewEpoch;
 if(uxGain()===0){uxEl('soundStatus').textContent=uxPrefs.muted?'请先开启声音':'请先调高总音量';return;}
 if(!await soundTry()||token!==soundPreviewEpoch||uxPanel!=='menu'||uxGain()===0)return;
 const ac=wardAudio,t=ac.currentTime+.02;uxEl('soundPreview').textContent='正在试听';soundPreviewCount++;
 for(const [hz,delay] of [[523.25,0],[659.25,.24],[783.99,.48]]){
  const o=ac.createOscillator(),g=ac.createGain(),at=t+delay;o.type='sine';o.frequency.value=hz;g.gain.setValueAtTime(0,at);g.gain.linearRampToValueAtTime(.075,at+.025);g.gain.exponentialRampToValueAtTime(.0001,at+.28);o.connect(g);g.connect(uxAudioBus(ac));o.start(at);o.stop(at+.30);soundPreviewNodes.push({o,g});o.onended=()=>{o.disconnect();g.disconnect();};
 }
 soundPreviewTimer=setTimeout(()=>{if(token===soundPreviewEpoch)soundPreviewStop();},850);
}
function soundSwitch(ac,key){
 const now=ac.currentTime,fade=.9,v=soundBuffers(ac,key);
 if(soundFading){soundStop(soundFading);soundFading=null;}
 if(soundCurrent){soundFading=soundCurrent;soundFading.gain.gain.cancelScheduledValues(now);soundFading.gain.gain.setValueAtTime(soundFading.gain.gain.value,now);soundFading.gain.gain.linearRampToValueAtTime(0,now+fade);soundFading.end=now+fade+.02;}
 const gain=ac.createGain();gain.gain.value=0;gain.connect(soundGate);gain.gain.linearRampToValueAtTime(1,now+fade);
 const nodes=[];for(const [buffer,volume] of [[v.music,soundMusic],[v.air,soundAmbience]]){const src=ac.createBufferSource(),mix=ac.createGain();src.buffer=buffer;src.loop=true;mix.gain.value=volume;src.connect(mix);mix.connect(gain);src.start(now);nodes.push(src);}
 soundCurrent={key,gain,nodes};soundScene=key;soundStarts++;
}
function soundSync(){
 const ac=wardAudio;if(!soundUnlocked||!ac||ac.state!=='running'||document.hidden)return;
 try{
  soundInit(ac);
  const active=mode==='intro'||mode==='playing',key=outdoor?5:chapter;
  if(active&&soundScores[key]&&key!==soundScene)soundSwitch(ac,key);
  if(soundFading&&ac.currentTime>=soundFading.end){soundStop(soundFading);soundFading=null;}
  const duck=!!ward?.active||npcOpen()||loreOpen();
  if(active!==soundAudible||duck!==soundDuck){soundGate.gain.setTargetAtTime(active?(duck?.28:1):0,ac.currentTime,.075);soundAudible=active;soundDuck=duck;}
 }catch(e){soundBlocked=true;soundStatusError=String(e.message||e);soundClear();soundStatusRefresh();}
}
function soundReset(){soundPreviewStop();soundClear();}
function initSound(){
 for(const ev of ['pointerdown','pointerup','touchend','click','keydown'])window.addEventListener(ev,soundUnlock,{capture:true,passive:true});
 uxEl('soundPreview').onclick=soundPreview;soundStatusRefresh();
 document.addEventListener('visibilitychange',()=>{const ac=wardAudio;if(document.hidden){soundPreviewStop();soundAttempt++;if(ac&&ac.state!=='closed'){soundSuspended=true;ac.suspend().catch(()=>{});}soundStatusRefresh();}else if(soundSuspended){soundSuspended=false;void soundTry();}});
 window.addEventListener('pagehide',()=>{soundAttempt++;soundPreviewStop();soundClear();soundCache.clear();soundGate=null;soundUnlocked=false;soundBlocked=false;soundStatusError='';uxMaster=null;uxBoost=null;uxLimiter=null;uxOutput=null;soundStatusRefresh();});
}
function soundInspect(){return {scene:soundScene,name:soundScores[soundScene]?.name??null,context:wardAudio?.state??null,unlocked:soundUnlocked,blocked:soundBlocked,starts:soundStarts,voices:(soundCurrent?.nodes.length||0)+(soundFading?.nodes.length||0),cached:soundCache.size,gate:soundGate?.gain.value??0,master:uxMaster?.gain.value??0,fade:!!soundFading,boost:uxBoost?.gain.value??0,compression:uxLimiter?.reduction??0,previewCount:soundPreviewCount,previewVoices:soundPreviewNodes.length,status:uxEl('soundStatus')?.textContent,error:soundStatusError};}
// QA only: offline PCM is generated through the same score and mix coefficients, no fabricated signal.
async function soundRender(key,loops=1,muted=false,hot=false){
 const p=synthSound(key),ac=new OfflineAudioContext(2,p.n*loops,SOUND_RATE),master=ac.createGain();master.gain.value=muted?0:1;if(hot)audioOutputChain(ac,master);else master.connect(ac.destination);
 for(const [channels,volume] of [[p.music,soundMusic],[p.air,soundAmbience]]){const buf=ac.createBuffer(2,p.n,SOUND_RATE);for(let i=0;i<2;i++)buf.copyToChannel(channels[i],i);const src=ac.createBufferSource(),g=ac.createGain();src.buffer=buf;src.loop=true;g.gain.value=volume;src.connect(g);g.connect(master);src.start();}
 const out=await ac.startRendering(),raw=new Uint8Array(44+out.length*4),d=new DataView(raw.buffer);const str=(i,s)=>{for(let j=0;j<s.length;j++)raw[i+j]=s.charCodeAt(j);};
 str(0,'RIFF');d.setUint32(4,raw.length-8,true);str(8,'WAVEfmt ');d.setUint32(16,16,true);d.setUint16(20,1,true);d.setUint16(22,2,true);d.setUint32(24,SOUND_RATE,true);d.setUint32(28,SOUND_RATE*4,true);d.setUint16(32,4,true);d.setUint16(34,16,true);str(36,'data');d.setUint32(40,out.length*4,true);
 for(let i=0;i<out.length;i++)for(let ch=0;ch<2;ch++)d.setInt16(44+i*4+ch*2,Math.round(Math.max(-1,Math.min(1,out.getChannelData(ch)[i]))*32767),true);
 let b64='';for(let i=0;i<raw.length;i+=16384)b64+=String.fromCharCode(...raw.subarray(i,i+16384));return btoa(b64);
}
function soundProbe(){const ac=wardAudio;if(!ac||!uxMaster)return null;const a=ac.createAnalyser();a.fftSize=2048;uxOutput.connect(a);return new Promise(resolve=>setTimeout(()=>{const x=new Float32Array(a.fftSize);a.getFloatTimeDomainData(x);uxOutput.disconnect(a);a.disconnect();resolve({rms:Math.sqrt(x.reduce((s,v)=>s+v*v,0)/x.length),peak:Math.max(...x.map(Math.abs))});},120));}

// QA captures actual realtime master and ambience bus sample windows; not an offline reconstruction.
async function soundCapture(ms=600){
 const ac=wardAudio;if(!ac||!uxMaster||!soundGate)return null;
 const master=ac.createAnalyser(),bg=ac.createAnalyser();master.fftSize=bg.fftSize=2048;
 uxOutput.connect(master);soundGate.connect(bg);
 const windows=[],start=ac.currentTime;
 try{for(let i=0;i<Math.ceil(ms/50);i++){
  await new Promise(r=>setTimeout(r,50));
  const m=new Float32Array(2048),s=new Float32Array(2048);master.getFloatTimeDomainData(m);bg.getFloatTimeDomainData(s);
  windows.push({time:ac.currentTime-start,master:Array.from(m),background:Array.from(s),gate:soundGate.gain.value});
 }}finally{uxOutput.disconnect(master);soundGate.disconnect(bg);master.disconnect();bg.disconnect();}
 return {rate:ac.sampleRate,windows};
}
