// WORLD V · fictional Cloud Pass. Two genuine movement abilities, no loot grind.
let skyTrial=null;
const SKY_GAP=[1.15,3.05],SKY_ROCK=[-3.25,-2.15],SKY_AIR=2.6,SKY_EARTH=1.65,SKY_CRUISE_HEIGHT=1.8,SKY_RISE=.5,SKY_LAND=.5;
function skySlab(z,len){
 const slate=mat('sky slate','#6f8798'),grass=mat('sky jade floor','#a0b6ac'),edge=mat('sky edge','#547582');
 box('cloud island walkable stone',0,-.10,z,4.6,.20,len,grass);
 box('cloud island cliff lip',0,-.34,z,4.8,.30,len,slate);
 for(let i=0;i<5;i++){const x=(i-2)*.85;const o=cyl('hanging ancient basalt',x,-1.1-(i%2)*.24,z+(i%3-1)*len*.17,.96,.23,1.7+(i%3)*.45,edge,null,6);o.rotation.z=(i-2)*.07;}
 for(const s of [-1,1])for(let i=0;i<Math.floor(len/1.0);i++){const zz=z-len/2+.5+i;box('jade edge paving',s*2.06,.035,zz,.30,.07,.82,slate);}
}
function skyScene(){
 scene.clearColor=B.Color4.FromHexString('#526984ff');scene.fogColor=C('#758da1');scene.fogDensity=.017;scene.ambientColor=C('#c0cbd9');
 const sun=scene.lights.find(l=>l.name==='moon light');sun.diffuse=C('#ffdfaa');sun.intensity=1.30;
 const sky=scene.lights.find(l=>l.name==='sky');sky.diffuse=C('#e8f4ff');sky.groundColor=C('#7a8eaa');
 skySlab(5.875,5.65);skySlab(-3.925,10.15);
 const cloud=mat('cloud sea','#c4dae1',.22),distant=mat('distant peaks','#718c9e'),light=mat('sky amber','#ffdc9c',.7),jade=mat('sky trail','#a7ffce',.7);
 for(let i=0;i<24;i++){const s=i%2?1:-1,z=8.5-Math.floor(i/2)*1.65;const o=sph('low sea cloud',s*(3.9+(i%3)*1.3),-2.0+(i%4)*.15,z,3.9,1.0,2.55,cloud,null,6);shadow.removeShadowCaster(o);}
 for(let i=0;i<9;i++){const o=cyl('floating distant peak',-13+i*3.25,-1.8,-13-(i%3)*2.2,.5,3.4,6.0+(i%3)*1.1,distant,null,5);shadow.removeShadowCaster(o);}
 for(const z of [3.25,.95])for(const s of [-1,1]){cyl('cliff warning pedestal',s*1.9,.25,z,.32,.46,.5,mat('sky pillar','#587784'),null,6);sph('cliff pearl',s*1.9,.65,z,.26,.28,.26,light,null,7);}
 // Solid rock gate fills the actual movement corridor. No flying over or around it.
 const rockMat=mat('cloud pass old rock','#576c7b');
 for(let i=0;i<5;i++){const o=box('solid stone curtain',-1.8+i*.9,1.26,-2.7,.91,2.52,1.10,rockMat,null,(i-2)*.04);o.rotation.z=(i-2)*.035;}
 for(const s of [-1,1]){box('earth seal pillar',s*1.95,.55,-2.02,.25,1.10,.23,mat('sky trim','#aa966c'));sph('earth seal pearl',s*1.95,1.25,-2.02,.22,.28,.22,jade,null,7);}
 const altar=group('cloud pass moon altar',1.22,0,-6.65);
 cyl('altar foot',0,.15,0,.90,1.15,.30,mat('sky altar','#8194a0'),altar,10);
 cyl('altar column',0,.61,0,.28,.43,.63,mat('sky altar','#8194a0'),altar,8);
 const pearl=sph('moon heart',0,1.15,0,.48,.60,.48,light,altar,10);shadow.removeShadowCaster(pearl);
 gate(.35,-8.8);moon();
 let sharedLantern=null;const platformLanterns=[];
 for(const z of [5.8,-.6,-5.0])for(const s of [-1,1]){
  const lamp=lantern(s*2.0,1.05,z);platformLanterns.push(lamp);
  if(z===5.8&&s===-1)sharedLantern=lamp;
  box('cloud lantern post',s*2.0,.49,z,.08,.98,.08,mat('sky wood','#7f6752'));
 }
 const sharedBody=sharedLantern.getChildMeshes().find(m=>m.name==='body');
 const sharedTassel=sharedLantern.getChildMeshes().find(m=>m.name==='tassel');
 const trace=group('cloud ability surface trace',0,.04,0);const ring=cyl('ability luminous ground seal',0,0,0,.86,.86,.025,jade,trace,20);shadow.removeShadowCaster(ring);
 const wisps=[];for(let i=0;i<5;i++){const q=sph('ability orbit mote',0,0,0,.14,.14,.14,jade,trace,5);shadow.removeShadowCaster(q);wisps.push(q);}
 trace.setEnabled(false);hero=heroModel(.3,6.1,3);
 skyTrial={clock:0,ability:'ground',timer:0,safe:[.3,6.1],gap:false,earth:false,awakened:false,finished:false,blocked:0,recoveries:0,launches:0,burrows:0,cruiseAge:0,landing:null,landings:0,deniedLandings:0,resonance:null,companion:null,reflection:{opens:0,last:null},moment:{phase:'unseen',hold:0,starts:0,interruptions:0,completions:0,body:sharedBody,tassel:sharedTassel,original:sharedBody.material,local:null,anchor:sharedLantern,platformLanterns},trace,wisps,pearl,history:[]};
}
function skyInside(z,range){return z>range[0]&&z<range[1];}
function skyCross(a,b,range){return Math.max(a,b)>range[0]&&Math.min(a,b)<range[1];}
function skySafe(z){return !skyInside(z,SKY_GAP)&&!skyInside(z,SKY_ROCK);}
// Only after completing the original trial: no countdown, deliberate landing on clear stone.
function skyCanLand(z){const m=.15;return !skyInside(z,[SKY_GAP[0]-m,SKY_GAP[1]+m])&&!skyInside(z,[SKY_ROCK[0]-m,SKY_ROCK[1]+m]);}
function skyEase(t){t=Math.max(0,Math.min(1,t));return t*t*(3-2*t);}
function skyFly(){
 const s=skyTrial;if(!s||mode!=='playing'||loreOpen()||npcOpen())return;
 if(s.finished&&s.ability==='air'){
  if(s.landing)return;
  if(!skyCanLand(hero.root.position.z)){s.deniedLandings++;tell('此处不可降落 · 请飞到平坦石台');return;}
  s.landing={from:hero.root.position.y,elapsed:0};releaseMovement();tell('收风落地');return;
 }
 if(s.ability!=='ground')return;
 s.ability='air';s.timer=s.finished?0:SKY_AIR;s.cruiseAge=0;s.landing=null;s.launches++;s.safe=[hero.root.position.x,hero.root.position.z];fxEmit('jump');tell(s.finished?'御风云游 · 点击「落」回到地面':'御风而起 · 控制方向飞过断崖');skyHud();
}
// Optional post-story spatial puzzle; no loot, extra stages or permanent stat changes.
const SKY_RESONANCE={cloud:{x:.8,y:1.8,z:2.1,r:.48,hold:.9},stone:{x:-.8,z:-2.7,r:.38}};
// Art only: saturated unlit jade/gold, geometric silhouettes instead of near-white beads.
// Use compact original-engine geometry, no postprocess or extra light/shadow pass.
function skySealMaterial(name,hex){
 const m=mat(name,hex);m.disableLighting=true;m.diffuseColor=C(hex).scale(.24);
 m.emissiveColor=C(hex).scale(.88);m.specularColor=C('#000000');m.ambientColor=C('#000000');return m;
}
function skySealMesh(o){shadow.removeShadowCaster(o);o.receiveShadows=false;return o;}
function skySealRing(n,d,th,m,parent,y=0){
 return skySealMesh(finish(B.MeshBuilder.CreateTorus(n,{diameter:d,thickness:th,tessellation:12},scene),0,y,0,m,parent,false));
}
function skyResonanceStart(s){
 if(!s.finished||s.resonance)return;
 const a=SKY_RESONANCE.cloud,b=SKY_RESONANCE.stone;
 const cyan=skySealMaterial('resonance cloud jade','#13d9bd'),amber=skySealMaterial('resonance stone gold','#efa62a');
 const deep=skySealMaterial('resonance deep jade','#126a6c'),ochre=skySealMaterial('resonance deep gold','#99501b');
 const cloud=group('cloud breath seal',a.x,a.y,a.z);
 const stone=group('earth pulse seal',b.x,2.63,b.z);
 skySealRing('cloud circular seal',.67,.105,cyan,cloud);
 skySealMesh(sph('cloud jade heart',0,0,0,.23,.17,.23,deep,cloud,5));
 // Vertical diamond frame with a solid warm center. Keep the original mark anchor.
 for(let i=0;i<4;i++){
  const theta=Math.PI/4+i*Math.PI/2;
  const o=skySealMesh(box('stone diamond frame',.205*Math.cos(theta),.205*Math.sin(theta),0,.30,.075,.095,amber,stone));
  o.rotation.z=theta+Math.PI/2;
 }
 const core=skySealMesh(box('stone diamond heart',0,0,0,.18,.18,.13,ochre,stone));core.rotation.z=Math.PI/4;
 const halo=group('moon heart resonance witness',1.22,1.15,-6.65);
 const r1=skySealRing('witness cloud ring',.86,.067,cyan,halo,.03);
 const r2=skySealRing('witness stone ring',.70,.058,amber,halo,-.045);
 r1.rotation.z=.22;r2.rotation.z=-.22;halo.setEnabled(false);
 s.resonance={phase:'seeking',cloud:false,stone:false,hold:0,order:[],cloudNode:cloud,stoneNode:stone,completions:0,art:{cyan,amber,halo,r1,r2,age:0}};
 tell('云石共鸣 · 空中驻留云息，循金印遁入岩心，顺序不限');
}
function skyResonanceWitness(s){
 const a=s.resonance.art;a.age=0;a.halo.setEnabled(true);a.halo.scaling.setAll(.86);
 s.pearl.material=a.cyan;
}
function skyResonanceArtStep(s,dt){
 const q=s.resonance;if(!q||q.phase!=='complete')return;
 const a=q.art;a.age=Math.min(2.4,a.age+dt);
 const u=a.age/2.4,soft=Math.sin(Math.PI*u);
 a.halo.scaling.setAll(.86+.14*skyEase(Math.min(1,a.age/.45))+.12*soft);
 a.r1.rotation.y=.5*skyEase(u);a.r2.rotation.y=-.5*skyEase(u);
 // Once settled, the mark persists without continuous flashing or camera motion.
}
function skyResonanceArtInspect(q){
 if(!q)return null;
 const a=q.art;
 return {cloudColor:a.cyan.emissiveColor.asArray(),stoneColor:a.amber.emissiveColor.asArray(),
  unlit:a.cyan.disableLighting&&a.amber.disableLighting,cloudMeshes:q.cloudNode.getChildMeshes().length,
  stoneMeshes:q.stoneNode.getChildMeshes().length,witnessMeshes:a.halo.getChildMeshes().length,
  witnessVisible:a.halo.isEnabled(),age:a.age,scale:a.halo.scaling.x,angles:[a.r1.rotation.y,a.r2.rotation.y]};
}
function skyResonanceStep(s,r,dt,moving,previous){
 const q=s.resonance;if(!q||q.phase!=='seeking')return;
 const a=SKY_RESONANCE.cloud,b=SKY_RESONANCE.stone;
 const cloudReady=s.ability==='air'&&!s.landing&&!moving&&Math.abs(r.position.y-a.y)<.14&&Math.hypot(r.position.x-a.x,r.position.z-a.z)<=a.r;
 if(!q.cloud){
  q.hold=cloudReady?Math.min(a.hold,q.hold+dt):0;
  q.cloudNode.rotation.y+=dt*1.7;q.cloudNode.scaling.setAll(1+.24*q.hold/a.hold);
  if(q.hold>=a.hold-1e-8){q.hold=a.hold;q.cloud=true;q.order.push('cloud');q.cloudNode.setEnabled(false);tell('云息已凝 · 云石共鸣');}
 }
 // Intersect the swept step with the visible stone mark's horizontal circle.
 // Require actual deep underground travel, not surface proximity or a jump.
 if(!q.stone&&s.ability==='earth'&&r.position.y<-1.4&&moving){
  const dx=r.position.x-previous.x,dz=r.position.z-previous.z,len=dx*dx+dz*dz;
  const u=len?Math.max(0,Math.min(1,((b.x-previous.x)*dx+(b.z-previous.z)*dz)/len)):0;
  if(Math.hypot(previous.x+u*dx-b.x,previous.z+u*dz-b.z)<=b.r){
   q.stone=true;q.order.push('stone');q.stoneNode.setEnabled(false);tell('岩心已应 · 云石共鸣');
  }
 }
 if(q.cloud&&q.stone){q.phase='return';tell('双印共鸣 · 回月心石见证');}
}
// A voluntary post-story companion. Purely local presentation, no reward or collision authority.
function skyCompanionBirth(s){
 if(s.companion||s.resonance?.phase!=='complete'||s.resonance.art.age<2.4)return;
 const root=group('cloud spirit companion',-1.12,.65,-6.0);
 const pearl=skySealMaterial('companion soft jade','#72d8c4'),cream=skySealMaterial('companion cloud cream','#f0e7cc'),ink=skySealMaterial('companion ink eyes','#23354d');
 const body=group('cloud spirit body',0,0,0,root),eyes=[];
 body.scaling.setAll(1.30);
 skySealMesh(sph('cloud spirit heart',0,0,0,.48,.36,.40,pearl,body,6));
 for(const side of [-1,1]){
  skySealMesh(sph('cloud spirit cloud cheek',side*.19,-.045,0,.23,.22,.25,cream,body,5));
  eyes.push(skySealMesh(sph('cloud spirit eye',side*.087,.035,.181,.055,.068,.032,ink,body,4)));
 }
 const crest=skySealMesh(sph('cloud spirit crest',0,.20,-.04,.10,.17,.10,cream,body,4));crest.rotation.z=.22;
 s.companion={root,body,eyes,following:false,waiting:false,clock:0,toggles:0,reunions:0,hiddenFrames:0,side:1,gesture:'idle',gestureAge:0,gestures:0,blink:1};
}
function skyCompanionTarget(r,q){
 // Preserve the terrain-safe longitudinal slice. Hysteresis prevents side jitter.
 if(r.position.x>.76)q.side=-1;else if(r.position.x<.42)q.side=1;
 const x=clampView(r.position.x+q.side*.68,-1.52,1.52);
 return V(x,Math.max(.0,r.position.y)+.65,r.position.z);
}
function skyCompanionReact(q,kind){
 q.gesture=kind;q.gestureAge=0;q.gestures++;
}
function skyCompanionPose(q,dt){
 const duration=q.gesture==='rest'?.65:.85;
 q.gestureAge=Math.min(duration,q.gestureAge+dt);
 const pulse=q.gesture==='idle'?0:Math.sin(Math.PI*q.gestureAge/duration);
 if(q.gestureAge>=duration)q.gesture='idle';
 const calm=q.following?1:.55,base=1.30;
 q.body.scaling.set(base*(1+.09*pulse),base*(1-.12*pulse),base*(1+.09*pulse));
 q.body.position.y=.045*calm*Math.sin(q.clock*3)+(q.following?.12:0)+(q.gesture==='rest'?.02:.18)*pulse;
 q.body.rotation.z=.065*calm*Math.sin(q.clock*2.3)+.12*pulse;
 const pos=q.root.position;
 // The little face reads from the existing game camera, without moving the camera.
 const yaw=Math.atan2(cam.position.x-pos.x,cam.position.z-pos.z);
 q.body.rotation.y=yaw;
 const cycle=q.clock%3.6;
 q.blink=cycle>3.42?1-.88*Math.sin(Math.PI*(cycle-3.42)/.18):1;
 for(const eye of q.eyes)eye.scaling.y=.068*q.blink;
}
function skyCompanionStep(s,r,dt){
 skyCompanionBirth(s);
 const q=s.companion;if(!q)return;
 q.clock+=dt;
 if(q.following){
  if(s.ability==='earth'){
   q.waiting=true;q.hiddenFrames++;q.root.setEnabled(false);return;
  }
  const target=skyCompanionTarget(r,q);
  if(q.waiting){
   // Wait unseen during the entire underground passage; rejoin only after emergence.
   q.root.position.copyFrom(target);q.waiting=false;q.reunions++;q.root.setEnabled(true);skyCompanionReact(q,'reunion');
   tell('云灵在石台等你 · 又见面了');
  }else{
   const p=q.root.position,blend=1-Math.exp(-dt*8);
   const z=p.z+(target.z-p.z)*blend;
   // Follow airborne crossing, but never visibly drift across rock or grounded cliff.
   if(skyCross(p.z,z,SKY_ROCK)||(s.ability==='ground'&&skyCross(p.z,z,SKY_GAP))){
    p.copyFrom(target);
   }else{
    p.x+=(target.x-p.x)*blend;p.y+=(target.y-p.y)*blend;p.z=z;
   }
  }
 }else{
  q.root.position.y=.65;
 }
 skyCompanionPose(q,dt);
}
function skyCompanionInspect(s){
 const q=s.companion;return q?{following:q.following,waiting:q.waiting,visible:q.root.isEnabled(),position:q.root.position.asArray(),bob:q.body.position.y,tilt:q.body.rotation.z,clock:q.clock,toggles:q.toggles,reunions:q.reunions,hiddenFrames:q.hiddenFrames,meshes:q.root.getChildMeshes().length,side:q.side,gesture:q.gesture,gestureAge:q.gestureAge,gestures:q.gestures,scale:q.body.scaling.asArray(),yaw:q.body.rotation.y,blink:q.blink,eyes:q.eyes.map(e=>e.scaling.y)}:null;
}
// One optional shared discovery, not a new collectible. Existing lamp geometry only.
function skyMomentReady(s,r){
 const q=s.companion;
 return s.resonance?.phase==='complete'&&s.ability==='ground'&&!moving&&q?.following&&!q.waiting&&q.root.isEnabled()&&
  Math.hypot(r.position.x+2,r.position.z-5.8)<.98&&
  Math.hypot(q.root.position.x-r.position.x,q.root.position.z-r.position.z)<.90;
}
function skyMomentStart(s){
 const m=s.moment;
 if(m.phase!=='unseen'||!skyMomentReady(s,hero.root))return;
 if(!m.local)m.local=m.original.clone('shared lantern unique jade material');
 m.phase='sharing';m.hold=0;m.starts++;
 m.body.material=m.local;m.tassel.material=m.local;
 tell('与云灵同赏灯火 · 静静驻足，也可随时离开');
}
function skyMomentStep(s,r,dt){
 const m=s.moment;if(m.phase!=='sharing')return;
 if(!skyMomentReady(s,r)){
  m.phase='unseen';m.hold=0;m.interruptions++;
  m.local.diffuseColor.copyFrom(m.original.diffuseColor);m.local.emissiveColor.copyFrom(m.original.emissiveColor);
  m.body.material=m.original;m.tassel.material=m.original;
  tell('云灵随你继续前行');return;
 }
 m.hold=Math.min(1.2,m.hold+dt);
 const u=skyEase(m.hold/1.2);
 m.local.diffuseColor=B.Color3.Lerp(m.original.diffuseColor,C('#20c8ad'),u);
 m.local.emissiveColor=B.Color3.Lerp(m.original.emissiveColor,C('#20c8ad').scale(.35),u);
 if(m.hold>=1.2-1e-8){
  m.hold=1.2;m.phase='complete';m.completions++;skyCompanionReact(s.companion,'wonder');
  tell('一盏灯火 · 云灵与你共同见证');
 }
}
function skyMomentInspect(s){
 const m=s.moment;
 const lamps=scene.transformNodes.filter(n=>n.name==='red lantern');
 const other=lamps.filter(n=>n!==m.anchor);
 const platforms=other.filter(n=>m.platformLanterns.includes(n)),gates=other.filter(n=>!m.platformLanterns.includes(n));
 const isolated=n=>['body','tassel'].every(name=>n.getChildMeshes().some(x=>x.name===name&&x.material===m.original));
 return {phase:m.phase,hold:m.hold,starts:m.starts,interruptions:m.interruptions,completions:m.completions,
  color:m.body.material.diffuseColor.asArray(),emissive:m.body.material.emissiveColor.asArray(),
  unique:m.body.material!==m.original,matchingTassel:m.tassel.material===m.body.material,
  otherCount:other.length,platformOtherCount:platforms.length,gateOtherCount:gates.length,gateParents:gates.map(n=>n.parent?.name??null),othersOriginal:other.every(isolated),originalColor:m.original.diffuseColor.asArray()};
}
// A voluntary conclusion at the original gate. Reflect actual events, never award progress.
function skyReflectionReady(s,r){
 return s.finished&&s.ability==='ground'&&r.position.z<-7.95&&Math.abs(r.position.x-.35)<1.12;
}
function skyReflectionOpen(s){
 if(!skyReflectionReady(s,hero.root))return;
 const q=s.companion,record={total,memories:memories.size,stage,flight:s.gap,earth:s.earth,
  resonance:s.resonance?.phase==='complete',companion:!!q?.toggles,following:!!q?.following,lantern:s.moment.phase==='complete'};
 const lines=['从荒山醒来，走过古村、竹海与道观，你终于在云崖学会御风遁地。'];
 if(record.resonance)lines.push('云石相应，月心石记下了你的足迹。');
 if(record.companion)lines.push(record.following?'小云灵还在身边，愿与你继续云游。':'你曾与云灵结伴，今夜各自安歇。');
 if(record.lantern)lines.push('那盏青玉灯，仍为你们留着一抹微光。');
 lines.push('一路见闻 '+record.memories+' 篇 · 灵物 '+record.total+' 件','此程有尽，天地仍广。');
 const body=lines.join('\n');
 s.reflection.opens++;s.reflection.last={...record,body};
 near=null;document.getElementById('interact').disabled=true;releaseMovement();
 overlay('云门回望 · 一路有情',body,'继续云游','resume');
}
function skyObserve(){
 const s=skyTrial;if(!s||mode!=='playing'||loreOpen()||npcOpen()||s.ability!=='ground'||!near)return;
 if(near.id==='sky:reflection'){
  skyReflectionOpen(s);return;
 }
 if(near.id==='sky:shared-lantern'){
  skyMomentStart(s);near=null;document.getElementById('interact').disabled=true;skyHud();return;
 }
 if(near.id==='sky:companion'&&s.companion){
  const q=s.companion;q.following=!q.following;q.toggles++;skyCompanionReact(q,q.following?'greet':'rest');
  tell(q.following?'云灵同行 · 随你御风':'云灵歇息 · 等你回来');
  near=null;document.getElementById('interact').disabled=true;skyHud();return;
 }
 if(near.id==='sky:resonance'){
  if(!s.resonance)skyResonanceStart(s);
  else if(s.resonance.phase==='return'){s.resonance.phase='complete';s.resonance.completions++;skyResonanceWitness(s);tell('云石相应 · 天地同游');}
  near=null;document.getElementById('interact').disabled=true;skyHud();return;
 }
 if(near.id==='sky:earth'){
  s.ability='earth';s.timer=SKY_EARTH;s.burrows++;s.safe=[hero.root.position.x,hero.root.position.z];near=null;document.getElementById('interact').disabled=true;tell(s.awakened?'遁入山石 · 控制方向往返穿行':'遁入山石 · 向前穿过岩壁');
 }else if(near.id==='sky:moon'&&s.gap&&s.earth&&!s.awakened){
  const p=hero.root.position.clone(),rot=hero.root.rotation.y;hero.root.dispose(false);stage=4;hero=heroModel(p.x,p.z,4);hero.root.rotation.y=rot;s.awakened=true;gateReady=true;near=null;collected=3;hud();tell('御风入骨 · 飞僵觉醒！');document.getElementById('interact').disabled=true;
 }
}
function skyFinishAbility(s,r){
 if(!skySafe(r.position.z)){r.position.x=s.safe[0];r.position.z=s.safe[1];s.recoveries++;tell('回到安全处 · 再试一次就好');}
 s.ability='ground';s.timer=0;s.cruiseAge=0;s.landing=null;r.position.y=0;hero.body.rotation.x=0;hero.body.position.y=0;s.trace.setEnabled(false);fxEmit('land');
}
function skyHud(){
 const s=skyTrial;if(!s)return;
 document.getElementById('objective').textContent=s.finished?'云崖试炼 · 已完成':s.awakened?'飞僵觉醒 · 穿过云门':!s.gap?'御风越过断崖':!s.earth?'遁地穿过岩壁':'靠近月心石 · 觉醒飞僵';
 document.getElementById('rank').textContent=stage===4?'飞僵':'毛僵';document.getElementById('count').textContent=collected+' / 3';document.getElementById('progress').style.width=collected/3*100+'%';
 document.getElementById('hint').textContent=s.ability==='air'?(s.finished?(s.landing?'正在降落 · 稍候':'御风云游 · 点击「落」降到石台'):'御风 '+s.timer.toFixed(1)+' 秒 · 方向控制'):s.ability==='earth'?'遁地 '+s.timer.toFixed(1)+(s.awakened?' 秒 · 方向控制':' 秒 · 向前穿行'):!s.gap?'靠近断崖，点击「飞」，向前移动。':(!s.earth||near?.id==='sky:earth')?(s.awakened?'靠近岩壁，点击「遁」，控制方向穿行。':'靠近岩壁，点击「遁」，向前移动。'):s.finished?'自由云游 · 点击「飞」持续御风。':s.awakened?'云门已开，继续向前。':'月心石在岩壁之后。';
 const q=s.resonance;
 if(q){document.getElementById('objective').textContent=q.phase==='complete'?'云石共鸣 · 已见证':q.phase==='return'?'云石共鸣 · 回月心石':'云石共鸣 · '+(q.cloud?'云息✓':'云息○')+' '+(q.stone?'岩心✓':'岩心○');
  if(q.phase==='seeking'&&s.ability==='air'&&!q.cloud&&!s.landing)document.getElementById('hint').textContent=q.hold>0?'凝聚云息 '+Math.round(100*q.hold/SKY_RESONANCE.cloud.hold)+'% · 保持悬停':'青光云印 · 靠近后松开摇杆悬停';
  else if(q.phase==='seeking'&&s.ability==='earth'&&!q.stone)document.getElementById('hint').textContent='金光岩印 · 遁地穿过标记下方';
  else if(q.phase==='return'&&s.ability==='ground'&&near?.id!=='sky:earth')document.getElementById('hint').textContent='双印已应 · 回月心石见证';
 }
 if(s.moment.phase==='sharing')document.getElementById('hint').textContent='与云灵同赏灯火 · '+Math.round(s.moment.hold/1.2*100)+'% · 移动可离开';
 else if(near?.id==='sky:shared-lantern')document.getElementById('hint').textContent='云灵望向旧灯 · 点击「观 · 同赏」';
 else if(near?.id==='sky:reflection')document.getElementById('hint').textContent='云门仍在 · 点击「观 · 回望」回顾此程';
 document.getElementById('jump').textContent=s.ability==='earth'?'遁':s.finished&&s.ability==='air'?'落':'飞';
}
function skyStep(dt){
 const s=skyTrial,r=hero.root;elapsed+=dt;t+=dt;s.clock+=dt;
 const [dx,dz,power]=moveAxes(),before=r.position.z,previous={x:r.position.x,z:r.position.z};moving=!s.landing&&!!(dx||dz);
 const modeNow=s.ability;
 const cruising=modeNow==='air'&&s.finished;
 if(cruising){if(s.landing)s.landing.elapsed+=dt;else s.cruiseAge+=dt;}
 let height=modeNow==='air'?(cruising?(s.landing?s.landing.from*(1-skyEase(s.landing.elapsed/SKY_LAND)):SKY_CRUISE_HEIGHT*skyEase(s.cruiseAge/SKY_RISE)):2.35*Math.sin(Math.PI*Math.min(1,(SKY_AIR-s.timer+dt)/SKY_AIR))):modeNow==='earth'?-2.7*Math.min(1,(SKY_EARTH-s.timer+dt)/.19,s.timer/.18):0;
 if(moving){const v=V(dx*Math.sin(cam.alpha)-dz*Math.cos(cam.alpha),0,-dx*Math.cos(cam.alpha)-dz*Math.sin(cam.alpha)).normalize(),speed=(modeNow==='air'?5.8:modeNow==='earth'?4.8:4.25)*power;
  let z=clampView(before+v.z*speed*dt,-8.36,7.25);
  const gap=skyCross(before,z,SKY_GAP),wall=skyCross(before,z,SKY_ROCK);
  if((gap&&(modeNow!=='air'||height<.65))||(wall&&modeNow!=='earth')){
   z=before;s.blocked++;if(notice<=0)tell(wall?'岩壁不能飞越 · 靠近后点击「遁」':'断崖不可步行 · 点击「飞」');
  }
  r.position.x=clampView(r.position.x+v.x*speed*dt,-1.66,1.66);r.position.z=z;r.rotation.y=Math.atan2(v.x,v.z);
 }
 if(modeNow==='air'&&before>SKY_GAP[0]&&r.position.z<=SKY_GAP[0]&&!s.gap){s.gap=true;collected++;s.history.push({type:'flight',height,from:before,to:r.position.z});tell('御风越过断崖！');}
 if(modeNow==='earth'&&before>SKY_ROCK[0]&&r.position.z<=SKY_ROCK[0]&&s.gap&&!s.earth){s.earth=true;collected++;s.history.push({type:'earth',height,from:before,to:r.position.z});tell('遁地穿石 · 月心石就在前方！');}
 if(modeNow==='ground'){r.position.y=0;hero.body.position.y=Math.max(0,Math.sin(s.clock*(moving?10:3.8)))*(moving?.24:.04);hero.body.rotation.x=0;if(skySafe(r.position.z))s.safe=[r.position.x,r.position.z];}
 else{r.position.y=height;hero.body.position.y=0;hero.body.rotation.x=modeNow==='air'?(cruising?(moving?.20:.06):.20):0;if(cruising){if(s.landing&&s.landing.elapsed>=SKY_LAND){s.landings++;skyFinishAbility(s,r);}}else{s.timer=Math.max(0,s.timer-dt);if(s.timer===0)skyFinishAbility(s,r);}}
 skyResonanceStep(s,r,dt,moving,previous);skyResonanceArtStep(s,dt);skyCompanionStep(s,r,dt);skyMomentStep(s,r,dt);
 hero.body.rotation.z=Math.sin(s.clock*3)*.025;hero.tag.rotation.x=Math.sin(s.clock*6)*.18;
 for(const a of hero.arms)a.rotation.x=s.ability==='air'?.42:.12;
 s.trace.setEnabled(s.ability!=='ground');s.trace.position.set(r.position.x,.045,r.position.z);for(let i=0;i<s.wisps.length;i++){const a=s.clock*4+i*2*Math.PI/5;s.wisps[i].position.set(Math.cos(a)*.62,.11+Math.sin(a*2)*.06,Math.sin(a)*.62);}
 s.pearl.rotation.y=s.clock*.85;s.pearl.position.y=1.15+.07*Math.sin(s.clock*2);
 near=null;const btn=document.getElementById('interact');if(s.ability==='ground'&&s.gap&&((r.position.z>=SKY_ROCK[1]&&r.position.z<-1.05)||(s.awakened&&r.position.z<=SKY_ROCK[0]&&r.position.z>SKY_ROCK[0]-.9))){near={id:'sky:earth',label:'遁地穿石'};btn.textContent='遁 · 穿石';}
 else if(s.ability==='ground'&&s.earth&&!s.awakened&&Math.hypot(r.position.x-1.22,r.position.z+6.65)<1.35){near={id:'sky:moon',label:'月心石'};btn.textContent='观 · 月心石';}
 else if(s.finished&&s.ability==='ground'&&Math.hypot(r.position.x-1.22,r.position.z+6.65)<1.35&&(!s.resonance||s.resonance.phase==='return')){near={id:'sky:resonance',label:'云石共鸣'};btn.textContent=s.resonance?'观 · 见证':'观 · 共鸣';}
 else if(skyReflectionReady(s,r)){
  near={id:'sky:reflection',label:'云门回望'};btn.textContent='观 · 回望';
 }
 else if(s.moment.phase==='unseen'&&skyMomentReady(s,r)){
  near={id:'sky:shared-lantern',label:'云灵同赏灯火'};btn.textContent='观 · 同赏';
 }
 else if(s.moment.phase!=='sharing'&&s.ability==='ground'&&s.companion?.root.isEnabled()&&Math.hypot(r.position.x-s.companion.root.position.x,r.position.z-s.companion.root.position.z)<1.0){
  near={id:'sky:companion',label:s.companion.following?'云灵歇息':'云灵同行'};btn.textContent=s.companion.following?'观 · 歇息':'观 · 同行';
 }
 btn.disabled=!near;if(!near)btn.textContent='观';
 const targetZ=clampView(r.position.z-2,-5.5,5);cam.target.z+=(targetZ-cam.target.z)*Math.min(1,dt*5);cam.target.x+=(r.position.x*.22-cam.target.x)*Math.min(1,dt*5);cam.target.y+=(1.05+Math.max(0,r.position.y)*.32-cam.target.y)*Math.min(1,dt*4);
 skyHud();
 if(!s.finished&&s.awakened&&s.ability==='ground'&&r.position.z<-7.95&&Math.abs(r.position.x-.35)<1.12){s.finished=true;skyHud();chapterNotice('飞天遁地 · 云门初开','毛僵学会了御风与遁地，踏云而行，成为飞僵。\n本次收集 '+total+' 件灵物 · 一路见闻 '+memories.size+' 篇','再走一遍','restart');}
 if(notice>0){notice-=dt;if(notice<=0)document.getElementById('toast').textContent='';}
}
function skyInspect(){const s=skyTrial;return s?{ability:s.ability,timer:s.timer,gap:s.gap,earth:s.earth,awakened:s.awakened,finished:s.finished,blocked:s.blocked,recoveries:s.recoveries,launches:s.launches,burrows:s.burrows,cruising:s.finished&&s.ability==='air',cruiseAge:s.cruiseAge,landing:s.landing?{...s.landing}:null,landings:s.landings,deniedLandings:s.deniedLandings,safe:s.safe.slice(),history:s.history.slice(),trace:s.trace.isEnabled(),companion:skyCompanionInspect(s),moment:skyMomentInspect(s),reflection:{opens:s.reflection.opens,last:s.reflection.last?{...s.reflection.last}:null},resonance:s.resonance?{phase:s.resonance.phase,cloud:s.resonance.cloud,stone:s.resonance.stone,hold:s.resonance.hold,order:s.resonance.order.slice(),completions:s.resonance.completions,cloudVisible:s.resonance.cloudNode.isEnabled(),stoneVisible:s.resonance.stoneNode.isEnabled(),art:skyResonanceArtInspect(s.resonance)}:null}:null;}
