// Orbit only on the game canvas; control buttons never enter this gesture map.
const viewTouches=new Map();const clampView=(v,a,b)=>Math.max(a,Math.min(b,v));
const gapView=()=>{const p=[...viewTouches.values()];return p.length===2?Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y):0};
function clearView(){viewTouches.clear();}
function resetView(){if(cam){cam.alpha=Math.PI/2;cam.beta=.92;cam.radius=12.5;}clearView();}
canvas.addEventListener('pointerdown',e=>{if(!cam||chapter===0||mode!=='playing'||viewTouches.size>=2||(e.pointerType==='mouse'&&e.button!==0))return;e.preventDefault();viewTouches.set(e.pointerId,{x:e.clientX,y:e.clientY});try{canvas.setPointerCapture(e.pointerId)}catch(_){}});
canvas.addEventListener('pointermove',e=>{const prev=viewTouches.get(e.pointerId);if(!prev||!cam||mode!=='playing')return;e.preventDefault();const oldGap=gapView();viewTouches.set(e.pointerId,{x:e.clientX,y:e.clientY});if(viewTouches.size===1){cam.alpha=Math.PI/2+Math.atan2(Math.sin(cam.alpha-Math.PI/2-(e.clientX-prev.x)*.008),Math.cos(cam.alpha-Math.PI/2-(e.clientX-prev.x)*.008));cam.beta=clampView(cam.beta-(e.clientY-prev.y)*.006,.52,1.28);}else{const gap=gapView();if(oldGap>4&&gap>4)cam.radius=clampView(cam.radius*oldGap/gap,9,18);}});
for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>viewTouches.delete(e.pointerId));
canvas.addEventListener('wheel',e=>{if(!cam||mode!=='playing')return;e.preventDefault();cam.radius=clampView(cam.radius*Math.exp(e.deltaY*.001),9,18);},{passive:false});
document.getElementById('viewReset').onclick=resetView;
