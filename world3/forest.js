// ZHIGUAI WORLD III: original, rebuildable low-poly geometry. No external assets.
let forest=null;
const spiritStops=[[.65,3.5],[-.65,-.8],[.55,-5.7]];
function bridgeHeight(z){return .28*Math.max(0,Math.min(1,(2.1-Math.abs(z+.8))/.85));}
function bamboo(x,z,h,tilt,variant){
  const p=group('bamboo grove stem',x,0,z);p.rotation.z=tilt;
  const stem=mat('bamboo stem '+variant,['#3f735b','#68975e','#95b975'][variant]),ring=mat('bamboo nodes','#a1b37b'),leaf=mat('bamboo foliage '+variant,['#428265','#62a478','#a2c98b'][variant]);
  cyl('bamboo tapered culm',0,h/2,0,.10,.18,h,stem,p,6);
  for(let j=1;j<5;j++)cyl('bamboo joint',0,h*j/5,0,.18,.18,.055,ring,p,6);
  // Folded blade clusters; each leaf has a ridge and a tapered outline.
  let pts=[],idx=[];
  for(let j=0;j<3;j++){let angle=variant*.8+j*2.4,baseY=h*(.54+j*.15);
    for(let k=0;k<5;k++){let a=angle+(k-2)*.38,rad=.72+.16*(k%3),sy=baseY+.11*k,dx=Math.cos(a),dz=Math.sin(a),n=pts.length/3;
      pts.push(0,sy,0,dx*rad*.55-dz*.11,sy+.13,dz*rad*.55+dx*.11,dx*rad,sy-.10,dz*rad,dx*rad*.55+dz*.11,sy+.13,dz*rad*.55-dx*.11,dx*rad*.5,sy+.20,dz*rad*.5);
      idx.push(n,n+1,n+4,n+1,n+2,n+4,n+2,n+3,n+4,n+3,n,n+4);
    }
  }
  leaf.backFaceCulling=false;mesh('folded bamboo leaves',pts,idx,leaf,p);
}
function mountainSpirit(x,z){
 const root=group('ZH-W3-S01 mountain spirit',x,0,z),body=group('spirit float',0,.56,0,root),jade=mat('spirit jade','#b4e2b7',.24),cream=mat('spirit ivory','#e7efbd',.22),dark=mat('spirit eyes','#21494c'),gold=mat('spirit heart','#ffd68e',.64),moss=mat('spirit crest','#73b884',.15);
 sph('spirit pear body',0,.24,0,.65,.73,.57,jade,body,10);
 sph('spirit chest',0,.18,.22,.38,.44,.28,cream,body,8);
 const head=group('spirit gaze',0,.65,.07,body);
 sph('spirit face',0,0,0,.73,.57,.60,jade,head,10);
 sph('spirit muzzle',0,-.11,.26,.33,.19,.20,cream,head,8);
 for(const s of [-1,1]){
   const ear=cyl('leaf ear',s*.24,.30,-.025,.025,.28,.47,moss,head,5);ear.rotation.z=-s*.32;
   sph('ear inner',s*.23,.30,.08,.11,.26,.06,cream,head,6);
   sph('spirit eye',s*.15,.025,.267,.105,.145,.052,dark,head,8);
   sph('eye catchlight',s*.15+.019,.055,.291,.026,.032,.017,cream,head,6);
   sph('little paw',s*.21,-.06,.12,.20,.23,.22,cream,body,6);
 }
 sph('spirit nose',0,-.07,.35,.08,.055,.05,dark,head,6);
 const crest=sph('heart of bamboo',0,.31,.26,.13,.21,.09,gold,head,6);crest.rotation.z=.24;
 const tail=group('leaf tail',0,.16,-.22,body);
 for(let i=0;i<3;i++){const o=sph('tail leaf',.14*i,.12*i,-.16-.17*i,.26,.26,.49,i===2?cream:moss,tail,7);o.rotation.y=-.35*i;o.rotation.x=.28;}
 const orbit=group('little golden lights',0,.6,0,root);for(let i=0;i<3;i++){let a=i*2.094;const o=sph('spirit mote',Math.cos(a)*.76,.40+.12*i,Math.sin(a)*.76,.065,.09,.065,gold,orbit,5);shadow.removeShadowCaster(o);}
 const disk=cyl('spirit contact',0,.025,0,.56,.56,.02,mat('spirit contact','#315345'),root,12);shadow.removeShadowCaster(disk);
 return {root,body,head,tail,orbit,index:0,arrived:true,trust:0,state:'shy',journey:[],lastNotice:''};
}
function forestScene(){
 scene.clearColor=B.Color4.FromHexString('#829f9aff');scene.fogColor=C('#8ca9a2');scene.fogDensity=.014;scene.ambientColor=C('#c9dccb');
 const sky=scene.lights.find(l=>l.name==='sky'),sun=scene.lights.find(l=>l.name==='moon light');sky.diffuse=C('#e5f5e4');sky.groundColor=C('#8da898');sun.diffuse=C('#fff0cb');sky.intensity=.98;sun.intensity=1.36;
 const earth=mat('forest earth','#496959'),bank=mat('forest moss','#83a177'),stone=mat('bridge slate','#c3d1c5'),edge=mat('bridge carved edge','#91aaa1'),water=mat('creek jade','#428f99',.12),foam=mat('creek silver','#d0efe1',.22);
 // River bed is open in the central terrain: banks terminate at the water.
 box('diorama forest foundation',0,-.62,0,19,.9,20,earth);
 for(const [z,d] of [[-5.9,8.2],[5.1,9.8]])box('moss bank',0,-.12,z,18.2,.25,d,bank);
 box('flowing creek',0,-.17,-.8,18.2,.08,2.4,water);
 for(let i=0;i<18;i++){const x=-8.4+i*.97,z=(i%2?-.38:-1.37);const ripple=box('creek moving glint',x,-.117,z,.54+.2*rnd(),.012,.035,foam);shadow.removeShadowCaster(ripple);living.push({kind:'ripple',n:ripple,base:x,phase:i});}
 for(let j=0;j<23;j++){const z=-9+j*.78;if(Math.abs(z+.8)<2.15)continue;const x=.25*Math.sin(j*.6);const p=box('mossy trail stepping stone',x,.028,z,2.65,.055,.68,mat('forest path','#becbb0'),null,(rnd()-.5)*.08);shadow.removeShadowCaster(p);}
 // Span follows the walkable surface function, with low rail parapets outside movement corridor.
 for(let j=0;j<14;j++){const z=-2.75+j*.30,y=bridgeHeight(z);box('stone bridge deck',0,y-.075,z,3.62,.15,.30,stone);
   for(const s of [-1,1]){box('bridge parapet',s*1.88,y+.24,z,.21,.48,.31,edge);if(j%3===0)box('carved bridge cap',s*1.88,y+.52,z,.31,.12,.35,stone);}}
 for(const s of [-1,1])for(let i=0;i<14;i++){const z=-9+i*1.34+.3*rnd();if(Math.abs(z+.8)<1.6)continue;const x=s*(3.1+(i%3)*1.62+rnd()*.65);bamboo(x,z,3.6+rnd()*2.5,(rnd()-.5)*.15,i%3);}
 for(let i=0;i<12;i++){const s=i%2?1:-1,z=-8.7+i*1.48;if(Math.abs(z+.8)<1.6)continue;rock(s*(2.9+rnd()*3),0,z,.35+rnd()*.45,rnd()*6,mat('forest rock','#637d6e'));grass(s*(2.1+rnd()),z,.75+rnd()*.5);}
 const omens=[];for(let i=0;i<12;i++){const s=i%2?1:-1,z=-7.7+i*1.29;const o=sph('spirit light',s*(2.4+rnd()*1.2),.6+rnd()*.75,z,.10,.18,.10,mat('forest foxfire','#dcf9ba',.90),null,6);shadow.removeShadowCaster(o);omens.push({node:o,base:o.position.clone(),side:s,pair:Math.floor(i/2)});}
 const shrine=group('ancient stone arch',.35,0,-8.8);for(const s of [-1,1]){box('arch foot',s*1.25,.15,0,.74,.30,.70,edge,shrine);box('arch pillar',s*1.25,1.45,0,.35,2.55,.43,stone,shrine);cyl('arch cap',s*1.25,2.76,0,.45,.62,.19,edge,shrine,6);}
 box('arch lintel',0,2.86,0,3.35,.34,.60,edge,shrine);box('arch sign',0,2.58,.29,1.05,.38,.08,mat('shrine plaque','#3a5147'),shrine);lantern(-1.03,2.22,.26,shrine);lantern(1.03,2.22,.26,shrine);
 // Silhouettes beyond the near grove are low-poly hills, not new walkable area.
 for(let i=0;i<7;i++){const o=cyl('distant forest hill',-12+i*4,-.4,-13-rnd()*3,.15,5+rnd()*4,5+rnd()*5,mat('distant hill '+i%2,i%2?'#789e92':'#91b6a6'),null,5);shadow.removeShadowCaster(o);}
 moon();forest=mountainSpirit(...spiritStops[0]);forest.omens=omens;hero=heroModel(.3,6.1,1);
}
// Original narrative: observations imply a mystery, never assert folklore as fact.
const spiritStories=['古村灯火已远，竹间的异光却与你身上的月华一同明灭。山灵回头，像认得你。','桥下无风，异光却沿溪逆流而上，聚向山门。山灵望着远处，仿佛在等你读懂这个兆头。','异光在石门前排开。山灵留下一缕青光：门后符光从何而来，或许道观里有人知道。'];
function forestOmensStep(s,dt){
 const phase=Math.min(s.index,3),blend=1-Math.exp(-2.5*Math.max(0,dt));
 for(const m of s.omens){const n=m.node,p=m.pair,w=lifeTime*1.4+p*.73;
  const x=phase===0?m.base.x+m.side*.13*Math.sin(w):m.side*(phase===3?1.88+p*.075:2.15+p*.10)+.11*Math.sin(w);
  const z=phase===0?m.base.z+.20*Math.sin(w):phase===1?-2.8+p*.72:phase===2?-7.4+p*.48:-7.85+p*.23;
  const y=phase===0?m.base.y+.10*Math.sin(w):.72+(p%3)*.17+.12*Math.sin(w);
  n.position.x+=(x-n.position.x)*blend;n.position.y+=(y-n.position.y)*blend;n.position.z+=(z-n.position.z)*blend;
  const pulse=1+.15*Math.sin(lifeTime*2+p*.9);n.scaling.set(pulse,pulse,pulse);
 }
}
function forestStep(dt,r){
 if(!forest)return;const s=forest;forestOmensStep(s,dt);
 r.position.y=bridgeHeight(r.position.z);
 for(const v of living)if(v.kind==='ripple')v.n.position.x=((v.base+lifeTime*.36+9.1)%18.2)-9.1;
 let [x,z]=spiritStops[Math.min(s.index,2)],p=s.root.position;
 if(s.index<3){
  let d=Math.hypot(x-p.x,z-p.z);
  if(d>.025){let stride=Math.min(d,dt*2.1);p.x+=(x-p.x)*stride/d;p.z+=(z-p.z)*stride/d;s.arrived=false;s.trust=0;s.state='guide';}
  else {p.x=x;p.z=z;s.arrived=true;const dist=Math.hypot(r.position.x-p.x,r.position.z-p.z);s.trust=dist<1.45&&!moving?Math.min(1.2,s.trust+dt):Math.max(0,s.trust-dt*2);s.state=s.trust>=.75?'trust':dist<1.7?'curious':'shy';if(s.trust>=.75)near={id:'mountain-spirit-'+s.index,label:'山灵',story:spiritStories[s.index]};}
  p.y=bridgeHeight(p.z);s.root.rotation.y=Math.atan2(r.position.x-p.x,r.position.z-p.z);
 }else{s.state='departed';s.root.setEnabled(false);}
 s.body.position.y=.54+Math.sin(lifeTime*3.2)*.085;s.head.rotation.z=Math.sin(lifeTime*1.7)*.07;s.tail.rotation.y=Math.sin(lifeTime*3.5)*.38;s.orbit.rotation.y=lifeTime*.8;
 const b=document.getElementById('interact');b.disabled=!near;b.textContent=near?'观 · 山灵':'观';
 const hint=s.state==='guide'?'山灵向前飘去，跟上它的微光。':s.state==='trust'?'它愿意靠近你了，轻触「观」。':s.state==='departed'?'青光入体，穿过前方石门。':'靠近山灵，然后安静驻足片刻。';
 if(s.lastNotice!==hint){document.getElementById('hint').textContent=hint;s.lastNotice=hint;}
}
function forestObserve(){
 if(!forest||mode!=='playing'||!near||forest.state!=='trust'||forest.index>=3)return;
 const s=forest,i=s.index;memories.add(near.id);tell(spiritStories[i]);s.journey.push({id:near.id,x:s.root.position.x,z:s.root.position.z});s.index++;s.trust=0;near=null;collected=s.index;gateReady=collected===3;
 if(gateReady){const p=hero.root.position.clone(),rot=hero.root.rotation.y;hero.root.dispose(false);stage=2;hero=heroModel(p.x,p.z,2);hero.root.position.y=p.y;hero.root.rotation.y=rot;s.state='departed';s.root.setEnabled(false);tell('青光入体 · 绿僵！跃步更轻快。异光为你照开山门，去道观寻符光之谜。');}
 hud();document.getElementById('interact').disabled=true;
}
function forestInspect(){return forest?{index:forest.index,state:forest.state,trust:forest.trust,position:forest.root.position.asArray(),journey:forest.journey.slice(),bridgeHeight:bridgeHeight(hero.root.position.z),riverWidth:2.4,bridgeWidth:3.62,omens:forest.omens.map(m=>m.node.position.asArray())}:null;}
