function stageMode(w,h,manual,orientation){if(w>=h)return 0;if(manual==='portrait')return 0;if(manual==='landscape'||orientation===90||orientation===-90)return orientation===-90?-90:90;return 0}
function stagePoint(x,y,r,rotation){return rotation===90?[y-r.top,r.right-x]:rotation===-90?[r.bottom-y,x-r.left]:[x-r.left,y-r.top]}

 // Adapted from CELESTIA 3bbeac985190e047b47970d725316b35a160af4a/mobile.js.
 const stage=document.getElementById('mobile-stage'),direction=document.getElementById('direction'),full=document.getElementById('full'),toast=document.getElementById('mobile-toast'),fixedButton=document.getElementById('stick-mode');
 const mobileDevice=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0;
 let manualOrientation='auto',rotation=0,stageW=0,stageH=0,immersive='window',fullscreenPending=false,orientationLocked=false,rotationTimers=[],toastTimer=0;
 let fixedStick=!mobileDevice,center=null,moveOwner=null,lookPoints=new Map(),multiViewGesture=false,zoomBase=null;
 const point=(x,y)=>stagePoint(x,y,stage.getBoundingClientRect(),rotation);
 function notify(t){toast.textContent=t;toast.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>toast.hidden=true,2600);}
 function orientationHint(){const o=screen.orientation;if(o?.type?.startsWith('landscape'))return o.angle===270?-90:90;const a=window.orientation;return a===90||a===-90?a:0}
 function nativeFullscreen(){return !!(document.fullscreenElement||document.webkitFullscreenElement)}
 function releaseOrientation(){if(orientationLocked){try{screen.orientation?.unlock?.()}catch{}orientationLocked=false}}
 function releaseInputs(){
  const id=moveId,owner=moveOwner,views=[...lookPoints.keys()];
  moveId=null;moveOwner=null;center=null;joy={x:0,y:0};look=null;lookPoints.clear();multiViewGesture=false;zoomBase=null;keys.clear();
  knob.style.transform='translate(-50%,-50%)';stick.classList.remove('held');stick.style.left='';stick.style.top='';stick.style.bottom='';
  if(id!==null&&owner?.hasPointerCapture?.(id))try{owner.releasePointerCapture(id)}catch{}
  for(const k of views)if(canvas.hasPointerCapture(k))try{canvas.releasePointerCapture(k)}catch{}
 }
 function syncStick(){stage.classList.toggle('floating-stick',!fixedStick);fixedButton.textContent='摇杆：'+(fixedStick?'固定':'跟手');}
 function rotate(){
  const vv=window.visualViewport,usable=vv&&Math.abs(vv.scale-1)<.01;
  const w=Math.max(1,Math.round(usable?vv.width:innerWidth)),h=Math.max(1,Math.round(usable?vv.height:innerHeight));
  const next=mobileDevice?stageMode(w,h,manualOrientation,orientationHint()):0,sw=next?h:w,sh=next?w:h;
  const changed=rotation!==next||stageW!==sw||stageH!==sh;
  if(changed)releaseInputs();
  rotation=next;stageW=sw;stageH=sh;stage.style.width=sw+'px';stage.style.height=sh+'px';stage.dataset.rotation=String(rotation);
  stage.classList.toggle('landscape-stage',sw>=sh);stage.classList.toggle('portrait-stage',sw<sh);
  stage.style.transform=rotation===90?'translateX('+w+'px) rotate(90deg)':rotation===-90?'translateY('+h+'px) rotate(-90deg)':'none';
  direction.hidden=!mobileDevice;direction.textContent=rotation?'竖屏':'横屏';direction.disabled=!rotation&&sw>=sh;
  if(changed)engine.resize();
 }
 function settleRotation(){rotate();rotationTimers.forEach(clearTimeout);rotationTimers=[80,250,600].map(t=>setTimeout(rotate,t))}
 function forceLandscape(){manualOrientation='landscape';settleRotation()}
 function syncFullscreen(){const native=nativeFullscreen();if(native)immersive='native';else if(immersive==='native'){releaseOrientation();immersive=mobileDevice&&manualOrientation==='landscape'?'viewport':'window'}
  full.textContent=native?'退出全屏':'全屏';full.setAttribute('aria-pressed',String(native));stage.dataset.immersive=immersive;settleRotation();
 }
 async function fullscreen(){
  if(fullscreenPending)return;fullscreenPending=true;
  try{
   if(nativeFullscreen()){const exit=document.exitFullscreen||document.webkitExitFullscreen;if(exit)await exit.call(document);releaseOrientation();immersive=mobileDevice&&manualOrientation==='landscape'?'viewport':'window';return;}
   if(mobileDevice)forceLandscape();
   const req=document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen;
   if(!req){immersive=mobileDevice?'viewport':'window';notify('已适配视口 · 浏览器不支持原生全屏');return;}
   try{await req.call(document.documentElement);if(!nativeFullscreen()){immersive=mobileDevice?'viewport':'window';notify('已适配视口 · 系统栏由浏览器控制');return;}
    immersive='native';if(mobileDevice&&screen.orientation?.lock)try{await screen.orientation.lock('landscape');orientationLocked=true}catch{}
   }catch{immersive=mobileDevice?'viewport':'window';notify('已适配视口 · 浏览器限制原生全屏');}
  }finally{fullscreenPending=false;syncFullscreen()}
 }
 direction.onclick=()=>{releaseInputs();if(rotation){manualOrientation='portrait';if(!nativeFullscreen())immersive='window';}else{manualOrientation='landscape';if(!nativeFullscreen())immersive='viewport';}syncFullscreen()};
 full.onclick=fullscreen;
 document.getElementById('start-immersive').hidden=!mobileDevice;
 document.getElementById('start-immersive').onclick=()=>{begin();fullscreen()};
 document.getElementById('reset-view').onclick=()=>{if(running&&!paused){releaseInputs();pitch=0;cam.fov=.95;tick(0)}};
 fixedButton.onclick=()=>{releaseInputs();fixedStick=!fixedStick;syncStick()};
 function updateJoy(p){const r=stick.offsetWidth*.38,dx=(p[0]-center[0])/r,dy=(p[1]-center[1])/r,len=Math.hypot(dx,dy),a=len>.12?Math.min(1,(len-.12)/.88):0;joy={x:len?dx/len*a:0,y:len?dy/len*a:0};knob.style.transform='translate(calc(-50% + '+joy.x*35+'px),calc(-50% + '+joy.y*35+'px))'}
 function acquireMove(e,owner,p,floating){
  if(moveId!==null||lookPoints.has(e.pointerId))return;
  moveId=e.pointerId;moveOwner=owner;
  if(floating){const half=stick.offsetWidth/2;center=[clamp(p[0],half+4,stageW-half-4),clamp(p[1],half+4,stageH-half-4)];stick.style.left=(center[0]-half)+'px';stick.style.top=(center[1]-half)+'px';stick.style.bottom='auto';}
  else center=[stick.offsetLeft+stick.offsetWidth/2,stick.offsetTop+stick.offsetHeight/2];
  stick.classList.add('held');owner.setPointerCapture(e.pointerId);if(!floating)updateJoy(p);
 }
 function endMove(e){if(e.pointerId!==moveId)return false;const id=moveId,owner=moveOwner;moveId=null;moveOwner=null;center=null;joy={x:0,y:0};knob.style.transform='translate(-50%,-50%)';stick.classList.remove('held');stick.style.left='';stick.style.top='';stick.style.bottom='';if(owner?.hasPointerCapture?.(id))try{owner.releasePointerCapture(id)}catch{}return true;}
 stick.onpointerdown=e=>{if(!running||paused||!fixedStick)return;acquireMove(e,stick,point(e.clientX,e.clientY),false)};
 stick.onpointermove=e=>{if(e.pointerId===moveId&&center)updateJoy(point(e.clientX,e.clientY))};
 stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=endMove;
 function viewDistance(){const a=[...lookPoints.values()];return a.length===2?Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1]):0;}
 canvas.onpointerdown=e=>{
  if(!running||paused)return;const p=point(e.clientX,e.clientY);
  if(!fixedStick&&e.pointerType!=='mouse'&&p[0]<stageW*.42&&p[1]>58){acquireMove(e,canvas,p,true);return;}
  if(lookPoints.size>=2||moveId===e.pointerId)return;
  lookPoints.set(e.pointerId,p);canvas.setPointerCapture(e.pointerId);
  if(lookPoints.size===2){multiViewGesture=true;zoomBase={distance:Math.max(12,viewDistance()),fov:cam.fov};}
 };
 canvas.onpointermove=e=>{
  const p=point(e.clientX,e.clientY);if(e.pointerId===moveId&&center){updateJoy(p);return;}
  if(!lookPoints.has(e.pointerId))return;const prev=lookPoints.get(e.pointerId);lookPoints.set(e.pointerId,p);
  if(lookPoints.size===2&&zoomBase){cam.fov=clamp(zoomBase.fov*zoomBase.distance/Math.max(12,viewDistance()),.76,1.12);return;}
  if(multiViewGesture)return;
  yaw+=(p[0]-prev[0])*.0033;pitch=clamp(pitch+(p[1]-prev[1])*.0033,-1.10,1.10);
 };
 function endView(e){if(endMove(e))return;lookPoints.delete(e.pointerId);if(!lookPoints.size){multiViewGesture=false;zoomBase=null;}}
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=endView;
 window.addEventListener('keydown',e=>{const k=e.key.toLowerCase();if(k==='escape'&&running){setPause(!paused);return}if(!running||paused)return;if(['w','a','s','d','arrowup','arrowdown','arrowleft','arrowright'].includes(k)){e.preventDefault();keys.add(k)}});
 window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
 window.addEventListener('blur',releaseInputs);document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)setPause(true);else settleRotation()});
 window.addEventListener('resize',settleRotation);window.addEventListener('orientationchange',settleRotation);screen.orientation?.addEventListener?.('change',settleRotation);window.visualViewport?.addEventListener('resize',settleRotation);
 document.addEventListener('fullscreenchange',syncFullscreen);document.addEventListener('webkitfullscreenchange',syncFullscreen);window.addEventListener('pagehide',()=>{releaseInputs();releaseOrientation()},{once:true});
 function mobileInspect(){return {rotation,width:stageW,height:stageH,manual:manualOrientation,immersive,nativeFullscreen:nativeFullscreen(),orientationLocked,fullscreenPending,fixedStick,moveId,views:lookPoints.size,joy:{...joy},fov:cam.fov,multiViewGesture,keys:[...keys]}}
 syncStick();syncFullscreen();
