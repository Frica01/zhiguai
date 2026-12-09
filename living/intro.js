// LIVING I: original real-time coffin animation, no new asset dependency.
// The existing gameplay actor is animated and handed back to the player.
let awakening=null,awakeCoffin=null;
const loreEntries=new Map([["coffin-custom",{"title":"棺与葬俗","kind":"文化常识","chapter":"第一章","body":"棺木是安置逝者的丧葬器物。中国古代部分墓葬还随葬日用器物与陶俑，映照当时生活和生死观。不同年代、地区的习俗并不相同。小僵尸苏醒属于原创演绎。","source":"大都会艺术博物馆 · 中国早期墓葬中的明器","url":"https://www.metmuseum.org/essays/the-vibrant-role-of-mingqi-in-early-chinese-burials"}],["foxfire",{"title":"荒野鬼火","kind":"民间想象 · 自然解释","chapter":"第一章","body":"夜间忽明忽暗的野外光点常引发幽灵想象。自然界有多种发光现象；关于沼泽鬼火，研究提出甲烷等气体与微小放电有关的解释，不能据此断定所有传说的光点都来自同一种机制。本作青色鬼火为艺术演绎。","source":"斯坦福大学化学系 · 鬼火研究","url":"https://chemistry.stanford.edu/news/will-o-wisps-mysterious-origins-explained-chemistry"}],["rooster",{"title":"金鸡报晓","kind":"民间文化","chapter":"第一章","body":"公鸡啼鸣常被视为破晓的象征，在中国传统艺术里也有吉祥、驱散黑暗的寓意。鸡位列十二生肖之一。本作中公鸡与小僵尸相遇的趣味反应是原创设定。","source":"大都会艺术博物馆 · 鸡年展","url":"https://www.metmuseum.org/exhibitions/listings/2017/year-of-the-rooster"}],["well",{"title":"古井人家","kind":"器物文化","chapter":"第二章","body":"井是传统聚落取水的重要设施。东汉陶制井口与水桶模型曾作为随葬器物，留下古代日常生活的线索。井中倒影的奇遇是本作原创故事。","source":"大都会艺术博物馆 · 东汉井口与水桶","url":"https://www.metmuseum.org/art/collection/search/44321"}],["lamp",{"title":"灯火人间","kind":"节俗文化","chapter":"第二章","body":"灯笼既是照明器物，也是中国节庆中常见的装饰。农历正月十五元宵节有赏灯等习俗。游戏中的古村留灯并不对应某个特定节日。","source":"中国政府网 · 元宵节民俗活动","url":"https://english.www.gov.cn/news/202402/25/content_WS65db0666c6d0868f4e8e4569.html"}],["bamboo",{"title":"竹有清骨","kind":"艺术文化","chapter":"第三章","body":"竹在中国传统绘画中长期受到喜爱；其坚韧常被寄托为品格意象。幽竹秘境的竹海取材于这一艺术传统，并非复刻某座真实山林。","source":"史密森尼亚洲艺术博物馆 · 竹画","url":"https://asia-archive.si.edu/learn/for-educators/teaching-china-with-the-smithsonian/explore-by-object/a-branch-of-bamboo/"}],["mountain-spirit",{"title":"山野有灵","kind":"原创设定","chapter":"第三章","body":"这只玉绿色的小山灵是本作原创生灵。它会戒备、回望、亲近与引路；它究竟是山中的精怪，还是月光留下的一场梦？不必急着找到唯一答案。","source":"本作原创设定","url":null}],["talisman",{"title":"纸符与符箓","kind":"宗教文化 · 原创演绎","chapter":"第四章","body":"符箓在道教传统中具有丰富的仪式与宗教意义，形式并不局限于黄纸朱字，也并非专为对付僵尸而存在。游戏符阵、符号与毛僵进化均为虚构机制，不是宗教仪式教程。","source":"斯坦福哲学百科全书 · 宗教道教","url":"https://plato.stanford.edu/entries/daoism-religion/"}]]);
loreEntries.set('real-guardian',{title:'彩绘陶镇墓兽',chapter:'第一章',kind:'真实馆藏 · 原创异象',body:'【实】北魏至北齐，公元6世纪中后期，彩绘陶镇墓兽（高30.5厘米）。大都会艺术博物馆藏，编号1979.438。古代墓葬中的守护形象，器物造型与残彩可见真实照片。【虚】游戏将原型放大为荒山守墓石像，风起眼中微光为原创异象，并非史实。三维形体由照片推断，非文物扫描。',source:'The Metropolitan Museum of Art · 1979.438 · Public Domain / CC0',url:'https://www.metmuseum.org/art/collection/search/44797',photos:true});
const discoveredLore=new Set(),interactables=new Map();
let selectedLore=null;
function registerInteractable(entry){if(!entry.id||typeof entry.onObserve!=='function')throw Error('invalid interactable');interactables.set(entry.id,entry);}
function discoverLore(id){
 if(!loreEntries.has(id))return false;
 const fresh=!discoveredLore.has(id);discoveredLore.add(id);if(fresh)selectedLore=id;
 const b=document.getElementById('lorePeek');b.hidden=false;b.textContent='志怪录 '+discoveredLore.size+'/'+loreEntries.size;return fresh;
}
function closeLore(){document.getElementById('loreCard').hidden=true;releaseMovement();}
function resetLore(){discoveredLore.clear();selectedLore=null;document.getElementById('lorePeek').hidden=true;closeLore();}
function renderLore(){
 const list=document.getElementById('loreList');list.replaceChildren();
 for(const [id,v] of loreEntries){
  const unlocked=discoveredLore.has(id),b=document.createElement('button');b.type='button';b.dataset.lore=id;b.disabled=!unlocked;b.textContent=unlocked?v.title:'未发现 · '+v.chapter;b.setAttribute('aria-pressed',String(selectedLore===id));b.onclick=()=>{selectedLore=id;renderLore();};list.append(b);
 }
 const v=discoveredLore.has(selectedLore)?loreEntries.get(selectedLore):null;
 document.getElementById('loreCount').textContent=discoveredLore.size+' / '+loreEntries.size+' 篇';
 document.getElementById('loreTitle').textContent=v?.title||'志怪录';
 document.getElementById('loreKind').textContent=v?v.chapter+' · '+v.kind:'';
 document.getElementById('loreBody').textContent=v?.body||'在旅途中观察生灵与器物，发现新的见闻。';
 const source=document.getElementById('loreSource');source.replaceChildren();
 if(v?.photos){const fig=document.createElement('div');fig.id='guardianLorePhotos';fig.style.cssText='display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0';for(let i=0;i<2;i++){const f=document.createElement('figure');f.style.cssText='margin:0;min-width:0';const im=document.createElement('img');im.src=GUARDIAN_ASSET.photos[i];im.alt='真实馆藏镇墓兽 '+(i===0?'侧面':'斜前方');im.style.cssText='width:100%;display:block;border-radius:6px;object-fit:contain;max-height:25vh';const c=document.createElement('figcaption');c.textContent=i===0?'原物侧面':'原物斜前方';f.append(im,c);fig.append(f);}source.append(fig);}

 if(v?.source){if(v.url){const a=document.createElement('a');a.href=v.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=v.source;source.append(a);}else source.textContent=v.source;}
}
function openLore(){if(!discoveredLore.size||mode!=='playing')return;renderLore();document.getElementById('loreCard').hidden=false;releaseMovement();}
document.getElementById('lorePeek').onclick=openLore;document.getElementById('loreClose').onclick=closeLore;
function loreOpen(){return !document.getElementById('loreCard').hidden;}
function addLoreSite(id,label,position,radius){registerInteractable({id:'lore:'+id,label,position,radius,onObserve:()=>discoverLore(id)});}
function loreSetup(k){
 if(k===1||k===2){
  const chicken=actors.find(a=>a.kind==='chicken');
  if(chicken)addLoreSite('rooster','公鸡',()=>chicken.root.position,2.7);
 }
 if(k===1||k===3){
  const lights=scene.meshes.filter(m=>m.name==='spirit light').sort((a,b)=>Math.abs(a.position.x)-Math.abs(b.position.x));
  if(lights.length)addLoreSite('foxfire','鬼火',()=>lights[0].position,Math.max(2.1,Math.abs(lights[0].position.x)-1.1));
 }
 if(k===3){
  const stems=scene.transformNodes.filter(n=>n.name==='bamboo grove stem').sort((a,b)=>Math.abs(a.position.x)-Math.abs(b.position.x));
  if(stems.length)addLoreSite('bamboo','青竹',()=>stems[0].position,Math.max(2.2,Math.abs(stems[0].position.x)-1.1));
 }
 if(k===4)addLoreSite('talisman','符阵',()=>V(0,0,3),1.2);
 if(k===2){registerInteractable({id:'well',onObserve:()=>discoverLore('well')});registerInteractable({id:'lamp',onObserve:()=>discoverLore('lamp')});}
}
function loreStep(r){
 if(near)return;
 let best=null,d=Infinity;
 for(const q of interactables.values()){
  if(!q.position||(q.id!=='lore:real-guardian'&&discoveredLore.has(q.id.slice(5))))continue;
  const p=q.position(),n=Math.hypot(r.position.x-p.x,r.position.z-p.z);
  if(n<q.radius&&n<d){best=q;d=n;}
 }
 if(best){near={id:best.id,label:best.label};const b=document.getElementById('interact');b.disabled=false;b.textContent='观 · '+near.label;}
}
function observeLoreSite(){
 const entry=near&&interactables.get(near.id);if(!entry||!entry.position)return false;
 if(entry.onObserve())tell('志怪录新篇 · '+loreEntries.get(entry.id.slice(5)).title);
 near=null;document.getElementById('interact').disabled=true;return true;
}
function loreInspectSites(){return [...interactables.values()].filter(x=>x.position).map(x=>({id:x.id,position:x.position().asArray(),radius:x.radius}));}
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
