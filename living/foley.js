// SOUND II / micro lab. Original, deterministic, non-vocal foley synthesis.
const fxDefs={jump:[.23,.12,3],land:[.19,.13,3],startle:[.28,.13,4],rooster:[.68,.14,2],flap:[.46,.12,2],hen:[.34,.10,1],hatch:[.55,.11,2],shell:[.22,.11,2],dog:[.42,.17,3],cat:[.68,.12,3],knock:[.42,.10,2],crow:[1.12,.22,2]};
const fxRate=22050,fxLimit=6;
let fxNodes=[],fxCache=new Map(),fxContext=null,fxBus=null,fxScene=null,fxSeen={},fxPlayed={},fxPeak=0,fxLast=new Map();
function fxPCM(id){
 const [dur]=fxDefs[id],n=Math.round(dur*fxRate),a=new Float32Array(n);let seed=1617+Object.keys(fxDefs).indexOf(id)*67,low=0,phase=0;
 for(let i=0;i<n;i++){
  const t=i/fxRate,u=t/dur;seed=(Math.imul(seed,1664525)+1013904223)>>>0;const noise=seed/2147483648-1;low+=(noise-low)*.22;let y=0,hz=180;
  const pulse=(at,len)=>{const p=(t-at)/len;return p>=0&&p<=1?Math.sin(Math.PI*p)**2:0;};
  if(id==='jump'){hz=240+480*u;y=.72;}
  else if(id==='land'){hz=105-55*u;y=.55*Math.exp(-u*5);y+=.45*low*Math.exp(-u*9);}
  else if(id==='startle'){hz=530-350*u;y=.65*(1-u);}
  else if(id==='rooster'){hz=510+100*Math.sin(u*8)+65*u;y=(pulse(0,.19)+pulse(.20,.17)+pulse(.39,.29))*.75;}
  else if(id==='flap'){hz=80;y=low*(.35+.65*Math.sin(t*34)**2)*.9;}
  else if(id==='hen'){hz=310+160*Math.sin(u*11);y=.65*(pulse(0,.13)+pulse(.17,.17));}
  else if(id==='hatch'){hz=1800+450*Math.sin(u*14);y=.5*(pulse(.05,.15)+pulse(.23,.13)+pulse(.39,.14))+.15*low*Math.exp(-u*16);}
  else if(id==='shell'){hz=260;y=(noise*.7+low*.3)*Math.exp(-u*9);}
  else if(id==='dog'){hz=150+90*Math.exp(-u*9);y=.75*(pulse(0,.17)+pulse(.20,.22));}
  else if(id==='cat'){hz=670-340*u+110*Math.sin(u*Math.PI);y=.72;}
  else if(id==='knock'){hz=265;y=.7*(Math.exp(-t*45)+(t>.22?Math.exp(-(t-.22)*45):0));}
  else if(id==='crow'){hz=210+95*Math.exp(-u*3)+22*Math.sin(t*31);y=.78*(pulse(.02,.33)+.8*pulse(.44,.31));}
  phase+=2*Math.PI*hz/fxRate;
  if(['flap','shell'].includes(id))a[i]=y;
  else a[i]=y*(.70*Math.sin(phase)+.22*Math.sin(phase*2)+.08*Math.sin(phase*3))+(id==='dog'?low*.15*pulse(0,.42):id==='crow'?y*(low*.30+noise*.14):0);
  a[i]*=Math.min(1,t/.012,(dur-t)/.035);
 }
 return a;
}
function fxSpatial(pos,listener=hero?.root?.position,alpha=cam?.alpha??Math.PI/2){
 if(!pos||!listener)return {distance:0,gain:1,pan:0};
 const x=pos.x-listener.x,z=pos.z-listener.z,distance=Math.hypot(x,z);
 return {distance,gain:Math.max(0,1-distance/9)**1.6,pan:Math.max(-.85,Math.min(.85,(x*Math.sin(alpha)-z*Math.cos(alpha))/4))};
}
function fxDispose(v){try{v.src.stop();}catch(_){}v.src.disconnect();v.gain.disconnect();v.pan?.disconnect();}
function fxClear(){for(const v of fxNodes)fxDispose(v);fxNodes=[];fxLast.clear();}
function fxSync(){
 const key=outdoor?5:chapter,ac=wardAudio;
 if(fxScene!==key||fxContext!==ac){fxClear();fxScene=key;if(fxContext!==ac){fxBus?.disconnect();fxBus=null;fxCache.clear();fxContext=ac;}}
 if(mode!=='playing'||document.hidden||!ac||ac.state!=='running')fxClear();
}
function fxEmit(id,pos=null){
 if(!fxDefs[id])return false;fxSeen[id]=(fxSeen[id]||0)+1;
 try{
  const ac=wardAudio;if(!soundUnlocked||!ac||ac.state!=='running'||mode!=='playing'||document.hidden||uxGain()===0)return false;
  fxSync();const s=fxSpatial(pos);if(s.gain<.025)return false;
  const now=ac.currentTime;if(now-(fxLast.get(id)??-100)<.13)return false;
  const [dur,volume,priority]=fxDefs[id];if(ward?.active&&priority<4)return false;
  if(fxNodes.length>=fxLimit){const low=fxNodes.reduce((a,b)=>a.priority<=b.priority?a:b);if(low.priority>priority)return false;fxNodes=fxNodes.filter(v=>v!==low);fxDispose(low);}
  if(!fxBus){fxBus=ac.createGain();fxBus.connect(uxAudioBus(ac));}
  if(!fxCache.has(id)){const a=fxPCM(id),b=ac.createBuffer(1,a.length,fxRate);b.copyToChannel(a,0);fxCache.set(id,b);}
  const src=ac.createBufferSource(),gain=ac.createGain(),pan=ac.createStereoPanner?.();src.buffer=fxCache.get(id);gain.gain.value=volume*s.gain;src.connect(gain);if(pan){pan.pan.value=s.pan;gain.connect(pan);pan.connect(fxBus);}else gain.connect(fxBus);
  const v={src,gain,pan,priority};fxNodes.push(v);src.onended=()=>{fxNodes=fxNodes.filter(a=>a!==v);src.disconnect();gain.disconnect();pan?.disconnect();};
  src.start();fxLast.set(id,now);fxPlayed[id]=(fxPlayed[id]||0)+1;fxPeak=Math.max(fxPeak,fxNodes.length);return true;
 }catch(_){return false;}
}
function fxReset(){fxClear();fxSeen={};fxPlayed={};fxPeak=0;}
function fxInit(){window.addEventListener('pagehide',()=>{fxClear();fxCache.clear();fxBus?.disconnect();fxBus=null;fxContext=null;});document.addEventListener('visibilitychange',()=>{if(document.hidden)fxClear();});}
function fxInspect(){return {seen:{...fxSeen},played:{...fxPlayed},voices:fxNodes.length,peak:fxPeak,cached:fxCache.size,scene:fxScene};}
async function fxProbe(ms=220){
 if(!fxBus||!fxContext)return {rms:0,peak:0};
 const a=fxContext.createAnalyser();a.fftSize=1024;fxBus.connect(a);let peak=0,sum=0,n=0;
 try{for(let i=0;i<Math.ceil(ms/20);i++){await new Promise(r=>setTimeout(r,20));const x=new Float32Array(a.fftSize);a.getFloatTimeDomainData(x);for(const y of x){peak=Math.max(peak,Math.abs(y));sum+=y*y;n++;}}}
 finally{try{fxBus?.disconnect(a);}catch(_){}a.disconnect();}
 return {rms:Math.sqrt(sum/Math.max(1,n)),peak};
}
