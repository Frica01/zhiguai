// LIVING I: original real-time coffin animation, no new asset dependency.
// The existing gameplay actor is animated and handed back to the player.
let awakening=null,awakeCoffin=null;
const loreEntries=new Map([['coffin-custom',{title:'棺与葬俗',kind:'文化常识 · 原创演绎',body:'棺木是安置逝者的丧葬器物。不同时代、地区的葬俗各有差异。本作中小僵尸从棺中苏醒，是原创志怪故事，并非现实习俗。'}]]);
const discoveredLore=new Set(),interactables=new Map();
function registerInteractable(entry){if(!entry.id||typeof entry.onObserve!=='function')throw Error('invalid interactable');interactables.set(entry.id,entry);}
function discoverLore(id){if(!loreEntries.has(id))return false;discoveredLore.add(id);const b=document.getElementById('lorePeek');b.hidden=false;b.textContent='志怪见闻 '+discoveredLore.size;return true;}
function closeLore(){document.getElementById('loreCard').hidden=true;releaseMovement();}
function resetLore(){discoveredLore.clear();document.getElementById('lorePeek').hidden=true;closeLore();}
function openLore(){if(!discoveredLore.size||mode!=='playing')return;const id=[...discoveredLore].at(-1),v=loreEntries.get(id);document.getElementById('loreTitle').textContent=v.title;document.getElementById('loreKind').textContent=v.kind;document.getElementById('loreBody').textContent=v.body;document.getElementById('loreCard').hidden=false;releaseMovement();}
document.getElementById('lorePeek').onclick=openLore;document.getElementById('loreClose').onclick=closeLore;
function makeAwakeCoffin(){
 const p=coffin(-2.8,5.7,-.2,false);p.scaling.set(1.40,2.60,1.48);
 const floor=p.getChildMeshes().find(m=>m.name==='coffin floor'),lid=p.getChildMeshes().find(m=>m.name==='coffin lid');
 floor.scaling.y=.4;
 const hinge=group('coffin lid hinge',-.59,.4,0,p);lid.parent=hinge;lid.position.set(.59,-.4,0);
 return {root:p,hinge,lid};
}
const easeAwake=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const blendAwake=(a,b,x)=>a+(b-a)*x;
function awakePoint(x,y,z){const p=awakeCoffin.root;p.computeWorldMatrix(true);return B.Vector3.TransformCoordinates(V(x,y,z),p.getWorldMatrix());}
function awakePose(a,b,u){
 const q=a.map((v,i)=>blendAwake(v,b[i],u));
 // Local coffin coordinates, body pitch, heading, scale, arm pitch.
 const p=awakePoint(q[0],q[1],q[2]);hero.root.position.copyFrom(p);hero.root.rotation.y=q[4]+awakeCoffin.root.rotation.y;hero.root.scaling.setAll(q[5]);
 hero.body.rotation.x=q[3];hero.body.rotation.z=0;hero.body.scaling.setAll(1);hero.body.position.y=0;for(const h of hero.arms)h.rotation.x=q[6];hero.tag.rotation.x=.08*Math.sin(awakening.time*4);
}
const awakePoses=[
 [0,.19,.75,-Math.PI/2,0,.86,.12],
 [0,.19,.75,-Math.PI/2,0,.86,.12],
 [0,.15,.06,-.35,0,.86,.12],
 [0,.035,0,0,Math.PI/2,.92,.48],
 [.12,.43,0,.20,Math.PI/2,.96,.55],
 [1.10,.43,0,.10,Math.PI/2,1,.35],
 [1.10,-.015,0,.13,Math.PI/2,1,.12],
 [2.10,-.015,-.12,0,Math.PI/2,1,.12]
];
const awakeTimes=[0,1.45,2.6,3.35,4.05,4.75,5.25,6.4];
const awakeNames=['rattle','opening','peek','climb','cross','drop','handoff'];
const awakeText=['月夜荒山，棺中传来细微响动。','棺盖轻轻开启……','咦，这是哪里？','小家伙努力爬了出来。','嘿咻！','终于站稳了。','月光照亮了前方的路。'];
function beginAwakening(){
 if(chapter!==1||!awakeCoffin)return;
 releaseMovement();closeLore();mode='intro';awakening={time:0,phase:'rattle',complete:false,skipped:false};document.body.classList.add('awakening');document.getElementById('introUi').hidden=false;
 hero.root.setEnabled(true);hero.disc.setEnabled(false);awakeStep(0);
}
function finishAwakening(skipped=false){
 if(mode!=='intro'||!awakening||awakening.complete)return;
 awakening.time=6.4;awakening.phase='handoff';awakening.complete=true;awakening.skipped=skipped;
 awakeCoffin.hinge.rotation.z=1.47;
 hero.root.position.set(.2,0,5.6);hero.root.rotation.set(0,0,0);hero.root.scaling.setAll(1);hero.root.setEnabled(true);hero.disc.setEnabled(true);
 hero.body.rotation.set(0,0,0);hero.body.position.set(0,0,0);hero.body.scaling.setAll(1);for(const a of hero.arms)a.rotation.x=.12;hero.tag.rotation.x=0;
 cam.target=V(0,1.05,3.6);resetView();releaseMovement();moving=false;mode='playing';document.body.classList.remove('awakening');document.getElementById('introUi').hidden=true;hud();tell('醒来吧，小僵尸！沿着月光去往山门。');
}
function awakeStep(dt){
 if(!awakening||awakening.complete||document.hidden)return;
 const a=awakening;a.time=Math.min(6.4,a.time+dt);const t0=a.time;
 if(t0>=6.4){finishAwakening();return;}
 let i=0;while(i<awakeTimes.length-2&&t0>=awakeTimes[i+1])i++;
 a.phase=awakeNames[i];document.getElementById('introCaption').textContent=awakeText[i];
 const u=easeAwake((t0-awakeTimes[i])/(awakeTimes[i+1]-awakeTimes[i]));
 awakePose(awakePoses[i],awakePoses[i+1],u);
 const opening=easeAwake((t0-.55)/1.0);
 awakeCoffin.hinge.rotation.z=1.47*opening+(t0<.55?Math.sin(t0*30)*.012:0);
 // Look around during peek and lean into the climb.
 if(i===2)hero.root.rotation.y=awakeCoffin.root.rotation.y+Math.PI/2*u+.16*Math.sin(u*Math.PI*2);
 if(i===5)hero.body.scaling.y=1-.11*Math.sin(Math.PI*u);
 const f=easeAwake((t0-5.25)/1.15);const close=awakePoint(.32,.40,0);
 cam.target=V(blendAwake(close.x,0,f),blendAwake(1.15,1.05,f),blendAwake(close.z,3.6,f));
 cam.alpha=blendAwake(.72,Math.PI/2,f);cam.beta=blendAwake(.92,.92,f);cam.radius=blendAwake(7.6,12.5,f);
 // Smooth final move to the exact original spawn point rather than teleporting.
 if(i===6){const start=awakePoint(1.10,-.015,0);hero.root.position=V(blendAwake(start.x,.2,u),Math.max(0,.10*Math.sin(Math.PI*u)),blendAwake(start.z,5.6,u));hero.root.rotation.y=blendAwake(Math.PI/2+awakeCoffin.root.rotation.y,0,u);}
}
document.getElementById('introSkip').onclick=()=>finishAwakening(true);
function awakeInspect(){return awakening?{time:awakening.time,phase:awakening.phase,complete:awakening.complete,skipped:awakening.skipped,lid:awakeCoffin.hinge.rotation.z,bodyPitch:hero.body.rotation.x,scale:hero.root.scaling.x}:null;}
