// Original fictional Taoist courtyard. Compact same-scale fourth chapter.
let temple=null;
const talismanSites=[3.0,-.2,-3.4];
function priestModel(x,z){
 const root=group('ZH-W4-P01 little priest',x,0,z),body=group('priest body',0,0,0,root);
 const robe=mat('priest ochre','#c99640'),trim=mat('priest brocade','#f7d782'),ink=mat('priest ink','#334651'),skin=mat('priest peach','#f2cba2'),hair=mat('priest hair','#403a43'),eye=mat('priest eye','#25313a');
 const feet=[];
 for(const s of [-1,1]){let foot=group('priest foot',s*.18,.17,0,body);sph('priest cloth shoe',0,-.06,.07,.30,.22,.40,ink,foot,8);feet.push(foot);}
 sph('priest rounded robe',0,.72,0,.83,.88,.66,robe,body,12);
 sph('priest sash',0,.83,.04,.86,.14,.68,ink,body,10);
 for(const s of [-1,1]){sph('priest collar',s*.11,1.10,.28,.15,.40,.13,trim,body,8).rotation.z=s*.38;}
 const head=group('priest expressive head',0,1.49,0,body);
 sph('priest face',0,0,0,.88,.82,.75,skin,head,14);
 sph('priest hair',0,.19,-.075,.89,.54,.74,hair,head,12);
 sph('priest topknot',0,.54,-.04,.33,.38,.32,hair,head,10);
 cyl('priest hair ribbon',0,.47,-.04,.31,.34,.08,trim,head,8);
 for(const s of [-1,1]){
  sph('priest ear',s*.42,-.02,0,.16,.22,.17,skin,head,8);
  sph('priest eye',s*.16,.03,.345,.10,.13,.05,eye,head,8);
  sph('priest eyebrow',s*.16,.14,.34,.17,.045,.045,hair,head,8).rotation.z=s*.17;
  sph('priest cheek',s*.25,-.12,.315,.13,.07,.035,mat('priest blush','#e8a08c'),head,6);
 }
 sph('priest mouth',0,-.15,.359,.13,.048,.04,eye,head,8);
 const hands=[];
 for(const s of [-1,1]){const a=group('priest arm',s*.35,1.02,.02,body);a.rotation.x=.15;sph('priest sleeve',s*.08,-.12,.12,.33,.45,.43,robe,a,10);sph('priest hand',s*.10,-.17,.32,.18,.18,.19,skin,a,8);hands.push(a);}
 const paper=box('priest paper charm',.11,-.13,.43,.17,.30,.018,trim,hands[1]);paper.rotation.z=-.22;
 return {root,body,head,hands,feet};
}
function charmWall(z,i){
 const root=group('ZH-W4-F0'+(i+1)+' formation',0,0,z),line=mat('formation stone','#93897a');
 box('threshold stone',0,.025,0,3.5,.05,.57,line,root);
 const posts=[];
 for(const s of [-1,1]){
  box('formation pedestal',s*1.88,.17,0,.46,.34,.54,line,root);
  cyl('formation post',s*1.88,.58,0,.25,.32,.66,mat('formation wood','#924f46'),root,6);
  const glow=sph('formation warm pearl',s*1.88,1.02,0,.24,.26,.24,mat('formation amber','#ffd879',.9),root,7);shadow.removeShadowCaster(glow);
  posts.push(glow);
 }
 const lights=[];
 for(let j=0;j<7;j++){
  const p=group('orbiting paper seal',-1.45+j*.48,.60,0,root);
  let material=mat('seal live '+i,'#f7c95e',.76);
  const paper=box('invented glowing paper',0,0,0,.25,.40,.035,material,p);shadow.removeShadowCaster(paper);
  for(let k=0;k<3;k++){const mark=box('fictional seal stroke',0,.10-k*.10,.025,k===1?.065:.14,.025,.01,mat('seal ink','#994f43'),p);shadow.removeShadowCaster(mark);}
  lights.push(p);
 }
 return {root,z,i,lights,posts,passed:false,phase:'warning',clock:0};
}
function templeScene(){
 scene.clearColor=B.Color4.FromHexString('#414353ff');scene.fogColor=C('#555164');scene.fogDensity=.016;scene.ambientColor=C('#adb0bb');
 const sky=scene.lights.find(l=>l.name==='sky'),sun=scene.lights.find(l=>l.name==='moon light');sky.diffuse=C('#e7e7f4');sky.groundColor=C('#77666a');sun.diffuse=C('#ffe0a2');sun.intensity=1.22;
 const stone=mat('courtyard blue slate','#8e9c9c'),edge=mat('courtyard retaining wall','#505e69'),red=mat('temple lacquer','#9f5550'),cream=mat('temple plaster','#d6c8a8');
 box('courtyard base',0,-.48,0,18.5,.90,20,edge);box('courtyard walkable floor',0,-.055,0,18,.11,19.5,stone);
 for(let j=0;j<15;j++)for(const s of [-1,0,1]){
  const x=s*2.1;box('courtyard paving',x,.014,8.6-j*1.24,1.99,.028,1.17,mat('paving '+(j%2),j%2?'#a9afaa':'#9ca4a1'));
 }
 // Open ceremonial axis, two side halls, one walk-through arch.
 for(const s of [-1,1]){
  const hall=group('side hall',s*5.15,0,-5.6);box('hall foundation',0,.20,0,4.0,.40,3.5,edge,hall);
  box('hall wall',0,1.44,-.35,3.7,2.08,2.65,cream,hall);
  for(let j=0;j<3;j++){box('red hall column',-1.62+j*1.62,1.48,1.35,.26,2.5,.26,red,hall);}
  box('hall lintel',0,2.67,1.35,3.8,.24,.36,red,hall);roof(hall,4.5,3.9,.95,2.75);
  lantern(-1.45,2.24,1.65,hall);lantern(1.45,2.24,1.65,hall);
  for(let j=0;j<4;j++){box('courtyard low wall',s*8.2,.50,5.3-j*2.8,.30,1,2.75,cream);box('courtyard wall cap',s*8.2,1.05,5.3-j*2.8,.46,.17,2.75,red);}
  for(let j=0;j<3;j++){pine(s*(6.4+j*.42),5.7-j*3.4,.86+rnd()*.20);}
  const altar=group('side stone lantern',s*3.35,0,-.5);box('stone lantern foot',0,.14,0,.63,.28,.63,edge,altar);cyl('stone lantern post',0,.62,0,.19,.27,.72,stone,altar,6);box('warm lamp',0,1.16,0,.46,.40,.46,mat('altar light','#efbd69',.55),altar);cyl('stone lantern roof',0,1.46,0,.16,.81,.30,edge,altar,4);
 }
 gate(.35,-8.8);
 for(let j=0;j<7;j++){const o=cyl('distant temple ridge',-12+j*4,-.4,-13-rnd()*3,.15,5+rnd()*4,4+rnd()*5,mat('temple mountains','#515969'),null,5);shadow.removeShadowCaster(o);}
 moon();
 temple={walls:talismanSites.map((z,i)=>charmWall(z,i)),priest:priestModel(1.06,-5.55),state:'watch',clock:0,passed:0,blocked:0,near:false,encounter:false,voiceGreeted:false,history:[],lastHint:''};
 hero=heroModel(.3,6.1,2);
}
function templeStep(dt,r,height,previousZ){
 if(!temple)return;const s=temple;s.clock+=dt;
 for(const w of s.walls){
  w.clock=(s.clock+w.i*.72)%4.0;
  // 1.25 seconds warning, 1.0 active, 1.75 safe; visible state matches collision.
  w.phase=w.passed?'passed':w.clock<1.25?'warning':w.clock<2.25?'active':'safe';
  const m=mat('seal live '+w.i,'#f7c95e',.76);
  const hex=w.phase==='active'?'#ffac52':w.phase==='warning'?'#f7df99':'#86d2ae';
  m.diffuseColor=C(hex);m.emissiveColor=C(hex).scale(w.phase==='active'?.9:.40);
  for(let j=0;j<w.lights.length;j++){let p=w.lights[j];p.position.y=w.phase==='active'?.72+.10*Math.sin(s.clock*10+j):w.phase==='warning'?.37+.09*Math.sin(s.clock*6+j):.12+.035*Math.sin(s.clock*3+j);p.rotation.z=Math.sin(s.clock*3+j)*.18;}
  if(!w.passed&&previousZ>=w.z&&r.position.z<w.z){
   if(w.phase==='active'&&height<.90){r.position.z=w.z+.22;s.blocked++;hits++;grace=.5;fright=.4;tell('哎呀！等符光变青，或跳过金光。');}
   else {w.passed=true;s.passed++;collected=s.passed;hud();s.history.push({wall:w.i,phase:w.phase,height,clock:s.clock});tell('穿过第 '+s.passed+' 道符阵！');}
  }
 }
 const p=s.priest,dist=Math.hypot(r.position.x-p.root.position.x,r.position.z-p.root.position.z);
 if(s.passed===3&&!s.encounter){
  s.state=dist<1.65?(height>.4?'startled':'curious'):'watch';
  if(s.state==='startled')s.startled=true;
  p.root.rotation.y=Math.atan2(r.position.x-p.root.position.x,r.position.z-p.root.position.z);
  p.body.rotation.x=s.state==='startled'?-.24:Math.sin(s.clock*2)*.035;
  p.head.rotation.z=s.state==='startled'?.18:Math.sin(s.clock*2.1)*.045;
  for(const h of p.hands)h.rotation.x=s.state==='startled'?-.8:.16+Math.sin(s.clock*3)*.12;
  if(dist<1.6){near={id:'priest',label:'道士',story:'道士：哎呀！原来你只是想过路呀？'};s.near=true;if(!s.voiceGreeted){s.voiceGreeted=true;speechRequest('priest','priest',voicePack.priest.text,p.root.position);}}else{s.near=false;}
 }else if(s.encounter){s.state='friend';p.body.rotation.x=Math.sin(s.clock*2)*.03;p.head.rotation.z=Math.sin(s.clock*2)*.06;for(const h of p.hands)h.rotation.x=.25+Math.sin(s.clock*3)*.10;}
 const b=document.getElementById('interact');b.disabled=!near;b.textContent=near?'观 · 道士':'观';
 const hint=s.encounter?'道士让开山门，继续向前。':s.passed===3?'靠近小道士，试着与他交流。':'金光危险 · 青光通行 · 也可跳过符阵';
 if(hint!==s.lastHint){document.getElementById('hint').textContent=hint;s.lastHint=hint;}
}
function templeObserve(){
 if(!temple||mode!=='playing'||temple.passed!==3||temple.encounter||!near||near.id!=='priest')return;
 temple.encounter=true;temple.state='friend';memories.add('priest');near=null;gateReady=true;
 const p=hero.root.position.clone(),rot=hero.root.rotation.y;hero.root.dispose(false);stage=3;hero=heroModel(p.x,p.z,3);hero.root.rotation.y=rot;
 hud();tell('道士吓得一抖，随后笑了：原来是个小家伙！· 毛僵觉醒');document.getElementById('interact').disabled=true;
}
function templeInspect(){return temple?{passed:temple.passed,blocked:temple.blocked,state:temple.state,startled:!!temple.startled,encounter:temple.encounter,clock:temple.clock,history:temple.history.slice(),walls:temple.walls.map(w=>({z:w.z,phase:w.phase,passed:w.passed,clock:w.clock,y:w.lights[0].position.y})),priest:temple.priest.root.position.asArray()}:null;}
