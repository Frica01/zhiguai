// LIVING III · original NPC models and one optional secret. No dependency or map expansion.
let villagers=[],npcClock=0,npcDialogue=null,secretChest=null;
const npcProgress={talks:{},key:false,opened:false};
const npcDefinitions={
 earth:{name:'土地爷',title:'荒山有客',lines:[
  ['土地爷','小家伙，莫怕。你看月亮，也在看你呢。'],
  ['土地爷','莫惊扰村中人家。老夫赠你一枚土地信物；也可去找提灯的打更人，他知道旧钥匙的故事。'],
  ['志怪小记 · 原创','这个守山小土地是本作虚构角色，钥匙故事亦属原创。']]},
 granny:{name:'太奶',title:'灯下有情',lines:[
  ['太奶','小家伙，帽子都歪啦！慢点跳，不着急。'],
  ['太奶','井水养人，灯火照路。古井和灯笼都是旧时生活中常见的器物。'],
  ['太奶','我在村口的小匣子里留了件礼物，有钥匙的话就去瞧瞧。']]},
 watch:{name:'打更人',title:'夜半听更',lines:[
  ['打更人','梆、梆！夜深了，谁在蹦蹦跳跳？哎呀，原来是你。'],
  ['打更人','旧时夜间有人巡夜报更，提醒居民时辰。如今故事里的我，还守着这一盏灯。'],
  ['打更人','这把旧钥匙送给你吧。太奶的小匣子就在村门旁，别吵醒人家。']]}
};
function npcModel(id,x,z){
 const r=group('ZH-NPC-'+id,x,0,z),b=group('npc body',0,0,0,r);
 const pal={earth:['#777f65','#e5ce99','#f2d9ad'],granny:['#976477','#e5ba9d','#f0d9bd'],watch:['#567483','#d3ac63','#e8be96']}[id];
 const cloth=mat('npc cloth '+id,pal[0]),trim=mat('npc trim '+id,pal[1]),skin=mat('npc skin '+id,pal[2]),dark=mat('npc shoes','#34394a'),hair=mat('npc hair '+id,id==='watch'?'#3b3c45':'#e2ddd3'),ink=mat('npc eye','#353646');
 // Separate budget by scene: first chapter has only 1,988 triangles left.
 const rounded=(n,x,y,z,sx,sy,sz,material,parent,segments)=>sph(n,x,y,z,sx,sy,sz,material,parent,id==='earth'?(segments>=10?4:segments>=8?3:2):(segments>=10?6:segments>=8?5:3));
 const feet=[],arms=[];
 for(const s of [-1,1]){
  let a=group('npc foot',s*.16,.15,.02,b);rounded('npc shoe',0,-.04,.06,.29,.21,.39,dark,a,6);feet.push(a);
  a=group('npc arm',s*.33,.93,0,b);rounded('npc sleeve',s*.05,-.13,.06,.26,.41,.31,cloth,a,6);rounded('npc palm',s*.08,-.28,.11,.18,.19,.19,skin,a,6);arms.push(a);
 }
 rounded('npc coat',0,.70,0,.79,.92,.63,cloth,b,10);
 rounded('npc collar',0,1.03,.15,.45,.19,.41,trim,b,6);
 box('npc sash',0,.67,.30,.57,.12,.045,trim,b);
 const h=group('npc head',0,1.43,0,b);
 rounded('npc head round',0,0,0,.81,.74,.72,skin,h,12);
 rounded('npc hair cap',0,.21,-.08,.82,.40,.69,hair,h,8);
 for(const s of [-1,1]){
  rounded('npc ear',s*.39,0,0,.15,.22,.16,skin,h,6);
  rounded('npc eye',s*.16,.015,.338,.092,.11,.047,ink,h,6);
  box('npc brow',s*.16,.13,.339,.16,.038,.03,hair,h).rotation.z=s*.1;
  rounded('npc cheek',s*.25,-.10,.30,.12,.07,.04,mat('npc cheek','#dc9c88'),h,5);
 }
 rounded('npc smile',0,-.14,.337,.13,.035,.04,ink,h,5);
 let prop=null;
 if(id==='granny'){
  rounded('granny bun',0,.37,-.11,.31,.31,.32,hair,h,8);
  box('granny shawl',0,1.02,-.17,.64,.22,.37,trim,b);
  prop=group('granny cane',.44,.40,.19,b);cyl('cane shaft',0,.09,0,.064,.07,.88,mat('npc wood','#826247'),prop,6);rounded('cane handle',-.06,.55,0,.23,.12,.10,mat('npc wood','#826247'),prop,6);
 }else if(id==='earth'){
  rounded('earth beard',0,-.25,.28,.43,.39,.23,hair,h,8);
  for(const s of [-1,1])rounded('earth moustache',s*.11,-.11,.35,.23,.095,.07,hair,h,6).rotation.z=s*.26;
  cyl('earth cap brim',0,.31,0,.84,.92,.08,cloth,h,10);rounded('earth cap crown',0,.39,0,.65,.23,.62,cloth,h,8);
  prop=group('earth staff',-.47,.55,.13,b);cyl('staff',0,0,0,.065,.08,1.10,mat('npc wood','#826247'),prop,6);rounded('staff tip',0,.58,0,.19,.22,.19,trim,prop,6);
 }else{
  rounded('watch cap',0,.31,0,.81,.28,.72,cloth,h,8);box('watch hat band',0,.24,.35,.54,.08,.06,trim,h);
  prop=group('watch lantern',.47,.55,.20,b);cyl('lantern handle',0,.24,0,.07,.07,.34,dark,prop,6);rounded('watch lamp',0,-.05,0,.26,.34,.26,mat('npc amber','#ffd077',.65),prop,7);for(const yy of [-.24,.13])cyl('watch lamp rim',0,yy,0,.26,.26,.055,dark,prop,8);
  box('watch clapper',-.44,.63,.26,.09,.34,.07,mat('npc wood','#826247'),b);
 }
 return {root:r,body:b,head:h,arms,feet,prop};
}
function npcChest(){
 const r=group('ZH-NPC-secret chest',-2.45,0,-6.45),wood=mat('secret wood','#795544'),gold=mat('secret brass','#d4ac5f'),inner=mat('secret dark','#443a3b');
 box('chest body',0,.18,0,.68,.36,.49,wood,r);box('chest inside',0,.37,0,.60,.02,.40,inner,r);
 const hinge=group('secret hinge',0,.37,-.245,r);box('chest lid',0,.05,.245,.70,.10,.50,wood,hinge);
 for(const s of [-1,1]){box('brass strap',s*.24,.055,.245,.055,.11,.51,gold,hinge);}
 box('chest lock',0,.31,.26,.16,.16,.05,gold,r);
 const gift=sph('keepsake jade',0,.43,0,.23,.22,.16,mat('secret jade','#9bd8ad',.3),r,6);gift.setEnabled(false);
 return {root:r,hinge,gift,angle:0};
}
function resetNpcProgress(){npcProgress.talks={};npcProgress.key=false;npcProgress.opened=false;npcDialogue=null;closeNpcDialogue();}
function npcSetup(k){
 villagers=[];npcClock=0;secretChest=null;closeNpcDialogue();
 const specs=k===1?[['earth',2.65,-6.15]]:k===2?[['granny',-2.65,2.55],['watch',2.65,-2.65]]:[];
 for(const [id,x,z] of specs){
  const m=npcModel(id,x,z),v={id,x,z,...m,state:'idle',clock:0};villagers.push(v);
 }
 if(k===2){secretChest=npcChest();if(npcProgress.opened){secretChest.angle=1.3;secretChest.hinge.rotation.x=-1.3;secretChest.gift.setEnabled(true);}}
 updateNpcBadge();
}
function updateNpcBadge(){const b=document.getElementById('npcKey');b.hidden=!npcProgress.key&&!npcProgress.opened;b.textContent=npcProgress.opened?'奇遇 · 月下赠礼':'旧铜钥匙 × 1';}
function npcOpen(){return npcDialogue!==null;}
function closeNpcDialogue(){npcDialogue=null;document.getElementById('npcTalk').hidden=true;releaseMovement();}
function showNpcLine(){
 const q=npcDialogue;if(!q)return;const entry=q.lines[q.index];
 document.getElementById('npcSpeaker').textContent=entry[0];
 document.getElementById('npcWords').textContent=entry[1];
 document.getElementById('npcNext').textContent=q.index===q.lines.length-1?'收起':'继续';
 document.getElementById('npcPage').textContent=(q.index+1)+' / '+q.lines.length;
}
function beginNpcTalk(id,lines){closeLore();releaseMovement();npcDialogue={id,index:0,lines};document.getElementById('npcTalk').hidden=false;showNpcLine();}
function finishNpcTalk(){
 if(!npcDialogue)return;const id=npcDialogue.id;closeNpcDialogue();
 if(npcDefinitions[id]){
  npcProgress.talks[id]=(npcProgress.talks[id]||0)+1;
  if(id==='earth')awardLand();
  if(id==='watch'&&!npcProgress.key&&!npcProgress.opened){npcProgress.key=true;updateNpcBadge();tell('获得旧铜钥匙 · 可选奇遇');}
 }
}
document.getElementById('npcNext').onclick=()=>{if(!npcDialogue)return;if(npcDialogue.index+1<npcDialogue.lines.length){npcDialogue.index++;showNpcLine();}else finishNpcTalk();};
document.getElementById('npcClose').onclick=closeNpcDialogue;
function npcStep(dt,r){
 npcClock+=dt;
 let best=null,distBest=Infinity;
 for(const v of villagers){
  v.clock+=dt;
  const p=v.root.position,dist=Math.hypot(p.x-r.position.x,p.z-r.position.z);
  const patrol=v.id==='watch'&&dist>1.9;
  const target=patrol?v.z+Math.sin(npcClock*.55)*.72:v.id==='earth'&&dist>2.0?v.z+Math.sin(npcClock*.4)*.18:v.z;
  const dz=Math.max(-.56*dt,Math.min(.56*dt,target-p.z));p.z+=dz;
  v.state=dist<1.9?'greet':Math.abs(dz)>.001?'walk':v.id==='granny'?'rest':'idle';
  if(v.state==='greet')v.root.rotation.y=Math.atan2(r.position.x-p.x,r.position.z-p.z);
  else if(v.state==='walk')v.root.rotation.y=dz>0?0:Math.PI;
  else v.root.rotation.y=v.id==='granny'?Math.PI/2:-Math.PI/2;
  v.body.rotation.z=Math.sin(npcClock*2+v.z)*.025;v.head.rotation.x=Math.sin(npcClock*1.7+v.z)*.035;
  v.arms[0].rotation.x=v.state==='greet'?-.22+Math.sin(npcClock*3)*.17:Math.sin(npcClock*2)*.08;
  for(let i=0;i<v.feet.length;i++)v.feet[i].position.y=.15+(v.state==='walk'?Math.max(0,Math.sin(npcClock*7+i*Math.PI))*.055:0);
  if(v.id==='watch')v.prop.rotation.z=Math.sin(npcClock*3)*.10;
  if(dist<=1.66&&dist<distBest){best={id:'npc:'+v.id,label:npcDefinitions[v.id].name};distBest=dist;}
 }
 if(secretChest){
  const c=secretChest,p=c.root.position;
  if(npcProgress.opened){c.angle=Math.min(1.30,c.angle+dt*2);c.hinge.rotation.x=-c.angle;c.gift.setEnabled(c.angle>.65);}
  const d=Math.hypot(p.x-r.position.x,p.z-r.position.z);
  if(d<=1.55&&d<distBest){best={id:'npc:chest',label:'旧木匣'};distBest=d;}
 }
 // Existing story and lore interactions always retain priority.
 if(!near&&best){near=best;const b=document.getElementById('interact');b.disabled=false;b.textContent='访 · '+best.label;}
}
function observeNpc(){
 if(!near?.id?.startsWith('npc:')||npcOpen())return false;
 const id=near.id.slice(4);
 if(id==='chest'){
  if(!secretChest)return false;
  if(npcProgress.opened){beginNpcTalk('chest',[['旧木匣','月下赠礼已取。小小的玉佩，愿你一路平安。']]);return true;}
  if(!npcProgress.key){beginNpcTalk('chest',[['旧木匣','铜锁上有一弯月牙。附近或许有人知道钥匙的下落。']]);return true;}
  npcProgress.key=false;npcProgress.opened=true;updateNpcBadge();
  beginNpcTalk('chest',[['月下赠礼','铜锁轻响，匣中是一枚青玉小佩。'],['原创彩蛋','太奶：无论是人是妖，都愿你一路平安。']]);return true;
 }
 const v=villagers.find(q=>q.id===id);if(!v)return false;
 const def=npcDefinitions[id];let lines=def.lines;
 if(npcProgress.talks[id])lines=id==='watch'?[['打更人',npcProgress.opened?'礼物可喜欢？夜路慢走。':'钥匙的事别忘啦，村门边的小木匣。']]:[[def.name,id==='earth'?'月亮还在，你的路也还在。':'慢慢走，灯火会等你的。']];
 beginNpcTalk(id,lines);return true;
}
function npcInspect(){return {actors:villagers.map(v=>({id:v.id,state:v.state,position:v.root.position.asArray(),head:v.head.rotation.x,feet:v.feet.map(a=>a.position.y)})),talks:{...npcProgress.talks},key:npcProgress.key,opened:npcProgress.opened,dialogue:npcDialogue?{id:npcDialogue.id,index:npcDialogue.index}:null,chest:secretChest?{position:secretChest.root.position.asArray(),angle:secretChest.angle,gift:secretChest.gift.isEnabled()}:null};}
