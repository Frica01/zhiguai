// LIVING VI. Original stylized door art; no external textures or paid audio.
let ward=null,landPermit=false,wardAudio=null,wardSounds=0,wardBlocks=0;
loreEntries.set('door-gods',{title:'门神护宅',kind:'民间传说 · 原创演绎',chapter:'第二章',body:'汉代王充《论衡》所引古籍记有神荼、郁垒守鬼门的传说。后来民间门神画有多种形象，寄托护宅祈福的愿望。游戏金光击退与信物通行皆为原创。',source:'国家图书馆 · 汉代及以前的年画',url:'https://memory.nlc.cn/topic/resource/165'});
loreEntries.set('earth-guardian',{title:'一方水土',kind:'民间信俗 · 原创演绎',chapter:'第一章',body:'土地信俗在不同地区有各自的传统，土地神常被视为地方守护神，寄托守土安民的愿望。本作的土地爷劝阻与通行信物是原创故事。',source:'中国非物质文化遗产数字博物馆 · 澳门土地信俗',url:'https://www.ihchina.cn/project_details/23891.html'});
function wardTokens(){return [...(npcProgress.opened?['jade']:[]),...(landPermit?['earth']:[])];}
function wardAllowed(context={stage,tokens:wardTokens()}){return context.stage>=3||context.tokens.includes('jade')||context.tokens.includes('earth');}
function wardReset(){landPermit=false;wardSounds=0;wardBlocks=0;ward=null;}
function awardLand(){if(!landPermit){landPermit=true;discoverLore('earth-guardian');tell('土地爷：莫惊扰人家。赠你一枚通行信物。');}}
function mergeDistantStars(){
 const stars=scene.meshes.filter(m=>m.name==='star');if(stars.length<2)return;
 for(const m of stars)shadow.removeShadowCaster(m);
 const merged=B.Mesh.MergeMeshes(stars,true,true,undefined,false,false);
 if(merged){merged.name='star';merged.receiveShadows=false;shadow.removeShadowCaster(merged);}
}
function wardPoster(p,s){
 const name=s<0?'神荼':'郁垒',texture=new B.DynamicTexture('original door print '+name,{width:128,height:256},scene,false);
 const c=texture.getContext();c.fillStyle='#9f473c';c.fillRect(0,0,128,256);c.strokeStyle='#f0ca80';c.lineWidth=5;c.strokeRect(5,5,118,246);
 const poly=(pts,color)=>{c.fillStyle=color;c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill();};
 poly([[26,183],[36,99],[92,99],[102,183],[76,200],[52,200]],s<0?'#3e706e':'#3f506b');
 poly([[29,105],[43,81],[84,81],[100,105],[85,121],[43,121]],'#e5bc70');
 poly([[43,61],[85,61],[91,91],[78,114],[50,114],[37,91]],'#e9b17f');
 poly([[33,62],[45,35],[64,28],[84,35],[96,62]],'#393d4c');c.fillStyle='#f3c97c';c.fillRect(33,60,63,8);
 c.fillStyle='#342c36';c.fillRect(48,76,13,5);c.fillRect(68,76,13,5);poly([[45,94],[82,94],[76,126],[53,126]],'#372d37');
 c.strokeStyle='#f0ce85';c.lineWidth=5;c.beginPath();c.moveTo(64,130);c.lineTo(64,183);c.moveTo(40,146);c.lineTo(88,146);c.stroke();
 c.fillStyle='#f7dfaa';c.font='bold 24px sans-serif';c.textAlign='center';c.fillText(name,64,232);texture.update();
 const material=mat('door print '+name,'#ffffff',.42);material.diffuseTexture=texture;material.emissiveTexture=texture;material.backFaceCulling=false;
 const m=B.MeshBuilder.CreatePlane('door god print '+name,{width:.48,height:1.15,sideOrientation:B.Mesh.DOUBLESIDE},scene);
 m.rotation.y=Math.PI/2;finish(m,2.145,1.15,s*.88,material,p,false);m.receiveShadows=false;return m;
}
function wardFigure(name,z,s){
 const p=group('apparition '+name,-2.28,0,z);p.rotation.y=s*.23;
 const gold=mat('ward spectral gold','#ffd17c',.82),armor=mat('ward spectral armor '+name,s<0?'#b7d7ba':'#eac59a',.55),dark=mat('ward spectral face','#f7d99d',.65);
 for(const m of [gold,armor,dark]){m.alpha=.72;m.backFaceCulling=false;}
 const parts=[];
 const add=m=>{shadow.removeShadowCaster(m);m.receiveShadows=false;parts.push(m);return m;};
 add(cyl('guardian armored robe',0,1.08,0,.64,1.02,1.5,armor,p,6));
 add(box('guardian breastplate',0,1.46,.33,.68,.69,.13,gold,p));
 add(cyl('guardian belt',0,.95,0,.88,.88,.12,gold,p,6));
 add(sph('guardian head',0,2.06,0,.66,.69,.60,dark,p,5));
 add(cyl('guardian crown',0,2.46,0,.42,.76,.24,gold,p,6));
 add(box('guardian brow',0,2.15,.29,.42,.08,.05,gold,p));
 add(cyl('guardian beard',0,1.79,.25,.33,.08,.36,armor,p,5));
 for(const i of [-1,1]){
  add(sph('guardian shoulder',i*.48,1.63,0,.46,.35,.45,gold,p,3));
  const a=add(box('guardian arm',i*.51,1.19,.04,.26,.72,.29,armor,p));a.rotation.z=i*.20;
 }
 add(cyl('guardian ceremonial staff',s*.72,1.37,.12,.09,.13,2.20,gold,p,5));
 add(sph('guardian staff crown',s*.72,2.49,.12,.25,.30,.25,gold,p,3));
 p.setEnabled(false);return {p,parts};
}
function wardSetup(k){
 ward=null;if(k!==2||!home)return;
 mergeDistantStars();
 const posters=[wardPoster(home.root,-1),wardPoster(home.root,1)];
 const figures=[wardFigure('神荼',-5.65,-1),wardFigure('郁垒',-3.92,1)];
 const ring= B.MeshBuilder.CreateTorus('ward golden wave',{diameter:1.3,thickness:.065,tessellation:24},scene);
 finish(ring,-1.6,.12,-4.78,mat('ward wave','#ffe3a2',.9),null,false);ring.setEnabled(false);
 homePolicies.get('warm-home').guard=wardAllowed;
 ward={posters,figures,ring,time:0,active:false,from:null,last:null};
}
function wardPlay(){
 // Synthesized original drum and bronze-like chord; no dependency on voice availability.
 try{
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
  const ac=wardAudio||(wardAudio=new AC());if(ac.state==='suspended')ac.resume().catch(()=>{});
  const start=ac.currentTime+.02;
  for(const [frequency,delay,duration,volume,end,type] of [[105,0,.48,.18,42,'sine'],[74,.21,.55,.12,37,'sine'],[392,.15,.75,.055,380,'triangle'],[587,.18,.68,.035,560,'sine'],[784,.26,.55,.025,740,'sine']]){
   const o=ac.createOscillator(),g=ac.createGain(),at=start+delay;o.type=type;o.frequency.setValueAtTime(frequency,at);o.frequency.exponentialRampToValueAtTime(end,at+duration);
   g.gain.setValueAtTime(.001,at);g.gain.exponentialRampToValueAtTime(volume,at+.025);g.gain.exponentialRampToValueAtTime(.001,at+duration);o.connect(g);g.connect(ac.destination);o.start(at);o.stop(at+duration+.03);o.onended=()=>{o.disconnect();g.disconnect();};
  }
  wardSounds++;
 }catch(_){}
}
window.addEventListener('pagehide',()=>{if(wardAudio){wardAudio.close().catch(()=>{});wardAudio=null;}});
function wardStart(){
 if(!ward||ward.active)return;ward.active=true;ward.time=0;ward.from=hero.root.position.clone();ward.last='repelled';wardBlocks++;
 releaseMovement();near=null;leap=0;discoverLore('door-gods');
 for(const f of ward.figures){f.p.setEnabled(true);f.p.scaling.setAll(.15);f.p.position.y=.12;}
 ward.ring.setEnabled(true);ward.ring.scaling.setAll(.2);wardPlay();
 document.getElementById('wardCaption').hidden=false;document.getElementById('interact').disabled=true;
 tell('神荼 · 郁垒：吾等镇守此门，邪祟退散！');
}
function wardAdvance(dt){
 if(!ward?.active)return false;
 ward.time+=dt;const u=ward.time;
 const appear=Math.min(1,u/.35),fade=Math.max(0,Math.min(1,(2.2-u)/.55));
 for(const f of ward.figures){f.p.scaling.setAll(Math.max(.05,appear*fade));f.p.position.y=.12+.16*Math.sin(u*2);}
 ward.ring.scaling.setAll(.3+u*1.4);ward.ring.visibility=fade;
 const push=Math.max(0,Math.min(1,(u-.35)/.55));hero.root.position.x=ward.from.x+(Math.max(.15,ward.from.x+1.25)-ward.from.x)*push;hero.root.position.z=ward.from.z;hero.body.position.y=.28*Math.sin(Math.PI*push);hero.body.rotation.z=-.14*Math.sin(Math.PI*push);
 if(u>=2.2){ward.active=false;for(const f of ward.figures)f.p.setEnabled(false);ward.ring.setEnabled(false);hero.body.position.y=0;hero.body.rotation.z=0;releaseMovement();leap=0;document.getElementById('wardCaption').hidden=true;tell('门神守护家宅 · 可凭青玉佩或土地信物通行。');}
 return true;
}
function wardBeforeSetup(){ward=null;document.getElementById('wardCaption').hidden=true;}
function wardInspect(){return {permit:landPermit,allowed:wardAllowed(),blocks:wardBlocks,sounds:wardSounds,audioState:wardAudio?.state??null,active:!!ward?.active,time:ward?.time??0,figures:ward?.figures.map(f=>({enabled:f.p.isEnabled(),scale:f.p.scaling.x,meshes:f.parts.length}))??[],posters:ward?.posters.length??0,last:ward?.last??null};}
