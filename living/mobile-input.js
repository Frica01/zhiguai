// Adapted from CELESTIA's floating stick and portrait startup choice.
// Touch owns the left lower region; mouse/keyboard and optional fixed pad remain supported.
const touchDevice=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0;
let floatMode=touchDevice?'floating':'fixed',floatId=null,floatOrigin=null,floatAxes=[0,0],startupPending=true;
function clearFloating(){
 const id=floatId;floatId=null;floatOrigin=null;floatAxes=[0,0];
 document.getElementById('floatPad').hidden=true;document.getElementById('floatKnob').style.transform='translate(-50%,-50%)';
 if(id!==null&&canvas.hasPointerCapture(id))try{canvas.releasePointerCapture(id)}catch(_){}
}
function floatModeSet(v){releaseMovement();floatMode=v;displayStage.dataset.joystick=v;const b=document.getElementById('joyMode');b.textContent=v==='floating'?'跟手':'固定';b.setAttribute('aria-pressed',String(v==='floating'));}
function floatStart(e){
 if(floatMode!=='floating'||e.pointerType==='mouse'||floatId!==null||viewTouches.size||mode!=='playing'||loreOpen()||npcOpen()||ward?.active||opening>0)return false;
 const p=stagePoint(e.clientX,e.clientY);if(p.x>=displayW*.42||p.y<Math.max(72,displayH*.38))return false;
 floatId=e.pointerId;floatOrigin=p;const pad=document.getElementById('floatPad');pad.style.left=p.x+'px';pad.style.top=p.y+'px';pad.hidden=false;
 try{canvas.setPointerCapture(e.pointerId)}catch(_){};e.preventDefault();return true;
}
function floatMove(e){
 if(e.pointerId!==floatId)return false;
 const p=stagePoint(e.clientX,e.clientY),dx=(p.x-floatOrigin.x)/38,dy=(p.y-floatOrigin.y)/38,len=Math.hypot(dx,dy),m=Math.min(1,len),nx=len?dx/len:0,ny=len?dy/len:0,power=m<.12?0:(m-.12)/.88;
 floatAxes=[nx*power,-ny*power];document.getElementById('floatKnob').style.transform='translate(-50%,-50%) translate('+(nx*m*38)+'px,'+(ny*m*38)+'px)';e.preventDefault();return true;
}
function floatEnd(e){if(e.pointerId!==floatId)return false;clearFloating();return true;}
function moveAxes(){
 const x=(keys.ArrowRight||keys.d?1:0)-(keys.ArrowLeft||keys.a?1:0),z=(keys.ArrowUp||keys.w?1:0)-(keys.ArrowDown||keys.s?1:0);
 return x||z?[x,z,1]:[floatAxes[0],floatAxes[1],Math.min(1,Math.hypot(...floatAxes))];
}
function startupSync(){document.getElementById('startupDisplay').hidden=!(startupPending&&touchDevice&&mode==='title'&&displayW<displayH);}
function startupChoose(v){
 startupPending=false;displayManual=v==='portrait'?'portrait':'landscape';stageLayout();startupSync();
 if(v==='immersive'&&!realFullscreen())void stageFullscreen();
}
function initMobileInput(){
 floatModeSet(floatMode);document.getElementById('joyMode').onclick=()=>floatModeSet(floatMode==='floating'?'fixed':'floating');
 document.getElementById('startImmersive').onclick=()=>startupChoose('immersive');
 document.getElementById('startManual').onclick=()=>startupChoose('landscape');
 document.getElementById('startPortrait').onclick=()=>startupChoose('portrait');
 startupSync();
}
function floatInspect(){return {mode:floatMode,active:floatId!==null,origin:floatOrigin,axes:[...floatAxes],startup:!document.getElementById('startupDisplay').hidden,zoom:cam?12.5/cam.radius:1};}
