// LIVING V: one optional home. Exterior retained, not simulated while indoors.
let home=null,room=null,outdoor=null,opening=0,visits=0,catSeen=false,windowOpen=false;
const homePolicies=new Map([['warm-home',{access:'invited',guard:null,token:null,residentClosed:false}]]);
function homeAccess(id,context){const p=homePolicies.get(id);return !!p&&p.access==='invited'&&!p.residentClosed&&(!p.token||context.tokens.includes(p.token))&&(!p.guard||p.guard(context));}
function homeSetResidentClosed(id,closed){const p=homePolicies.get(id);if(p)p.residentClosed=!!closed;}
loreEntries.set('room-lamp',{title:'一盏油灯',kind:'器物文化 · 原创演绎',chapter:'第二章',body:'灯具是古人夜间照明的器物。大都会艺术博物馆藏有汉代青铜灯，见证古代制灯工艺。本作桌上的灯是原创造型，并非文物复刻。',source:'大都会艺术博物馆 · 汉代青铜灯',url:'https://www.metmuseum.org/art/collection/search/61050'});
function homeExterior(p){
 const w=4.1,d=3.1,wood=mat('home teal','#7aa590'),clay=mat('walls','#b8a58e');
 const wall=p.getChildMeshes().find(m=>m.name==='plaster walls');shadow.removeShadowCaster(wall);wall.dispose();
 box('home west wall',-w*.25,1.21,0,w*.5,1.9,d,clay,p);
 for(const s of [-1,1])box('home side wall',w*.25,1.21,s*(d+1.20)/4,w*.5,1.9,(d-1.20)/2,clay,p);
 box('home door lintel',w*.25,2.04,0,w*.5,.24,1.20,clay,p);
 const hinge=group('home entry hinge',w/2+.035,.28,-.60,p);
 box('home moving door',0,.82,.59,.085,1.64,1.18,wood,hinge);
 for(const s of [-1,1])box('home green jamb',w/2+.08,1.10,s*.63,.14,1.75,.12,wood,p);
 box('home warm vestibule',.04,1.04,0,.025,1.52,1.12,mat('home warm light','#e6b575',.36),p);
 box('home threshold',w/2+.22,.13,0,.55,.18,1.24,mat('home pale step','#b5ac91'),p);
 home={root:p,hinge,angle:-.36,anchor:V(-1.60,0,-4.78)};hinge.rotation.y=home.angle;return p;
}
function homeSetup(k){
 if(k!==2)return;
 for(const p of scene.transformNodes.filter(n=>n.name==='village house')){
  const d=p.getChildMeshes().find(m=>m.name==='door');if(d)d.material=mat('closed house door','#51484a');
  if(p!==home?.root)for(const m of p.getChildMeshes().filter(m=>m.name==='warm paper window'))m.material=mat('closed house paper','#b08e66',.18);
 }
}
function homeReset(){visits=0;catSeen=false;windowOpen=false;homeSetResidentClosed('warm-home',false);}
function roomButtons(active){document.getElementById('roomReturn').hidden=!active;document.getElementById('roomHint').hidden=!active;}
function roomCreate(){
 scene=new B.Scene(engine);scene.useRightHandedSystem=true;scene.clearColor=B.Color4.FromHexString('#30293dff');scene.ambientColor=C('#cfb39e');
 cam=new B.ArcRotateCamera('room view',Math.PI/2,.92,10.2,V(0,.7,0),scene);cam.lowerRadiusLimit=5;cam.upperRadiusLimit=18;cam.lowerBetaLimit=.28;cam.upperBetaLimit=1.45;scene.activeCamera=cam;
 const sky=new B.HemisphericLight('room ambient',V(.1,1,.25),scene);sky.intensity=.94;sky.diffuse=C('#ffe2b7');sky.groundColor=C('#807083');
 const sun=new B.DirectionalLight('room moon',V(-.4,-1,-.35),scene);sun.position=V(7,10,6);sun.diffuse=C('#e2dfed');sun.intensity=.65;
 shadow=software?{addShadowCaster(){},removeShadowCaster(){}}:new B.ShadowGenerator(512,sun);
 if(!software){shadow.usePercentageCloserFiltering=true;shadow.bias=.001;shadow.normalBias=.025;shadow.darkness=.42;}
 const wood=mat('room wood','#895d43'),dark=mat('room dark wood','#523e39'),plaster=mat('room plaster','#d7bf9c'),trim=mat('room teal','#5b8176'),floor=mat('room floor','#b08c67'),cloth=mat('room cloth','#869987'),linen=mat('room linen','#e6d3ab'),brass=mat('room brass','#c49b56');
 box('room platform',0,-.25,0,7.4,.46,8.1,dark);box('room floor',0,-.04,0,7.15,.08,7.8,floor);
 for(let i=0;i<9;i++)box('floor grain',-3.18+i*.795,.008,0,.018,.016,7.75,dark);
 for(const s of [-1,1]){
  box('rear wall wing',s*2.30,1.35,-3.82,2.6,2.7,.15,plaster);
  box('side cutaway wall',s*3.52,.36,0,.15,.72,7.7,plaster);
  box('front cutaway wall',s*2.14,.36,3.82,2.77,.72,.15,plaster);
  box('rear upright',s*3.45,1.35,-3.67,.16,2.7,.16,dark);
 }
 box('window sill wall',0,.42,-3.82,2,.84,.15,plaster);box('window lintel',0,2.45,-3.82,2,.50,.15,plaster);box('window sill',0,.88,-3.68,2.12,.14,.36,dark);
 const shutters=[];
 for(const s of [-1,1]){
  const h=group('window shutter hinge',s*.98,1.49,-3.67);
  box('window paper shutter',-s*.48,0,0,.94,1.15,.07,trim,h);box('window paper pane',-s*.48,.06,.045,.75,.92,.03,mat('room paper','#edd2a0',.18),h);
  box('window crossbar',-s*.48,.04,.073,.77,.045,.035,dark,h);box('window vertical bar',-s*.48,.04,.073,.045,.94,.035,dark,h);h.rotation.y=s*(windowOpen?1.12:0);shutters.push({h,s});
 }
 const exitHinge=group('room return door hinge',-.70,0,3.82);box('room real return door',.65,.88,0,1.3,1.76,.09,trim,exitHinge);exitHinge.rotation.y=-1.32;
 const table=group('room table',-2.10,0,-1.9);box('table top',0,.94,0,1.55,.13,1.13,wood,table);
 for(const x of [-.60,.60])for(const z of [-.42,.42])box('table leg',x,.46,z,.12,.88,.12,dark,table);
 cyl('lamp foot',-.38,1.05,.02,.22,.34,.11,brass,table,10);cyl('lamp stem',-.38,1.22,.02,.10,.14,.28,brass,table,8);cyl('lamp bowl',-.38,1.40,.02,.42,.23,.12,brass,table,10);
 const flame=sph('lamp flame',-.38,1.58,.02,.13,.25,.12,mat('room flame','#ffd479',.95),table,6);shadow.removeShadowCaster(flame);
 const warm=new B.PointLight('warm lamp',V(-2.48,1.60,-1.88),scene);warm.diffuse=C('#ffc478');warm.intensity=.38;warm.range=5;
 sph('tea pot',.37,1.16,0,.34,.34,.32,trim,table,8);cyl('tea pot lid',.37,1.34,0,.20,.27,.05,wood,table,8);sph('tea pot handle',.57,1.18,-.02,.20,.25,.12,trim,table,5);cyl('tea cup',.32,1.07,.36,.15,.10,.12,linen,table,8);
 const bed=group('room bed',2.23,0,-2.16);box('bed frame',0,.24,0,1.55,.48,2.20,dark,bed);box('bed quilt',0,.54,-.12,1.46,.16,1.85,cloth,bed);sph('bed pillow',0,.66,-.78,.95,.22,.39,linen,bed,6);box('bed headboard',0,.77,-1.12,1.60,1.03,.11,wood,bed);
 const jar=group('room pottery',-2.55,0,1.25);sph('jar body',0,.40,0,.62,.76,.61,mat('room pottery','#a97e66'),jar,8);cyl('jar lip',0,.79,0,.38,.34,.10,wood,jar,8);
 const cat=group('sleeping cat',2.25,0,1.52),fur=mat('cat fur','#43414e'),eye=mat('cat eye','#e7ca85');
 const catBody=sph('cat curled body',0,.24,0,.67,.42,.48,fur,cat,8),catHead=group('cat head',.25,.29,.07,cat);sph('cat round head',0,0,0,.36,.33,.34,fur,catHead,8);
 for(const s of [-1,1]){const e=cyl('cat ear',s*.11,.19,0,0,.15,.17,fur,catHead,3);e.rotation.z=s*.14;box('cat sleepy eye',s*.085,.025,.16,.075,.015,.02,eye,catHead);}
 sph('cat curled tail',-.25,.23,.17,.47,.17,.20,fur,cat,6).rotation.y=-.55;
 hero=heroModel(0,2.75,stage);room={clock:0,shutters,angle:windowOpen?1.12:0,flame,catBody,catHead,obstacles:[[-2.1,-1.9,1.7,1.28],[2.23,-2.16,1.75,2.4],[-2.55,1.25,.82,.82],[2.25,1.52,.91,.70]]};
}
function roomEnter(){
 if(outdoor||chapter!==2||!home)return;
 releaseMovement();closeLore();closeNpcDialogue();
 outdoor={scene,cam,hero,shadow,mats:{...M},t,leap,grace,notice,frames};mats();roomCreate();visits++;opening=0;near=null;leap=0;moving=false;frames=0;
 document.getElementById('chapter').textContent='第二章 · 灯下小屋';document.getElementById('desc').textContent='暖灯 / 木床 / 茶桌 / 小猫';document.getElementById('hint').textContent='靠近器物观察 · 随时返回村中';document.getElementById('interact').disabled=true;roomButtons(true);tell('门开了。原来是一间温暖的小屋。');
}
function roomLeave(silent=false){
 if(!outdoor)return;
 const interior=scene,o=outdoor;outdoor=null;room=null;scene=o.scene;cam=o.cam;hero=o.hero;shadow=o.shadow;mats();Object.assign(M,o.mats);near=null;t=o.t;leap=o.leap;grace=o.grace;notice=o.notice;moving=false;frames=o.frames;
 interior.dispose();releaseMovement();closeLore();roomButtons(false);
 if(!silent){document.getElementById('chapter').textContent='第二章 · 夜半敲门';document.getElementById('desc').textContent='灯火古村 / 古井与黑狗 / 通往竹海';hud();tell('回到月下古村。');document.getElementById('interact').disabled=true;}
}
function roomBeforeSetup(){if(outdoor)roomLeave(true);opening=0;home=null;roomButtons(false);}
document.getElementById('roomReturn').onclick=()=>{if(mode==='playing'&&!loreOpen()&&!npcOpen())roomLeave();};
function homeStep(dt,r){
 if(chapter!==2||!home)return;
 home.angle+=(-.36-home.angle)*Math.min(1,dt*4);home.hinge.rotation.y=home.angle;
 if((!near||near.id==='lore:rooster')&&Math.hypot(r.position.x-home.anchor.x,r.position.z-home.anchor.z)<.78){near={id:'home:enter',label:'暖灯小屋'};const b=document.getElementById('interact');b.disabled=false;b.textContent=wardAllowed()?'入 · 暖灯小屋':'访 · 门神';}
}
function roomAdvance(dt){
 if(opening>0){opening=Math.max(0,opening-dt);home.angle=-.36-1.02*(1-opening/.6);home.hinge.rotation.y=home.angle;if(opening<=0)roomEnter();return true;}
 if(!outdoor)return false;
 const q=room;q.clock+=dt;const r=hero.root,dx=(keys.ArrowRight||keys.d?1:0)-(keys.ArrowLeft||keys.a?1:0),dz=(keys.ArrowUp||keys.w?1:0)-(keys.ArrowDown||keys.s?1:0);moving=!!(dx||dz);
 const allowed=(x,z)=>!q.obstacles.some(o=>Math.abs(x-o[0])<o[2]/2+.24&&Math.abs(z-o[1])<o[3]/2+.24);
 if(moving){const v=V(dx*Math.sin(cam.alpha)-dz*Math.cos(cam.alpha),0,-dx*Math.cos(cam.alpha)-dz*Math.sin(cam.alpha)).normalize();
 const x=clampView(r.position.x+v.x*2.8*dt,-3.05,3.05),z=clampView(r.position.z+v.z*2.8*dt,-3.22,3.22);
 if(allowed(x,r.position.z))r.position.x=x;if(allowed(r.position.x,z))r.position.z=z;r.rotation.y=Math.atan2(v.x,v.z);}
 leap=Math.max(0,leap-dt);const phase=q.clock*(moving?10:3.8);hero.body.position.y=leap>0?Math.sin(Math.PI*(1-leap/.72))*.85:Math.max(0,Math.sin(phase))*(moving?.20:.035);hero.body.rotation.z=Math.sin(phase)*.025;hero.tag.rotation.x=Math.sin(phase)*.13;for(const a of hero.arms)a.rotation.x=.12+Math.sin(phase)*.05;
 q.angle+=((windowOpen?1.12:0)-q.angle)*Math.min(1,dt*5);for(const w of q.shutters)w.h.rotation.y=w.s*q.angle;
 q.flame.scaling.y=.25*(.94+.06*Math.sin(q.clock*13));q.catBody.scaling.y=.42*(1+.035*Math.sin(q.clock*2.2));q.catHead.rotation.z=catSeen?Math.sin(q.clock*1.8)*.09:0;
 near=null;const sites=[['room:lamp','油灯',-1.05,-1.9,1.05],['room:window','纸窗',0,-2.8,.92],['room:cat','小猫',1.4,1.52,.93],['room:bed','木床',1.05,-2.16,.85],['room:exit','回村',0,3.05,.65]];
 let best=Infinity;for(const [id,label,x,z,rad] of sites){let d=Math.hypot(x-r.position.x,z-r.position.z);if(d<rad&&d<best){near={id,label};best=d;}}
 const b=document.getElementById('interact');b.disabled=!near;b.textContent=near?(near.id==='room:exit'?'出 · 回村':'观 · '+near.label):'观';
 if(notice>0){notice-=dt;if(notice<=0)document.getElementById('toast').textContent='';}return true;
}
function roomObserve(){
 if(opening>0)return true;
 if(near?.id==='home:enter'&&!outdoor){
  if(!homeAccess('warm-home',{stage,tokens:wardTokens()})){if(!wardAllowed())wardStart();else tell('房门暂不便打开。');return true;}
  releaseMovement();opening=.6;return true;
 }
 if(!outdoor)return false;
 if(near?.id==='room:exit')roomLeave();
 else if(near?.id==='room:lamp'){discoverLore('room-lamp');tell('志怪录 · 一盏油灯');}
 else if(near?.id==='room:window'){windowOpen=!windowOpen;tell(windowOpen?'推开纸窗，月光也来做客。':'轻轻关上纸窗。');}
 else if(near?.id==='room:cat'){catSeen=true;tell('小猫打了个哈欠：喵～');}
 else if(near?.id==='room:bed')tell('一床暖被，等着夜归的人。');return true;
}
function roomInspect(){return {inside:!!outdoor,transition:opening,visits,catSeen,windowOpen,windowAngle:room?.angle??null,door:home?{angle:home.angle,anchor:home.anchor.asArray(),policy:homePolicies.get('warm-home').access}:null,retainedExterior:outdoor?{meshes:outdoor.scene.meshes.length,triangles:outdoor.scene.meshes.reduce((n,m)=>n+m.getTotalIndices()/3,0),player:outdoor.hero.root.position.asArray()}:null,sceneCount:engine.scenes.length,clock:room?.clock??null};}
