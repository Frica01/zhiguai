let x=0,z=-7.1,steps=0,phase=0,third=true,camActual=[0,1.68,-7.1],cameraDistance=0,storyUntil=0,seenStory=new Set(),storyHistory=[],interactionTarget=null,interactions=[],stick=null,stickX=0,stickY=0,fullResult='not-requested';
const legacyStory=/*LEGACY_STORY*/;
const blockers=[
 ...H.objects.map(o=>({x:o.x,z:o.z,rot:o.rot,w:o.open?1.85:.98,d:2.30,kind:'coffin'})),
 {x:0,z:2.27,rot:0,w:2.18,d:.83,kind:'altar'},
 ...[-1,1].flatMap(s=>[{x:s*5.65,z:0,rot:0,w:.24,d:6.4,kind:'wall'},{x:s*3.7,z:-3.19,rot:0,w:.49,d:.51,kind:'pillar'},{x:s*4.95,z:-2.75,rot:0,w:.20,d:.23,kind:'pillar'}]),
 {x:0,z:3.20,rot:0,w:11.3,d:.24,kind:'wall'}];
function inside(o,xx,zz,r){const dx=xx-o.x,dz=zz-o.z,c=Math.cos(o.rot),s=Math.sin(o.rot),u=dx*c-dz*s,v=dx*s+dz*c;return Math.abs(u)<o.w/2+r&&Math.abs(v)<o.d/2+r;}
function allowed(xx,zz,r=.32){return xx>=-5.12&&xx<=5.12&&zz>=-9&&zz<=2.73&&!blockers.some(o=>inside(o,xx,zz,r));}
function groundAt(xx,zz){if(Math.abs(xx)>5.66)return -.02;if(zz>=-3.21)return .078;if(Math.abs(xx)<2.4&&zz>=-4.26)return -.02+.098*clamp((zz+4.26)/1.05,0,1);return -.02;}
function foot(){} // Original gait contact count retained; old audio cue not yet ported.
 /*LEGACY_GAIT*/
