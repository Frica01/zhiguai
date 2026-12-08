// Manual landscape inspired by the verified CELESTIA stage transform.
// Native fullscreen is independent; unsupported requests are reported, not simulated.
const displayStage=document.getElementById('gameStage');
let displayRotation=0,displayW=0,displayH=0,displayManual='auto',displayPending=false;
function stagePoint(x,y){
 const r=displayStage.getBoundingClientRect();
 return displayRotation===90?{x:y-r.top,y:r.right-x}:{x:x-r.left,y:y-r.top};
}
function stageLayout(){
 const vv=window.visualViewport,usable=vv&&Math.abs(vv.scale-1)<.01&&Math.abs(vv.width-innerWidth)<2&&((vv.width>=vv.height)===(innerWidth>=innerHeight));
 const w=Math.max(1,Math.round(usable?vv.width:innerWidth)),h=Math.max(1,Math.round(usable?vv.height:innerHeight));
 const rotation=displayManual==='landscape'&&w<h?90:0,sw=rotation?h:w,sh=rotation?w:h;
 const changed=rotation!==displayRotation||sw!==displayW||sh!==displayH;
 displayRotation=rotation;displayW=sw;displayH=sh;
 displayStage.style.width=sw+'px';displayStage.style.height=sh+'px';
 displayStage.style.transform=rotation?'translateX('+w+'px) rotate(90deg)':'none';
 displayStage.dataset.rotation=String(rotation);
 displayStage.classList.toggle('wide',sw>=sh);displayStage.classList.toggle('tall',sw<sh);
 const label=rotation?'竖屏':'横屏';for(const id of ['screenToggle','modalScreen']){const b=document.getElementById(id);b.textContent=label;b.disabled=w>=h;b.setAttribute('aria-pressed',String(rotation!==0));}
 document.getElementById('rotateHint').hidden=sw>=sh||w>700||displayManual==='portrait';
 if(changed){releaseMovement();applyQuality();}
}
function stageToggle(){displayManual=displayRotation?'portrait':'landscape';stageLayout();}
function realFullscreen(){return !!(document.fullscreenElement||document.webkitFullscreenElement);}
function stageFullscreenLabels(){const label=realFullscreen()?'退出全屏':'全屏';for(const id of ['full','modalFull']){const b=document.getElementById(id);if(b.textContent!==label)b.textContent=label;b.setAttribute('aria-pressed',String(realFullscreen()));}}
async function stageFullscreen(){
 if(displayPending)return;displayPending=true;const note=document.getElementById('displayNote');note.textContent='';
 try{if(realFullscreen()){const exit=document.exitFullscreen||document.webkitExitFullscreen;if(exit)await exit.call(document);}
 else{const request=document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen;if(!request){note.textContent='浏览器不支持原生全屏 · 可单独横屏';return;}await request.call(document.documentElement);if(!realFullscreen())note.textContent='浏览器未进入原生全屏 · 可单独横屏';}}
 catch(_){note.textContent='浏览器限制全屏 · 可单独横屏';}
 finally{displayPending=false;stageFullscreenLabels();stageLayout();releaseMovement();}
}
function initDisplayStage(){
 for(const id of ['screenToggle','modalScreen','rotateHint'])document.getElementById(id).onclick=stageToggle;
 for(const id of ['full','modalFull'])document.getElementById(id).onclick=stageFullscreen;
 for(const event of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(event,()=>{stageFullscreenLabels();stageLayout();releaseMovement();});
 window.addEventListener('resize',stageLayout);window.addEventListener('orientationchange',stageLayout);window.visualViewport?.addEventListener('resize',stageLayout);
 stageFullscreenLabels();stageLayout();
}
function stageInspect(){return {rotation:displayRotation,width:displayW,height:displayH,manual:displayManual,fullscreen:realFullscreen()};}
