
 // MOBILE FOUNDATION: CELESTIA 3bbeac98/mobile.js scale policy, adapted to Babylon perspective canvas.
 const qualityButton=document.getElementById('quality'),offlineStatus=document.getElementById('offline-status');
 const qualityLabels={auto:'高清优先',smooth:'流畅',high:'极致高清'};
 let qualityChoice='auto',autoScale=1.5,qualityLast=performance.now(),frameSamples=[],actualScale=1,qualityP90=null;
 function chooseQuality(w,h,samples,now){
  if(qualityChoice==='auto'&&mobileDevice&&samples.length>=60&&now-qualityLast>=4500){
   const a=[...samples].sort((x,y)=>x-y);qualityP90=a[Math.floor(a.length*.9)];
   if(qualityP90>42)autoScale=Math.max(.75,autoScale-.125);else if(qualityP90<23)autoScale=Math.min(1.5,autoScale+.125);qualityLast=now;
  }
  if(!mobileDevice&&qualityChoice==='auto')return 1/Math.max(1,devicePixelRatio/1.35);
  const wanted=qualityChoice==='smooth'?.85:qualityChoice==='high'?1.5:autoScale;
  return Math.min(wanted,Math.sqrt((qualityChoice==='smooth'?800000:2000000)/Math.max(1,w*h)));
 }
 function applyQuality(samples=[],now=performance.now()){
  const r=chooseQuality(stageW||innerWidth,stageH||innerHeight,samples,now);
  if(Math.abs(r-actualScale)>1e-6||Math.abs(engine.getHardwareScalingLevel()-1/r)>1e-6){actualScale=r;engine.setHardwareScalingLevel(1/r);engine.resize();}
  return r;
 }
 function qualityFrame(dt){if(!mobileDevice||qualityChoice!=='auto'||!running||paused||!Number.isFinite(dt)||dt<=0)return;
  frameSamples.push(dt);if(frameSamples.length>120)frameSamples.shift();
  if(frameSamples.length>=60&&performance.now()-qualityLast>=4500)applyQuality(frameSamples);
 }
 qualityButton.onclick=()=>{qualityChoice=qualityChoice==='auto'?'smooth':qualityChoice==='smooth'?'high':'auto';qualityButton.textContent='画质：'+qualityLabels[qualityChoice];frameSamples=[];qualityLast=performance.now();applyQuality();};
 function qualityInspect(){return {choice:qualityChoice,auto: autoScale,ratio:actualScale,p90:qualityP90,samples:frameSamples.length,pixels:engine.getRenderWidth()*engine.getRenderHeight(),width:engine.getRenderWidth(),height:engine.getRenderHeight()};}
 // The deterministic policy probe uses supplied intervals, not reported device benchmarks.
 function qualityProbe(samples,delta){applyQuality(samples,qualityLast+delta);return qualityInspect();}
 let offlineState='unavailable';
 function offlineLabel(t){offlineState=t;offlineStatus.textContent=t==='ready'?'离线缓存：已就绪':t==='pending'?'离线缓存：准备中':t==='failed'?'离线缓存：不可用（仍可联网）':'离线缓存：浏览器不支持';}
 async function setupOffline(){
  if(!('serviceWorker'in navigator)||!isSecureContext){offlineLabel('unavailable');return;}
  offlineLabel('pending');
  try{
   const reg=await navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'});
   const check=()=>{if(reg.active?.state==='activated'&&navigator.serviceWorker.controller?.scriptURL===reg.active.scriptURL)offlineLabel('ready');else if(reg.installing?.state==='redundant')offlineLabel('failed');};
   const watch=()=>{const w=reg.installing||reg.waiting;w?.addEventListener('statechange',()=>{if(w.state==='redundant'&&!reg.active)offlineLabel('failed');check();});check();};
   reg.addEventListener('updatefound',watch);navigator.serviceWorker.addEventListener('controllerchange',check);watch();
  }catch(e){offlineLabel('failed');}
 }