function showLine(id,speaker,text,seconds){if(seenStory.has(id))return;seenStory.add(id);storyHistory.push({id,speaker,text});$('#storyline').textContent=speaker+' · '+text;storyUntil=performance.now()+seconds*1000;}
function updateStory(){if(performance.now()>storyUntil)$('#storyline').textContent='';
 if(z>-5.4&&z<-3.3&&!seenStory.has('white'))showLine('white',...legacyStory.white.slice(0,2),Number(legacyStory.white[2]));
 if(z>=-2.7&&!seenStory.has('home')&&performance.now()>storyUntil)showLine('home',...legacyStory.home.slice(0,2),Number(legacyStory.home[2]));
 interactionTarget=null;let best=Infinity;for(const o of H.objects){let d=Math.hypot(x-o.x,z-o.z);if(d<1.85&&d<best){best=d;interactionTarget={kind:'coffin',open:o.open,x:o.x,z:o.z};}}
 const d=Math.hypot(x,z-2.27);if(d<1.75&&d<best)interactionTarget={kind:'altar'};
 $('#interact').disabled=!interactionTarget;$('#nearHint').textContent=interactionTarget?(interactionTarget.kind==='altar'?'祭坛 · 查看三清画像':'棺材 · 查看'):'';
}
function playerStep(dt){let f=(keys.has('w')||keys.has('arrowup')?1:0)-(keys.has('s')||keys.has('arrowdown')?1:0)-stickY,side=(keys.has('a')||keys.has('arrowleft')?1:0)-(keys.has('d')||keys.has('arrowright')?1:0)-stickX;const len=Math.hypot(f,side);gait.step(dt,f,side,len);p=[x,groundAt(x,z)+1.58+gait.inspect().lift*.65,z];updateStory();}
function resetPlayer(i=0){const positions=[[0,-7.1],[0,-2.9],[2.2,-2.98],[0,.40]];[x,z]=positions[i]??positions[0];if(!allowed(x,z)){x=0;z=-2.9;}yaw=0;pitch=0;gait.reset();steps=phase=0;p=[x,groundAt(x,z)+1.58,z];}
function gameView(){const g=gait.inspect(),y=groundAt(x,z);p=[x,y+1.58+g.lift*.65,z];let c=Math.cos(pitch),f=[Math.sin(yaw)*c,Math.sin(pitch),Math.cos(yaw)*c],eye=p.slice(),look=p.map((v,k)=>v+f[k]);cameraDistance=0;
 if(third){const ty=y+1.35+g.lift*.22,tilt=clamp(.28-pitch,.10,.65),dir=[Math.sin(yaw)*Math.cos(tilt),-Math.sin(tilt),Math.cos(yaw)*Math.cos(tilt)];for(let d=.12;d<=3.36;d+=.12){const q=[x-dir[0]*d,ty-dir[1]*d,z-dir[2]*d];if(q[1]<groundAt(q[0],q[2])+.25||!allowed(q[0],q[2],.14))break;cameraDistance=d;}if(cameraDistance>=1.32){eye=[x-dir[0]*cameraDistance,ty-dir[1]*cameraDistance,z-dir[2]*cameraDistance];look=[x,ty+.10,z];}}
 const avatar=third&&cameraDistance>=1.32;R.heroPose({x,y:y+g.lift,z,yaw,visible:avatar,active:g.active,phase:g.phase});R.setView(eye,look);camActual=eye;
}
const score=new Audio();score.src=RebirthAssets.music;score.loop=true;score.volume=.33;let musicWanted=false,musicError=null;
function musicToggle(on){musicWanted=on;if(on&&!document.hidden)score.play().catch(e=>musicError=String(e));else score.pause();}
document.addEventListener('visibilitychange',()=>{if(document.hidden){score.pause();keys.clear();releaseStick();}else if(musicWanted)score.play().catch(e=>musicError=String(e));});
window.addEventListener('pagehide',()=>{score.pause();releaseStick();keys.clear();});
function playerInfo(){return{position:[x,groundAt(x,z),z],gait:gait.inspect(),mode:third?'third':'first',camera:camActual,cameraDistance,hero:R?.heroInfo(),collisionFree:allowed(x,z),story:storyHistory.slice(),target:interactionTarget,interactions:interactions.slice(),stick:[stickX,stickY],fullResult,music:{wanted:musicWanted,paused:score.paused,time:score.currentTime,error:musicError}};}
$('#perspective').onclick=()=>{third=!third;$('#perspective').textContent=third?'第三人称':'第一人称';$('#perspective').setAttribute('aria-pressed',String(third));};
$('#full').onclick=async()=>{try{if(document.fullscreenElement){await document.exitFullscreen();fullResult='exited';}else if(document.documentElement.requestFullscreen){await document.documentElement.requestFullscreen();fullResult='entered';try{await screen.orientation?.lock?.('landscape');}catch{}}else fullResult='css-fallback';}catch(e){fullResult='css-fallback';}};
$('#interact').onclick=()=>{if(!interactionTarget)return;interactions.push({...interactionTarget});if(interactionTarget.kind==='altar')showLine('altar','小僵尸','三清画像静静望着堂中。',3.5);else showLine('coffin','小僵尸',interactionTarget.open?'这口棺材，倒像是给我留的。':'这口棺材，还系着红绳。',3.5);};
$('#restart').onclick=()=>{resetPlayer(0);seenStory.clear();storyHistory=[];interactions=[];storyUntil=0;$('#storyline').textContent='';releaseStick();keys.clear();};
const stickEl=$('#stick'),knob=stickEl.querySelector('i');
function releaseStick(){stick=null;stickX=stickY=0;knob.style.transform='';}
function stickMove(e){if(e.pointerId!==stick)return;const b=stickEl.getBoundingClientRect(),dx=e.clientX-b.left-b.width/2,dy=e.clientY-b.top-b.height/2,m=Math.hypot(dx,dy),radius=b.width*.32,k=m>radius?radius/m:1;stickX=dx*k/radius;stickY=dy*k/radius;knob.style.transform='translate('+dx*k+'px,'+dy*k+'px)';}
stickEl.addEventListener('pointerdown',e=>{if(stick!==null)return;stick=e.pointerId;stickEl.setPointerCapture(stick);stickMove(e);});stickEl.addEventListener('pointermove',stickMove);for(const n of ['pointerup','pointercancel','lostpointercapture'])stickEl.addEventListener(n,e=>{if(e.pointerId===stick)releaseStick();});
