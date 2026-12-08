// LIVING IV · bounded, scene-local micro ecology. All meshes are preallocated.
// Separate random stream: no change to original world generation or gameplay RNG.
let ecology=null;
const ecoQA=new URLSearchParams(location.search).get('qa')==='1';
function ecoRandom(){ecology.seed=(Math.imul(ecology.seed,1664525)+1013904223)>>>0;return ecology.seed/4294967296;}
function ecoWing(parent,side,material,small=false){
 const p=group('wing pivot',side*(small?.16:.28),small?.22:.43,0,parent);
 const m=sph('soft wing',side*(small?.08:.13),0,-.02,small?.22:.39,small?.15:.23,small?.30:.49,material,p,3);
 m.rotation.y=side*.25;return p;
}
function ecoBird(id,x,z,small=false){
 const p=group(id,x,0,z),body=group(id+' body',0,0,0,p);
 const color=mat(small?'chick fluff':'hen chestnut',small?'#f8d36d':'#d6ad77'),wing=mat(small?'chick wing':'hen wing',small?'#ebbb4b':'#a9774c'),cream=mat('hen face','#e9c69b'),orange=mat('eco beak','#eaa64c'),eye=mat('eco eye','#332f3c');
 const size=small?.48:1;
 sph('eco bird torso',0,.34*size,0,.65*size,.62*size,.78*size,color,body,6);
 const head=group('eco head',0,.59*size,.27*size,body);
 sph('eco bird face',0,.10*size,0,.40*size,.42*size,.39*size,small?color:cream,head,5);
 const beak=cyl('eco beak',0,.09*size,.25*size,0,.17*size,.15*size,orange,head,4);beak.rotation.x=Math.PI/2;
 for(const s of [-1,1])sph('eco eye',s*.15*size,.14*size,.13*size,.065*size,.07*size,.05*size,eye,head,2);
 if(!small){sph('hen comb',0,.34,0,.12,.14,.18,mat('hen comb','#c75e4e'),head,3);sph('hen tail',0,.50,-.39,.33,.24,.37,wing,body,3).rotation.x=-.30;}
 const wings=[ecoWing(body,-1,wing,small),ecoWing(body,1,wing,small)];
 const feet=[];for(const s of [-1,1]){const a=group('eco foot',s*.13*size,.11*size,0,body);box('eco leg',0,0,0,.04*size,.21*size,.04*size,orange,a);box('eco toes',0,-.08*size,.08*size,.09*size,.05*size,.16*size,orange,a);feet.push(a);}
 return {root:p,body,head,wings,feet};
}
function ecoEgg(i){
 const root=group('eco egg slot '+i),white=mat('egg ivory','#fff0cf'),black=mat('egg charcoal','#49404f');
 const egg=sph('egg shell',0,.17,0,.23,.34,.23,white,root,5);
 const pieces=[];
 for(const s of [-1,1]){
  const p=group('shell fragment',0,.09,0,root);
  const m=cyl('shell shard',s*.07,0,0,.12,.20,.10,white,p,4);m.rotation.z=s*.50;pieces.push({p,m,side:s});p.setEnabled(false);
 }
 root.setEnabled(false);return {root,egg,pieces,white,black,state:'empty',age:0,type:null};
}
function ecoSetup(k){
 ecology=null;if(k!==1&&k!==2)return;
 const seed=ecoQA?20261208+k:((Date.now()^Math.floor(Math.random()*4294967296))>>>0);
 ecology={seed,initialSeed:seed,clock:0,hen:null,roosters:[],eggs:[],chicks:[],wisps:[],counts:{white:0,black:0,hatched:0,cracked:0,expired:0,flights:0},nextLay:3.5,peakEggs:0,peakChicks:0};
 const e=ecology,x=k===1?-2.35:2.65,z=k===1?-1.8:1.75;
 e.hen={...ecoBird('mother hen',x,z),x,z,state:'forage',clock:0,heading:0};
 for(const a of actors.filter(a=>a.kind==='chicken'))e.roosters.push({a,wings:[ecoWing(a.root,-1,mat('rooster wings','#d6c19a')),ecoWing(a.root,1,mat('rooster wings','#d6c19a'))],last:'wander',flight:0});
 for(let i=0;i<2;i++){e.eggs.push(ecoEgg(i));const c=ecoBird('chick '+i,x,z,true);c.root.setEnabled(false);e.chicks.push({...c,active:false,age:0});}
 if(k===1)for(const m of scene.meshes.filter(m=>m.name==='spirit light'))e.wisps.push({m,x:m.position.x,y:m.position.y,z:m.position.z,phase:ecoRandom()*6.28,period:4.5+ecoRandom()*3,drift:.18+ecoRandom()*.12});
}
function ecoFlight(dt){
 for(const r of ecology.roosters){
  const a=r.a;
  if(a.state==='retreat'&&r.last!=='retreat'){r.flight=.01;ecology.counts.flights++;}
  r.last=a.state;
  if(r.flight>0){
   r.flight+=dt;const u=Math.min(1,r.flight/1.05),lift=Math.sin(Math.PI*u)*.62;
   a.root.position.y+=lift;
   for(let i=0;i<2;i++)r.wings[i].rotation.z=(i===0?-1:1)*(.42+Math.sin(r.flight*36)*.8);
   if(u>=1){r.flight=0;for(const w of r.wings)w.rotation.z=0;}
  }else for(const w of r.wings)w.rotation.z=0;
 }
}
function ecoLay(){
 const e=ecology,s=e.eggs.find(q=>q.state==='empty');if(!s)return;
 const h=e.hen;s.type=ecoRandom()<.68?'white':'black';s.state='egg';s.age=0;s.egg.material=s.type==='white'?s.white:s.black;s.egg.rotation.set(0,0,0);s.egg.setEnabled(true);s.root.position.set(h.root.position.x,.015,h.root.position.z-.32);s.root.setEnabled(true);for(const q of s.pieces){q.m.material=s.egg.material;q.p.setEnabled(false);}e.counts[s.type]++;h.state='lay';h.clock=.72;
}
function ecoClearEgg(s){s.state='empty';s.type=null;s.age=0;s.root.setEnabled(false);}
function ecoStep(dt,r){
 if(!ecology)return;const e=ecology;e.clock+=dt;ecoFlight(dt);const h=e.hen,p=h.root.position;
 const dist=Math.hypot(r.position.x-p.x,r.position.z-p.z);h.clock=Math.max(0,h.clock-dt);
 if(h.state==='lay'&&h.clock>0){}
 else if(dist<1.1){h.state='alert';h.clock=.5;}
 else if(h.clock>0&&h.state==='alert'){}
 else {h.state=Math.floor(e.clock/3.8)%3===2?'rest':'forage';}
 const tx=h.x+Math.sin(e.clock*.67)*.34,tz=h.z+Math.sin(e.clock*.54)*.68;
 const dx=h.state==='forage'?Math.max(-.45*dt,Math.min(.45*dt,tx-p.x)):0,dz=h.state==='forage'?Math.max(-.45*dt,Math.min(.45*dt,tz-p.z)):0;
 p.x+=dx;p.z+=dz;
 if(Math.hypot(dx,dz)>.0001)h.root.rotation.y=Math.atan2(dx,dz);
 if(h.state==='alert')h.root.rotation.y=Math.atan2(r.position.x-p.x,r.position.z-p.z);
 h.head.rotation.x=h.state==='forage'?.36*(1+Math.sin(e.clock*9)):.08*Math.sin(e.clock*3);h.body.rotation.x=h.state==='lay'?.15:0;
 for(let i=0;i<2;i++){h.feet[i].position.y=.11+(h.state==='forage'?Math.max(0,Math.sin(e.clock*10+i*Math.PI))*.04:0);h.wings[i].rotation.z=h.state==='alert'?(i===0?-1:1)*.20*Math.sin(e.clock*24):0;}
 if(e.clock>=e.nextLay&&h.state!=='alert'){ecoLay();e.nextLay=e.clock+4.8+ecoRandom()*3.2;}
 for(const s of e.eggs){
  if(s.state==='empty')continue;s.age+=dt;
  if(s.state==='egg'){
   s.egg.rotation.z=Math.sin(s.age*8)*Math.min(.15,s.age*.018);
   const limit=s.type==='white'?4.8:3.4;
   if(s.age>=limit){s.state='crack';s.age=0;s.egg.setEnabled(false);for(const q of s.pieces){q.p.position.set(0,.09,0);q.p.rotation.set(0,0,0);q.p.setEnabled(true);}
    if(s.type==='white'){const c=e.chicks.find(c=>!c.active);if(c){c.active=true;c.age=0;c.root.position.copyFrom(s.root.position);c.root.position.y=0;c.root.setEnabled(true);e.counts.hatched++;}else e.counts.expired++;}
    else e.counts.cracked++;
   }
  }else{
   for(const q of s.pieces){q.p.position.x=q.side*Math.min(.32,s.age*.42);q.p.position.y=.09+Math.sin(Math.min(1,s.age/.7)*Math.PI)*.14;q.p.rotation.z=q.side*s.age*1.8;}
   if(s.age>=.85)ecoClearEgg(s);
  }
 }
 for(let i=0;i<e.chicks.length;i++){
  const c=e.chicks[i];if(!c.active)continue;c.age+=dt;
  const target=V(p.x+(i===0?-.26:.26),0,p.z-.48-i*.13),d=target.subtract(c.root.position);d.y=0;const len=d.length();
  if(len>.12){const move=Math.min(len-.09,dt*.92);c.root.position.addInPlace(d.scale(move/len));c.root.rotation.y=Math.atan2(d.x,d.z);}
  c.body.position.y=Math.abs(Math.sin(e.clock*11+i))*Math.min(.055,len*.08);for(let j=0;j<2;j++)c.feet[j].position.y=.052+Math.max(0,Math.sin(e.clock*12+j*Math.PI))*Math.min(.024,len*.03);
  if(c.age>24){c.active=false;c.root.setEnabled(false);}
 }
 for(const w of e.wisps){
  const angle=e.clock/w.period*Math.PI*2+w.phase,visibility=.50+.50*Math.sin(angle);
  w.m.position.x=w.x+Math.sin(angle*.75)*w.drift;w.m.position.z=w.z+Math.cos(angle*.82)*w.drift;w.m.position.y=w.y+Math.sin(angle*1.2)*.23;
  const s=.25+.75*Math.max(0,visibility);w.m.scaling.set(.14*s,.20*s,.14*s);w.m.visibility=.15+.85*visibility;
 }
 e.peakEggs=Math.max(e.peakEggs,e.eggs.filter(s=>s.state!=='empty').length);e.peakChicks=Math.max(e.peakChicks,e.chicks.filter(c=>c.active).length);
}
function ecoInspect(){
 const e=ecology;if(!e)return null;
 return {seed:e.initialSeed,clock:e.clock,counts:{...e.counts},peakEggs:e.peakEggs,peakChicks:e.peakChicks,hen:{state:e.hen.state,position:e.hen.root.position.asArray(),peck:e.hen.head.rotation.x},roosters:e.roosters.map(r=>({state:r.a.state,y:r.a.root.position.y,wing:r.wings[0].rotation.z})),eggs:e.eggs.map(s=>({state:s.state,type:s.type,age:s.age,position:s.root.position.asArray(),visible:s.root.isEnabled(),shells:s.pieces.map(q=>q.p.isEnabled())})),chicks:e.chicks.map(c=>({active:c.active,position:c.root.position.asArray(),age:c.age})),wisps:e.wisps.map(w=>({position:w.m.position.asArray(),visibility:w.m.visibility})),stars:scene.meshes.filter(m=>m.name==='star').reduce((s,m)=>s+m.getTotalIndices()/3,0)};
}

