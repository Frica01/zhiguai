"""Derive WORLD III from the exact locked MOBILE GENESIS source. Run build.py first.
The source baseline and its lock are unchanged in Git; this script operates on a fresh build workspace.
"""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent.parent
docs=root/'docs'
lockfile=root/'asset-lock.json'
lock=json.loads(lockfile.read_text())
old='assets/game.a8455538d12d.js'
src=docs/old
g=src.read_text(encoding='utf-8')
def rep(a,b):
 global g
 assert g.count(a)==1, a
 g=g.replace(a,b)
rep('function setup(k){', (root/'world3/forest.js').read_text(encoding='utf-8')+'\nfunction setup(k){forest=null;')
rep("skin=mat('skin'+stage,stage===1?'#d0ded5':'#b8b3db'),coat=mat('coat','#354f83')","skin=mat('skin'+stage,stage===2?'#8dc7a0':stage===1?'#d0ded5':'#b8b3db'),coat=mat('coat'+stage,stage===2?'#285e66':'#354f83')")
rep("needed=k===1?3:2;","needed=k===2?2:3;")
rep("else {ground(k);moon();if(k===1)","else if(k===3){forestScene();}else {ground(k);moon();if(k===1)")
rep("'第二章 · 夜半敲门'][k]","'第二章 · 夜半敲门','第三章 · 山野有灵'][k]")
rep("'灯火古村 / 古井与黑狗 / 通往竹海'][k]","'灯火古村 / 古井与黑狗 / 通往竹海','幽竹秘境 / 溪水青石桥 / 山灵奇遇'][k]")
rep("const coords=k===1?","const coords=k===3?[]:k===1?")
rep("function observe(){if(mode", "function observe(){if(chapter===3){forestObserve();return;}if(mode")
rep("function hud(){document", "function hud(){if(chapter===3){document.getElementById('objective').textContent=gateReady?'青光入体 · 穿过石门':'驻足 · 观察 · 跟随';document.getElementById('count').textContent=collected+' / 3';document.getElementById('rank').textContent=stage===2?'绿僵':'白僵';document.getElementById('progress').style.width=(collected/3*100)+'%';document.getElementById('memoryCount').textContent='见闻 '+memories.size+'/6';document.getElementById('hint').textContent=gateReady?'青光入体，穿过前方石门。':'靠近山灵，然后安静驻足片刻。';return;}document")
rep("action==='village'?'evolve'","(action==='village'||action==='forest')?'evolve'")
rep("else if(action==='village'){stage=1;setup(2);tell('白僵 · 跳得更高，行动更加轻快。');}","else if(action==='village'){stage=1;setup(2);tell('白僵 · 跳得更高，行动更加轻快。');}else if(action==='forest'){stage=1;setup(3);tell('竹影深处，有什么正在望着你。');}")
rep("speed=(stage?3.35:2.8)","speed=(stage===2?3.9:stage?3.35:2.8)")
rep("*(stage?1.0:.8)","*(stage===2?1.25:stage?1.0:.8)")
rep("lifeStep(dt,r,height);","lifeStep(dt,r,height);if(chapter===3)forestStep(dt,r);")
a=g.index("}else{overlay('夜半敲门 · 第一程完'")
b=g.index("}}else if(notice<=0)",a)
g=g[:a]+""" }else if(chapter===2){overlay('夜半敲门 · 第一程完','你带着月华与灯火线索走出了古村。下一站，幽深竹海。','踏入竹海','forest');}else{overlay('山野有灵 · 此间有情','山灵消失在竹影里。你已成为绿僵。\\\\n本次收集 '+total+' 件灵物 · 见闻 '+memories.size+'/6 · 受惊 '+hits+' 次','再走一遍','restart');""".replace('\\\\n','\\n')+g[b:]
rep("tell('门尚未打开，回头寻找剩下的灵物。');","tell(chapter===3?'石门仍旧沉默，回头寻找山灵。':'门尚未打开，回头寻找剩下的灵物。');")
rep("inspect:()=>({version:","inspect:()=>({forest:forestInspect(),version:")

# Comfort edition: replace only presentation/controls; keep the WORLD III world and state machine.
a=g.index('function heroModel(')
b=g.index('function rooster(',a)
g=g[:a]+(root/'world3/hero-q.js').read_text(encoding='utf-8')+g[b:]
a=g.index('let drag=null; if(false)')
b=g.index('function drawSoftware()',a)
g=g[:a]+(root/'world3/view-controls.js').read_text(encoding='utf-8')+'\n'+g[b:]
rep("let v=V(dx,0,-dz).normalize()", "let v=V(dx*Math.sin(cam.alpha)-dz*Math.cos(cam.alpha),0,-dx*Math.cos(cam.alpha)-dz*Math.sin(cam.alpha)).normalize()")
rep("function releaseMovement(){keys={};", "function releaseMovement(){clearView();keys={};")
rep("function setup(k){forest=null;", "function setup(k){clearView();forest=null;")
rep("function overlay(title,body,button,action){mode=", "function overlay(title,body,button,action){clearView();mode=")
rep("inspect:()=>({forest:", "inspect:()=>({camera:{alpha:cam.alpha,beta:cam.beta,radius:cam.radius,pointers:viewTouches.size},heroStyle:'rounded-q',forest:")
# Keep a visible fullscreen affordance on the title/pause panel as well as the HUD.
rep("full.onclick=async()=>{", "const modalFull=document.getElementById('modalFull');full.onclick=async()=>{")
rep("document.addEventListener('fullscreenchange',()=>{syncViewport();releaseMovement();full.textContent=", "modalFull.onclick=()=>full.click();document.getElementById('rotateHint').onclick=()=>full.click();document.addEventListener('fullscreenchange',()=>{syncViewport();releaseMovement();displayNote.textContent='';full.textContent=")
rep("?'退出全屏':'全屏';if(!document.fullscreenElement)", "?'退出全屏':'全屏';modalFull.textContent=document.fullscreenElement?'退出全屏':'横屏全屏';if(!document.fullscreenElement)")


# WORLD IV is a separate art/behavior module added after the exact COMFORT derivation.
rep('function setup(k){clearView();forest=null;', (root/'world4/temple.js').read_text(encoding='utf-8')+'\nfunction setup(k){clearView();forest=null;temple=null;')
rep("else if(k===3){forestScene();}else", "else if(k===4){templeScene();}else if(k===3){forestScene();}else")
rep("'第三章 · 山野有灵'][k]", "'第三章 · 山野有灵','第四章 · 茅山斗法'][k]")
rep("'幽竹秘境 / 溪水青石桥 / 山灵奇遇'][k]", "'幽竹秘境 / 溪水青石桥 / 山灵奇遇','山间道观 / 三重符阵 / 道士奇遇'][k]")
rep("const coords=k===3?[]:","const coords=k>=3?[]:")
rep("function observe(){if(chapter===3)", "function observe(){if(chapter===4){templeObserve();return;}if(chapter===3)")
rep("function hud(){if(chapter===3)", "function hud(){if(chapter===4){document.getElementById('objective').textContent=gateReady?'毛僵觉醒 · 穿过山门':'观符光 · 过三阵 · 遇道士';document.getElementById('count').textContent=collected+' / 3';document.getElementById('rank').textContent=stage===3?'毛僵':'绿僵';document.getElementById('progress').style.width=(collected/3*100)+'%';document.getElementById('memoryCount').textContent='见闻 '+memories.size+'/7';document.getElementById('hint').textContent=gateReady?'道士让开山门，继续向前。':'金光危险 · 青光通行 · 也可跳过符阵';return;}if(chapter===3)")
rep("(action==='village'||action==='forest')", "(action==='village'||action==='forest'||action==='temple')")
rep("else if(action==='forest'){stage=1;setup(3);tell('竹影深处，有什么正在望着你。');}", "else if(action==='forest'){stage=1;setup(3);tell('竹影深处，有什么正在望着你。');}else if(action==='temple'){stage=2;setup(4);tell('山间道观，符光忽明忽暗。');}")
rep("let r=hero.root;let dx=", "let r=hero.root;const previousZ=r.position.z;let dx=")
rep("speed=(stage===2?3.9:stage?3.35:2.8)", "speed=(stage===3?4.25:stage===2?3.9:stage?3.35:2.8)")
rep("*(stage===2?1.25:stage?1.0:.8)", "*(stage===3?1.45:stage===2?1.25:stage?1.0:.8)")
rep("if(chapter===3)forestStep(dt,r);", "if(chapter===3)forestStep(dt,r);if(chapter===4)templeStep(dt,r,height,previousZ);")
a=g.index("}else{overlay('山野有灵 · 此间有情'")
b=g.index("}}else if(notice<=0)",a)
g=g[:a]+""" }else if(chapter===3){overlay('山野有灵 · 此间有情','山灵消失在竹影里。你已成为绿僵。','走向山间道观','temple');}else{overlay('茅山斗法 · 道亦有情','小道士挥手告别，毛僵踏出山门。\\\\n本次收集 '+total+' 件灵物 · 见闻 '+memories.size+'/7 · 受惊 '+hits+' 次','再走一遍','restart');""".replace('\\\\n','\\n')+g[b:]
rep("chapter===3?'石门仍旧沉默，回头寻找山灵。':", "chapter===4?'山门未开，先通过符阵并与道士交流。':chapter===3?'石门仍旧沉默，回头寻找山灵。':")
rep("inspect:()=>({camera:", "inspect:()=>({temple:templeInspect(),camera:")
# New form retains the original silhouette and adds a small crown of soft fur.
rep("['#bdb8de','#d5e3d9','#95cfa7'][stage]", "['#bdb8de','#d5e3d9','#95cfa7','#c2b9a8'][stage]")
rep("stage===2?'#36737a':'#405e99'", "stage===3?'#684f7d':stage===2?'#36737a':'#405e99'")
rep("const tag=group('talisman',0,2.09,.58,body);", "if(stage===3){const fur=mat('soft fur','#c4b9b0');for(const s of [-1,1])for(let j=0;j<3;j++){const o=sph('soft cheek tuft',s*(.47+j*.025),1.47+j*.085,-.02,.19,.22,.21,fur,body,7);o.rotation.z=s*.35;}for(const s of [-1,1])sph('soft fur cuff',s*.22,.54,0,.20,.19,.30,fur,body,7);}const tag=group('talisman',0,2.09,.58,body);")


# LIVING I. Intro owns only chapter-one start/replay; existing worlds remain unchanged.
rep('function setup(k){clearView();forest=null;temple=null;', (root/'living/intro.js').read_text(encoding='utf-8')+'\nfunction setup(k){clearView();forest=null;temple=null;awakening=null;awakeCoffin=null;interactables.clear();closeLore();')
rep("coffin(-2.8,5.7,-.2,true);", "awakeCoffin=makeAwakeCoffin();")
rep("function step(dt){syncViewport();if(mode!=='playing')return;", "function step(dt){syncViewport();if(mode==='intro'){awakeStep(dt);return;}if(mode!=='playing')return;")
rep("memories.clear();setup(1);tell('醒来吧，小僵尸！沿着月光去往山门。');", "memories.clear();resetLore();setup(1);beginAwakening();return;")
rep("const coff=scene.transformNodes.find(n=>n.name==='coffin');", "const coff=scene.transformNodes.find(n=>n.name==='coffin');if(coff)registerInteractable({id:'coffin',onObserve:()=>discoverLore('coffin-custom')});")
rep("memories.add(near.id);tell(near.story);", "memories.add(near.id);interactables.get(near.id)?.onObserve();tell(near.story);")
rep("inspect:()=>({temple:", "inspect:()=>({intro:awakeInspect(),lore:[...discoveredLore],interactables:[...interactables.keys()],temple:")


# Fullscreen labels must follow the actual browser state even if fullscreenchange is delayed.
rep("function syncViewport(){const now=viewportStamp();", "function syncFullscreenLabels(){const active=!!document.fullscreenElement;const a=document.getElementById('full'),b=document.getElementById('modalFull');const x=active?'退出全屏':'全屏',y=active?'退出全屏':'横屏全屏';if(a.textContent!==x)a.textContent=x;if(b.textContent!==y)b.textContent=y;}function syncViewport(){syncFullscreenLabels();const now=viewportStamp();")
rep("await document.exitFullscreen();return;", "await document.exitFullscreen();syncFullscreenLabels();return;")
rep("await document.documentElement.requestFullscreen();if(screen.orientation", "await document.documentElement.requestFullscreen();syncFullscreenLabels();if(screen.orientation")


# LIVING II: optional cultural observations, separate from story memories and progression.
rep("function observe(){if(chapter===4)", "function observe(){if(mode==='playing'&&!loreOpen()&&observeLoreSite())return;if(loreOpen())return;if(chapter===4)")
rep("lifeSetup(k);", "lifeSetup(k);loreSetup(k);")
rep("if(chapter===4)templeStep(dt,r,height,previousZ);", "if(chapter===4)templeStep(dt,r,height,previousZ);loreStep(r);")
rep("if(mode!=='playing')return;elapsed+=dt;", "if(mode!=='playing'||loreOpen())return;elapsed+=dt;")
rep("memories.add(near.id);tell(spiritStories[i]);", "memories.add(near.id);discoverLore('mountain-spirit');tell(spiritStories[i]);")
rep("memories.add('priest');near=null;", "memories.add('priest');discoverLore('talisman');near=null;")
rep("lore:[...discoveredLore],interactables:", "lore:[...discoveredLore],loreSites:loreInspectSites(),interactables:")


# LIVING III: add scene-local actors without changing existing progression or input.
rep("function setup(k){clearView();forest=null;temple=null;awakening=null;", (root/'living/npcs.js').read_text(encoding='utf-8')+"\nfunction setup(k){clearView();forest=null;temple=null;awakening=null;")
rep("lifeSetup(k);loreSetup(k);", "lifeSetup(k);loreSetup(k);npcSetup(k);")
rep("memories.clear();resetLore();setup(1);", "memories.clear();resetLore();resetNpcProgress();setup(1);")
rep("function observe(){if(mode==='playing'&&!loreOpen()&&observeLoreSite())return;", "function observe(){if(mode!=='playing'||loreOpen()||npcOpen())return;if(observeNpc())return;if(observeLoreSite())return;")
rep("if(mode!=='playing'||loreOpen())return;elapsed+=dt;", "if(mode!=='playing'||loreOpen()||npcOpen())return;elapsed+=dt;")
rep("loreStep(r);", "loreStep(r);npcStep(dt,r);")
rep("function openLore(){if(!discoveredLore.size||mode!=='playing')return;", "function openLore(){if(!discoveredLore.size||mode!=='playing'||npcOpen())return;")
rep("function overlay(title,body,button,action){clearView();mode=", "function overlay(title,body,button,action){clearView();closeNpcDialogue();closeLore();mode=")
rep("inspect:()=>({intro:", "inspect:()=>({npc:npcInspect(),intro:")


# LIVING IV: tiny distant star boxes retain exact positions and RNG draw count.
rep("let p=sph('star',x,y,z,.08,.08,.08,mat('star','#e5dfd3',.9),null,4);", "let p=chapter<=2?box('star',x,y,z,.08,.08,.08,mat('star','#e5dfd3',.9)):sph('star',x,y,z,.08,.08,.08,mat('star','#e5dfd3',.9),null,4);")
rep("function setup(k){clearView();forest=null;temple=null;awakening=null;", (root/'living/ecology.js').read_text(encoding='utf-8')+"\nfunction setup(k){clearView();forest=null;temple=null;awakening=null;")
rep("lifeSetup(k);loreSetup(k);npcSetup(k);", "lifeSetup(k);loreSetup(k);npcSetup(k);ecoSetup(k);")
rep("loreStep(r);npcStep(dt,r);", "ecoStep(dt,r);loreStep(r);npcStep(dt,r);")
rep("inspect:()=>({npc:", "inspect:()=>({ecology:ecoInspect(),npc:")


# Display prerequisite: separate layout from the native fullscreen request.
rep("const pointerSets=[];", (root/'living/display.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
a=g.index("const full=document.getElementById('full'),displayNote=")
b=g.index("function onResize()",a)
g=g[:a]+g[b:]
rep("function syncFullscreenLabels(){const active=!!document.fullscreenElement;", "function syncFullscreenLabels(){const active=realFullscreen();")
rep("y=active?'退出全屏':'横屏全屏'", "y=active?'退出全屏':'全屏'")
rep("setup(1);overlay('我欲成魃'", "initDisplayStage();setup(1);overlay('我欲成魃'")
rep("viewTouches.set(e.pointerId,{x:e.clientX,y:e.clientY})", "viewTouches.set(e.pointerId,stagePoint(e.clientX,e.clientY))") if g.count("viewTouches.set(e.pointerId,{x:e.clientX,y:e.clientY})")==1 else None
# Both pointer-down and move use the same local coordinates.
g=g.replace("viewTouches.set(e.pointerId,{x:e.clientX,y:e.clientY})","viewTouches.set(e.pointerId,stagePoint(e.clientX,e.clientY))")
rep("const oldGap=gapView();viewTouches.set", "const local=stagePoint(e.clientX,e.clientY),oldGap=gapView();viewTouches.set")
rep("(e.clientX-prev.x)", "(local.x-prev.x)") if g.count("(e.clientX-prev.x)")==1 else None
g=g.replace("(e.clientX-prev.x)","(local.x-prev.x)").replace("(e.clientY-prev.y)","(local.y-prev.y)")
rep("inspect:()=>({ecology:", "inspect:()=>({display:stageInspect(),ecology:")


# LIVING V: separately rendered interior, exterior retained and paused.
rep("function setup(k){clearView();forest=null;temple=null;awakening=null;", (root/'living/room.js').read_text(encoding='utf-8')+"\nfunction setup(k){roomBeforeSetup();clearView();forest=null;temple=null;awakening=null;")
rep("house(-5.2,-4.8,4.1,3.1,.05);", "homeExterior(house(-5.2,-4.8,4.1,3.1,.05));")
rep("npcSetup(k);ecoSetup(k);", "npcSetup(k);ecoSetup(k);homeSetup(k);")
rep("resetNpcProgress();setup(1);", "resetNpcProgress();homeReset();setup(1);")
rep("if(observeNpc())return;", "if(roomObserve())return;if(observeNpc())return;")
rep("if(mode!=='playing'||loreOpen()||npcOpen())return;elapsed+=dt;", "if(mode!=='playing'||loreOpen()||npcOpen())return;if(roomAdvance(dt))return;elapsed+=dt;")
rep("npcStep(dt,r);", "npcStep(dt,r);homeStep(dt,r);")
rep("inspect:()=>({display:", "inspect:()=>({room:roomInspect(),display:")


# LIVING VI: scene-local guardians and optional permission, no main-route gate.
rep("function setup(k){roomBeforeSetup();clearView();", (root/'living/guardians.js').read_text(encoding='utf-8')+"\nfunction setup(k){roomBeforeSetup();wardBeforeSetup();clearView();")
rep("homeSetup(k);", "homeSetup(k);wardSetup(k);")
rep("homeReset();setup(1);", "homeReset();wardReset();setup(1);")
rep("if(roomAdvance(dt))return;", "if(wardAdvance(dt)||roomAdvance(dt))return;")
rep("if(roomObserve())return;", "if(ward?.active||roomObserve())return;")
rep("inspect:()=>({room:", "inspect:()=>({ward:wardInspect(),room:")


# MOBILE IMMERSION: touch floating stick and startup display choice; preserve fixed and keyboard input.
rep("const pointerSets=[];", (root/'living/mobile-input.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
rep("function releaseMovement(){clearView();", "function releaseMovement(){clearFloating();clearView();")
rep("if(changed){releaseMovement();applyQuality();}", "if(changed){releaseMovement();applyQuality();}startupSync();")
rep("if(!cam||chapter===0||mode!=='playing'||viewTouches.size>=2", "if(floatStart(e))return;if(!cam||chapter===0||mode!=='playing'||viewTouches.size>=2")
rep("const prev=viewTouches.get(e.pointerId);", "if(floatMove(e))return;const prev=viewTouches.get(e.pointerId);")
rep("e=>viewTouches.delete(e.pointerId)", "e=>{if(!floatEnd(e))viewTouches.delete(e.pointerId)}")
# Use same analog direction/power in exterior and room. The existing normalized keyboard behavior stays exact.
axes_source="dx=(keys.ArrowRight||keys.d?1:0)-(keys.ArrowLeft||keys.a?1:0),dz=(keys.ArrowUp||keys.w?1:0)-(keys.ArrowDown||keys.s?1:0)"
assert g.count(axes_source)==2
g=g.replace(axes_source,"[dx,dz,power]=moveAxes()")
rep("v.x*speed*dt","v.x*speed*dt*power")
rep("v.z*speed*dt","v.z*speed*dt*power")
rep("v.x*2.8*dt","v.x*2.8*dt*power")
rep("v.z*2.8*dt","v.z*2.8*dt*power")
rep("cam.radius*oldGap/gap,9,18","cam.radius*oldGap/gap,5,18")
rep("cam.radius*Math.exp(e.deltaY*.001),9,18","cam.radius*Math.exp(e.deltaY*.001),5,18")
rep("cam.lowerRadiusLimit=k===0?3.6:10","cam.lowerRadiusLimit=k===0?3.6:5") if g.count("cam.lowerRadiusLimit=k===0?3.6:10")==1 else None
rep("cam.radius=12.5;if(!software)cam.detachControl();","cam.radius=12.5;cam.lowerRadiusLimit=5;if(!software)cam.detachControl();")
rep("engine.runRenderLoop(update);if(new URLSearchParams","initMobileInput();engine.runRenderLoop(update);if(new URLSearchParams")
rep("inspect:()=>({ward:","inspect:()=>({input:floatInspect(),ward:")


# EXPERIENCE I: preserve gameplay state while settings / restart confirmation are visible.
rep("const pointerSets=[];", (root/'living/experience.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
rep("initMobileInput();engine.runRenderLoop(update);", "initMobileInput();initExperience();engine.runRenderLoop(update);")
rep("g.connect(ac.destination);o.start(at)", "g.connect(uxAudioBus(ac));o.start(at)")
rep("inspect:()=>({input:", "inspect:()=>({ux:uxInspect(),input:")


# SOUND I: scores and scene-local audio without any model or external asset dependency.
rep("const pointerSets=[];", (root/'living/soundscape.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
rep("initExperience();engine.runRenderLoop(update);", "initExperience();initSound();engine.runRenderLoop(update);")
rep("function step(dt){syncViewport();", "function step(dt){syncViewport();soundSync();")
rep("wardReset();setup(1);", "wardReset();soundReset();setup(1);")
rep("inspect:()=>({ux:", "soundRender,soundProbe,soundCapture,inspect:()=>({sound:soundInspect(),ux:")


# SOUND II: event-local foley, original music source unchanged.
rep("const pointerSets=[];", (root/'living/foley.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
rep("initSound();engine.runRenderLoop(update);", "initSound();fxInit();engine.runRenderLoop(update);")
rep("function step(dt){syncViewport();soundSync();", "function step(dt){syncViewport();soundSync();fxSync();")
rep("soundReset();setup(1);", "soundReset();fxReset();setup(1);")
rep("function jump(){if(mode==='playing'&&leap<=0){leap=.72;}}", "function jump(){if(mode==='playing'&&leap<=0){leap=.72;fxEmit('jump');}}")
rep("if(leap>0)leap=Math.max(0,leap-dt);", "if(leap>0){leap=Math.max(0,leap-dt);if(leap===0)fxEmit('land');}")
rep("leap=Math.max(0,leap-dt);const phase=q.clock", "if(leap>0){leap=Math.max(0,leap-dt);if(leap===0)fxEmit('land');}const phase=q.clock")
rep("a.state='alert';a.clock=0;", "a.state='alert';a.clock=0;fxEmit(a.kind==='dog'?'dog':'rooster',a.root.position);")
rep("hits++;grace=1.6;fright=.8;", "hits++;grace=1.6;fright=.8;fxEmit('startle');")
rep("ecology.counts.flights++;", "ecology.counts.flights++;fxEmit('flap',a.root.position);")
rep("e.counts[s.type]++;h.state='lay';", "e.counts[s.type]++;fxEmit('hen',h.root.position);h.state='lay';")
rep("e.counts.hatched++;", "e.counts.hatched++;fxEmit('hatch',s.root.position);")
rep("else e.counts.cracked++;", "else {e.counts.cracked++;fxEmit('shell',s.root.position);}")
rep("catSeen=true;tell(", "catSeen=true;fxEmit('cat');tell(")
rep("releaseMovement();opening=.6;return true;", "releaseMovement();opening=.6;fxEmit('knock');return true;")
rep("soundRender,soundProbe,soundCapture,inspect:()=>({sound:", "soundRender,soundProbe,soundCapture,fxPCM:id=>Array.from(fxPCM(id)),fxProbe,fxSpatial:(x,z)=>fxSpatial({x,z},{x:0,z:0},Math.PI/2),inspect:()=>({fx:fxInspect(),sound:")


# SOUND II character audition: immutable compressed audio payload in the hashed game JS.
voicepack=json.loads((root/'living/voice-pack.json').read_text(encoding='utf-8'))
assert set(voicepack)=={'earth','granny','watch','guardian','narration1','narration2','narration3','narration4'}
import base64
# The accepted source pack stays unchanged in Git. Overlay exact human-audition WAV bytes.
selected=json.loads((root/'living/voice-selected-runtime.json').read_text(encoding='utf-8'))
selection=json.loads((root/'living/selected-voices.json').read_text(encoding='utf-8'))
assert set(selected)=={'earth','granny','watch','priest','guardian'}
# Persisted raw and audition recordings, selection and provenance are independently checked.
voice_assets=root/'selected-voice-assets'
assert json.loads((voice_assets/'selection.json').read_text(encoding='utf-8'))==selection
voice_source=json.loads((voice_assets/'source.json').read_text(encoding='utf-8'))
assert all(voice_source[k]==selection[k] for k in ['model','revision','license']) and len(voice_source['files'])==selection['model_files']
voice_keys=json.loads((voice_assets/'blind-keys.json').read_text(encoding='utf-8'))
for k,r in selection['roles'].items():
 name=k+'-'+r['variant']
 key=str(r['sample']) if k=='granny' else k+'-'+str(r['sample'])
 assert voice_keys['granny' if k=='granny' else 'ensemble'][key]==r['variant']
 for suffix,kind in [('.wav','raw'),('-listen.wav','listen')]:
  b=(voice_assets/(name+suffix)).read_bytes()
  assert hashlib.sha256(b).hexdigest()==r[kind],name+suffix
  if kind=='listen':assert base64.b64decode(selected[k]['wav'],validate=True)==b

original_narration={k:v for k,v in voicepack.items() if k.startswith('narration')}
for k,v in selected.items():
 r=selection['roles'][k]
 assert v['sha256']==r['listen'] and v['original_sha256']==r['raw'] and v['text']==r['line'] and v['duration']==r['duration']
 if k in voicepack:assert v['text']==voicepack[k]['text']
voicepack.update(selected)
assert all(voicepack[k]==v for k,v in original_narration.items())
for v in voicepack.values():
 assert hashlib.sha256(base64.b64decode(v.get('wav',v.get('mp3')),validate=True)).hexdigest()==v['sha256'] and v['peak']<.9
rep("const pointerSets=[];", "const voicePack="+json.dumps(voicepack,ensure_ascii=False,separators=(',',':'))+";\n"+(root/'living/speech.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
rep("initSound();fxInit();engine.runRenderLoop(update);", "initSound();fxInit();speechInit();engine.runRenderLoop(update);")
rep("function step(dt){syncViewport();soundSync();fxSync();", "function step(dt){syncViewport();speechSync();soundSync();fxSync();")
rep("soundReset();fxReset();setup(1);", "soundReset();fxReset();speechReset();setup(1);")
rep("function closeNpcDialogue(){npcDialogue=null;", "function closeNpcDialogue(){speechCancel('npc');npcDialogue=null;")
rep("document.getElementById('npcWords').textContent=entry[1];", "document.getElementById('npcWords').textContent=entry[1];speechNpc(q,entry);")
rep("ward.ring.setEnabled(true);ward.ring.scaling.setAll(.2);wardPlay();", "ward.ring.setEnabled(true);ward.ring.scaling.setAll(.2);wardPlay();speechRequest('guardian','guardian',voicePack.guardian.text);")
rep("awakening.time=6.4;awakening.phase=", "speechSeen.add(1);speechCancel('narration');awakening.time=6.4;awakening.phase=")
rep("function overlay(title,body,button,action){clearView();", "function overlay(title,body,button,action){speechCancel();clearView();")
rep("releaseMovement();mode='menu';", "releaseMovement();speechCancel();mode='menu';")
rep("uxPrefs.muted=!uxPrefs.muted;uxSoundSync();", "uxPrefs.muted=!uxPrefs.muted;if(uxPrefs.muted)speechCancel();uxSoundSync();")
rep("const duck=!!ward?.active||npcOpen()||loreOpen();", "const duck=!!ward?.active||npcOpen()||loreOpen()||speechDucking();")
rep("inspect:()=>({fx:fxInspect(),sound:", "speechProbe,inspect:()=>({speech:speechInspect(),fx:fxInspect(),sound:")


# AUDIO HOTFIX: explicit retry, real audio status, menu audition; preserve original mute semantics.
rep("uxEl('soundMode').onclick=()=>{uxPrefs.muted=!uxPrefs.muted;if(uxPrefs.muted)speechCancel();uxSoundSync();uxSave();};", "uxEl('soundMode').onclick=e=>{if(!e.isTrusted)return;if(!uxPrefs.muted&&(!wardAudio||wardAudio.state!=='running'||soundBlocked)){void soundTry();return;}uxPrefs.muted=!uxPrefs.muted;if(uxPrefs.muted)speechCancel();uxSoundSync();uxSave();if(!uxPrefs.muted)void soundTry();};")


# EXPERIENCE FINAL · polish real existing interactions; no content expansion.
rep("const pointerSets=[];", (root/'living/feel.js').read_text(encoding='utf-8')+"\nconst pointerSets=[];")
rep("function step(dt){syncViewport();speechSync();soundSync();fxSync();", "function step(dt){worldStep(dt);feelTick(dt);}function worldStep(dt){syncViewport();speechSync();soundSync();fxSync();")
rep("function closeNpcDialogue(){speechCancel('npc');npcDialogue=null;", "function closeNpcDialogue(){feelRestore();speechCancel('npc');npcDialogue=null;")
rep("inspect:()=>({speech:speechInspect(),", "inspect:()=>({feel:feelInspect(),speech:speechInspect(),")


# WORLD V · isolated cloud pass, preserve previous chapter behavior.
rep("function setup(k){roomBeforeSetup();wardBeforeSetup();clearView();", (root/'world5/cloudpass.js').read_text(encoding='utf-8')+"\nfunction setup(k){skyTrial=null;document.getElementById('jump').textContent=k===5?'飞':'跃';roomBeforeSetup();wardBeforeSetup();clearView();")
rep("else if(k===4){templeScene();}", "else if(k===5){skyScene();}else if(k===4){templeScene();}")
rep("'第四章 · 茅山斗法'][k]", "'第四章 · 茅山斗法','第五章 · 飞天遁地'][k]")
rep("'山间道观 / 三重符阵 / 道士奇遇'][k]", "'山间道观 / 三重符阵 / 道士奇遇','云崖 / 御风越断崖 / 遁地穿山'][k]")
rep("action==='forest'||action==='temple')", "action==='forest'||action==='temple'||action==='cloudpass')")
rep("else if(action==='temple'){stage=2;setup(4);tell('山间道观，符光忽明忽暗。');}", "else if(action==='temple'){stage=2;setup(4);tell('山间道观，符光忽明忽暗。');}else if(action==='cloudpass'){stage=3;setup(5);tell('山门之外，天地忽然开阔。');}")
rep("','再走一遍','restart');}}else if(notice<=0)", "','踏上云崖','cloudpass');}}else if(notice<=0)")
rep("function hud(){if(chapter===4)", "function hud(){if(chapter===5){skyHud();return;}if(chapter===4)")
rep("function jump(){if(mode==='playing'&&leap<=0){leap=.72;fxEmit('jump');}}", "function jump(){if(chapter===5){skyFly();return;}if(mode==='playing'&&leap<=0){leap=.72;fxEmit('jump');}}")
rep("if(wardAdvance(dt)||roomAdvance(dt))return;elapsed+=dt;", "if(wardAdvance(dt)||roomAdvance(dt))return;if(chapter===5){skyStep(dt);return;}elapsed+=dt;")
rep("if(observeNpc())return;", "if(chapter===5){skyObserve();return;}if(observeNpc())return;")
rep("document.getElementById('interact').onclick=observe;", """const interactButton=document.getElementById('interact');
interactButton.onclick=observe;
interactButton.addEventListener('pointerup',e=>{
 if(chapter===5&&e.pointerType==='touch'&&interactButton.contains(document.elementFromPoint(e.clientX,e.clientY)))observe();
});""")
rep("['#bdb8de','#d5e3d9','#95cfa7','#c2b9a8'][stage]", "['#bdb8de','#d5e3d9','#95cfa7','#c2b9a8','#c9dcea'][stage]")
rep("stage===3?'#684f7d':stage===2", "stage===4?'#456f95':stage===3?'#684f7d':stage===2")
rep("if(stage===3){const fur=", "if(stage>=3){const fur=")
rep("const active=mode==='intro'||mode==='playing',key=outdoor?5:chapter;", "const active=mode==='intro'||mode==='playing',key=outdoor?5:chapter===5?3:chapter;")
rep("inspect:()=>({feel:feelInspect(),", "inspect:()=>({sky:skyInspect(),feel:feelInspect(),")

# SOUL & VOICE: only gate-triggered chapter notices, not title/pause/restart.
rep("function overlay(title,body,button,action){", """function chapterNotice(title,body,button,action){
 if(uxPrefs.chapterPrompts){overlay(title,body,button,action);return;}
 if(action==='restart'){tell('飞天遁地 · 云崖试炼完成');return;}
 // Reuse the original transition callback without showing a blocking frame.
 overlay(title,body,button,action);document.getElementById('modalGo').click();
 tell(title);
}
function overlay(title,body,button,action){""")
for title in ['月华入体 · 白僵','夜半敲门 · 第一程完','山野有灵 · 此间有情','茅山斗法 · 道亦有情']:
 rep("overlay('"+title,"chapterNotice('"+title)
rep("inspect:()=>({sky:skyInspect(),", "setChapterPrompts:v=>{uxPrefs.chapterPrompts=!!v;uxChapterRefresh();},inspect:()=>({sky:skyInspect(),")
# REBIRTH II: wilderness geometry is scene-local and uses the existing simulation/audio lifecycle.
rep("function setup(k){skyTrial=null;", (root/'research/guardian-return/runtime.generated.js').read_text(encoding='utf-8')+'\n'+(root/'living/real-guardian.js').read_text(encoding='utf-8')+'\n'+(root/'living/moon-wilderness.js').read_text(encoding='utf-8')+"\nfunction setup(k){moonWild=null;skyTrial=null;")
rep("let targetZ=Math.max", "if(chapter===1)moonWildStep(dt);let targetZ=Math.max")
rep("document.querySelectorAll('[data-view]')", "if(k===1)moonWildBuild();document.querySelectorAll('[data-view]')")
rep("inspect:()=>({sky:skyInspect(),", "guardianDetail,inspect:()=>({moonWild:moonWildInspect(),sky:skyInspect(),")
data=g.encode('utf-8')
digest=hashlib.sha256(data).hexdigest()
new='assets/game.'+digest[:12]+'.js'
(docs/new).write_bytes(data)
src.unlink()
lock.pop(old);lock[new]=digest
lockfile.write_text(json.dumps(lock,indent=2)+'\n')
for name in ['index.html','sw.js']:
 p=docs/name;s=p.read_text(encoding='utf-8')
 assert s.count(old)==1
 s=s.replace(old,new)
 if name=='sw.js':s=s.replace('a8455538d12d76fa-v3',digest[:16]+'-world5-cloudpass-v1')
 if name=='index.html':
  s=s.replace('<button id="pause">暂停</button>','<button id="pause">暂停</button><button id="viewReset" aria-label="恢复默认视角">视角</button>')
  s=s.replace('<div id="rotateHint" role="status">建议横持手机 · 体验完整画面</div>','<button id="rotateHint" aria-label="尝试横屏全屏">横持手机 · 点击尝试全屏</button>')
  s=s.replace('<button id="modalGo"></button>','<button id="modalGo"></button><button id="modalFull" type="button">横屏全屏</button>')
  s=s.replace('</style>', '#rotateHint{pointer-events:auto;cursor:pointer;white-space:normal;max-width:85%}#viewReset{padding:9px 7px}.mission button{margin-left:2px}#modalFull{margin-left:7px;background:#43566b;color:#fff3d4;padding:9px 13px}.top{padding-right:max(12px,env(safe-area-inset-right));padding-left:max(12px,env(safe-area-inset-left))}@media(max-height:450px){.mission button{padding:7px 7px}.mission{min-width:145px}}@media(orientation:portrait){.mission button{padding:7px 5px}}canvas:active{cursor:grabbing}</style>')

  s=s.replace('</body>','<div id="introUi" hidden><span id="introCaption" aria-live="polite"></span><button id="introSkip">跳过开场</button></div><button id="lorePeek" hidden>志怪见闻</button><aside id="loreCard" hidden role="region" aria-label="志怪见闻"><strong id="loreTitle"></strong><small id="loreKind"></small><p id="loreBody"></p><button id="loreClose">收起</button></aside></body>')
  s=s.replace('</style>', '.awakening .bottom{visibility:hidden}.awakening #pause,.awakening #viewReset{visibility:hidden}.awakening .mission #objective,.awakening .mission #count,.awakening .mission .meter{visibility:hidden}#introUi{position:absolute;inset:auto 0 max(10px,env(safe-area-inset-bottom));display:flex;align-items:center;justify-content:center;gap:12px;padding:10px 16px;background:linear-gradient(transparent,#131c2cc9);z-index:2}#introCaption{text-align:center;font-size:clamp(13px,2.3vw,18px);text-shadow:0 2px 7px #121a26}#introSkip{flex:none;font-size:12px}#lorePeek{position:absolute;left:max(12px,env(safe-area-inset-left));top:32%;font-size:12px;background:#38485eea;z-index:2}#loreCard{position:absolute;left:max(12px,env(safe-area-inset-left));top:22%;width:min(260px,55vw);padding:12px;border:1px solid #e6d3a65c;background:#202b41f2;border-radius:12px;z-index:2;font-size:12px}#loreCard strong,#loreCard small{display:block}#loreCard small{color:#edc98a;margin-top:5px}#loreCard p{line-height:1.65;margin:7px 0}#introUi[hidden],#loreCard[hidden],#lorePeek[hidden]{display:none}@media(max-height:450px){#loreCard{top:18%;width:min(250px,45vw);padding:8px}#loreCard p{font-size:11px;line-height:1.45}}</style>')

  s=s.replace('<strong id="loreTitle"></strong>','<header class="lore-head"><b>华夏志怪录</b><span id="loreCount"></span></header><div class="lore-layout"><nav id="loreList" aria-label="见闻目录"></nav><section class="lore-page"><strong id="loreTitle"></strong>')
  s=s.replace('<button id="loreClose">收起</button>','<div id="loreSource"></div></section></div><button id="loreClose">收起</button>')
  s=s.replace('</style>', '#loreCard{left:50%;top:50%;transform:translate(-50%,-50%);width:min(650px,92vw);max-height:86dvh;overflow:auto;padding:12px 14px;background:#1b273aF8;box-shadow:0 12px 50px #101b2bd9}.lore-head{display:flex;justify-content:space-between;align-items:center;color:#f4d697;font-size:16px;border-bottom:1px solid #cba76755;padding-bottom:7px;margin-bottom:8px}.lore-head span{font-size:12px}.lore-layout{display:grid;grid-template-columns:minmax(100px,1fr) minmax(0,2fr);gap:10px}#loreList{display:grid;gap:4px;align-content:start;overflow:auto;max-height:52dvh}#loreList button{padding:7px 6px;font-size:12px;text-align:left;touch-action:pan-y}#loreList button[aria-pressed=true]{background:#695935;color:#ffecbc}#loreList button:disabled{opacity:.4}.lore-page{padding:5px 7px;color:#f3e7d0}#loreTitle{font-size:19px}#loreBody{font-size:14px!important;line-height:1.65!important}#loreSource{font-size:11px;color:#c5c9c4;overflow-wrap:anywhere}#loreSource a{color:#f1ce86}#loreClose{margin-top:8px;float:right}#lorePeek{top:30%;padding:8px 10px}@media(max-height:450px){#loreCard{top:50%;width:min(610px,92vw);padding:8px 12px}#loreList{max-height:48dvh}#loreBody{font-size:13px!important;line-height:1.5!important}#loreTitle{font-size:17px}}@media(max-width:420px){.lore-layout{grid-template-columns:1fr}#loreList{grid-template-columns:1fr 1fr;max-height:25dvh}#loreCard{max-height:88dvh}}</style>')

  s=s.replace('</body>','<button id="npcKey" hidden disabled></button><aside id="npcTalk" role="dialog" aria-label="人物对话" hidden><header><strong id="npcSpeaker"></strong><span id="npcPage"></span></header><p id="npcWords" aria-live="polite"></p><footer><button id="npcClose">暂别</button><button id="npcNext">继续</button></footer></aside></body>')
  s=s.replace('</style>', '#npcTalk{position:absolute;z-index:2;left:50%;bottom:max(16px,env(safe-area-inset-bottom));transform:translateX(-50%);width:min(540px,88vw);padding:14px 18px;border:1px solid #d9b67788;background:#202a3df5;border-radius:14px;box-shadow:0 8px 28px #101b2d99;color:#f5ead6}#npcTalk header,#npcTalk footer{display:flex;justify-content:space-between;align-items:center;gap:8px}#npcTalk header strong{font-size:17px;color:#f4d38a}#npcTalk header span{font-size:12px;color:#bfc4c3}#npcWords{font-size:15px;line-height:1.65;margin:8px 0 10px;min-height:2.8em}#npcNext{background:#d5b373;color:#263345;min-width:80px}#npcKey{position:absolute;left:max(12px,env(safe-area-inset-left));top:calc(30% + 42px);z-index:1;opacity:1!important;color:#f4db9f;font-size:11px;pointer-events:none;padding:6px 8px}#npcTalk[hidden],#npcKey[hidden]{display:none}@media(max-height:450px){#npcTalk{width:min(510px,70vw);padding:8px 12px;bottom:8px}#npcWords{font-size:13px;margin:5px 0;min-height:2em}#npcTalk header strong{font-size:15px}#npcTalk button{padding:7px 12px}}@media(orientation:portrait){#npcTalk{bottom:18%;width:90vw}}</style>')

  s=s.replace('<body>','<body><main id="gameStage">').replace('</body>','</main></body>')
  s=s.replace('<button id="full">全屏</button>','<button id="screenToggle" aria-label="手动横竖屏切换">横屏</button> <button id="full">全屏</button>')
  s=s.replace('<button id="modalFull" type="button">横屏全屏</button>','<button id="modalScreen" type="button" aria-label="手动横竖屏切换">横屏</button><button id="modalFull" type="button">全屏</button>')
  s=s.replace('横持手机 · 点击尝试全屏','横持手机 · 点击手动横屏')
  s=s.replace('</style>', '#gameStage{position:absolute;left:0;top:0;width:100%;height:100%;overflow:hidden;transform-origin:0 0;container-type:size;touch-action:none}#gameStage canvas{width:100%;height:100%}#rotateHint[hidden]{display:none!important}#gameStage.wide #rotateHint{display:none}@media(orientation:portrait){#gameStage.tall #rotateHint:not([hidden]){display:block}}@media(orientation:landscape){#rotateHint{display:none!important}}#gameStage.wide .top{gap:8px;padding:6px 12px}#gameStage.wide .name{font-size:17px}#gameStage.wide .mission{min-width:150px;max-width:270px}#gameStage.wide .bottom{padding:6px 12px 8px;gap:4px}#gameStage.wide .pad{grid-template-columns:repeat(3,44px)}#gameStage.wide .pad button{height:44px;min-height:44px}#gameStage.wide .info{display:block;max-width:28%}#gameStage.wide .actions{gap:4px}#gameStage.wide .jump{width:55px;height:55px}#gameStage.wide .panel{width:min(460px,94%);padding:12px 16px}#gameStage.wide .panel h1{font-size:24px;margin:6px}#gameStage.wide .panel p{font-size:12px;margin:6px 0 12px}#gameStage.wide .panel button{padding:9px 12px}#gameStage.wide #loreCard{width:min(610px,92%);max-height:86%;padding:8px 12px}#gameStage.wide #loreList{max-height:48cqh}#gameStage.wide .lore-layout{grid-template-columns:minmax(100px,1fr) minmax(0,2fr)}#gameStage.wide #npcTalk{width:min(510px,70%);bottom:8px}#gameStage[data-rotation="90"] .top,#gameStage[data-rotation="90"] .bottom{padding-left:14px;padding-right:14px}#gameStage[data-rotation="90"] #lorePeek,#gameStage[data-rotation="90"] #npcKey{left:14px}#screenToggle,#modalScreen{margin-left:2px;background:#43566b;color:#fff3d4}#screenToggle:disabled,#modalScreen:disabled{opacity:.45}#gameStage.tall .mission{max-width:50%;min-width:116px}#gameStage.tall .mission button{padding:7px 5px}#gameStage.tall .panel button{padding:9px 12px}#gameStage.tall #displayNote{max-width:50%}#gameStage.wide #displayNote{max-width:32%}</style>')

  s=s.replace('</main></body>','<button id="roomReturn" hidden>返回村中</button><div id="roomHint" hidden>别有洞天 · 暖灯小屋</div></main></body>')
  s=s.replace('</style>', '#roomReturn{position:absolute;top:25%;right:14px;z-index:1;background:#4e7769;color:#fff1ce;font-size:13px;padding:9px 12px}#roomHint{position:absolute;left:50%;top:18%;transform:translateX(-50%);font-size:13px;color:#ffe2a0;pointer-events:none;text-shadow:0 2px 4px #20242c}#roomReturn[hidden],#roomHint[hidden]{display:none}</style>')

  s=s.replace('</main></body>','<div id="wardCaption" hidden><strong>神荼 · 郁垒</strong><span>吾等镇守此门，邪祟退散！</span></div></main></body>')
  s=s.replace('</style>', '#wardCaption{position:absolute;left:50%;top:18%;transform:translateX(-50%);text-align:center;z-index:2;color:#ffdda0;text-shadow:0 2px 7px #332719,0 0 14px #af7938;pointer-events:none;width:80%}#wardCaption strong{display:block;font-size:21px;letter-spacing:.2em}#wardCaption span{display:block;font-size:14px;margin-top:4px}#wardCaption[hidden]{display:none}</style>')

  s=s.replace('<button id="pause">暂停</button>','<button id="joyMode" aria-label="切换跟手或固定移动轮盘">跟手</button> <button id="pause">暂停</button>')
  s=s.replace('</main></body>','<div id="floatPad" hidden aria-hidden="true"><i id="floatKnob"></i></div><section id="startupDisplay" hidden role="dialog" aria-label="选择游戏显示方式"><div class="startup-panel"><div class="startup-icon">↻</div><h2>横屏历险更舒适</h2><p>请选择沉浸体验，或继续竖屏。</p><div><button id="startImmersive">开启沉浸体验</button><button id="startManual">手动横屏</button></div><button id="startPortrait">继续竖屏</button></div></section></main></body>')
  s=s.replace('</style>', '#gameStage[data-joystick="floating"] .pad{opacity:0;pointer-events:none}#gameStage[data-joystick="floating"] .pad button{pointer-events:none}#floatPad{position:absolute;width:112px;height:112px;border-radius:50%;border:2px solid #f9db9e8a;background:#16253d67;transform:translate(-50%,-50%);pointer-events:none;z-index:2;box-shadow:0 4px 20px #101a3066}#floatKnob{position:absolute;left:50%;top:50%;width:44px;height:44px;border-radius:50%;background:#f1ce88d9;border:2px solid #fff0c7a0;transform:translate(-50%,-50%)}#floatPad[hidden],#startupDisplay[hidden]{display:none}#startupDisplay{position:absolute;inset:0;z-index:12;background:linear-gradient(145deg,#263c52,#3e354a 64%,#66533f);display:grid;place-items:center;padding:20px;text-align:center}.startup-panel{width:min(100%,400px);border-radius:24px;background:#f5eddf;color:#354759;padding:30px 16px;box-shadow:0 12px 40px #151c364d}.startup-icon{font-size:42px}.startup-panel h2{font-size:24px;letter-spacing:.06em;margin:10px 0 18px}.startup-panel p{font-size:14px;margin:0 0 17px}.startup-panel button{background:#fffaf0;color:#354759;border:1px solid #bdb3a644;font-weight:700;padding:11px 14px;margin:4px;border-radius:16px;box-shadow:0 3px 10px #343d4720}#startImmersive{background:#e9c37c;color:#342934}#joyMode{font-size:11px;padding:7px 6px}</style>')

  s=s.replace('</main></body>','<section id="settingsMenu" class="uxOverlay" role="dialog" aria-modal="true" aria-label="历险菜单" hidden><div class="uxPanel"><header><h2>历险菜单</h2><button id="menuClose">继续历险</button></header><div id="settingsScroll" class="uxScroll"><div class="uxRow"><span>文化见闻</span><span id="menuLore"></span></div><div class="uxRow"><span>游戏声音<small id="soundStatus" role="status" style="display:block;font-size:11px;color:#e5c78e;margin-top:4px">尚未启动</small></span><div style="display:flex;gap:5px;flex-wrap:wrap;justify-content:flex-end"><button id="soundMode">开启声音</button><button id="soundPreview">试听声音</button></div></div><div class="uxRow"><label for="masterVolume">总音量</label><input id="masterVolume" type="range" min="0" max="100" value="100"><small id="volumeValue">100%</small></div><div class="uxRow"><span>人物语音 / 旁白</span><button id="voiceMode" aria-pressed="true">语音 · 开</button></div><div class="uxRow"><span>章节提示</span><button id="chapterPrompts" aria-pressed="false">轻量 · 自动</button></div><div class="uxRow"><span>移动轮盘</span><span id="menuJoy"></span></div><div class="uxRow"><span>显示方向</span><span id="menuRotate"></span></div><div class="uxRow"><span>沉浸全屏</span><span id="menuFull"></span></div><div class="uxRow"><span>暂歇片刻</span><span id="menuPause"></span></div><button id="advancedToggle" aria-expanded="false">高级设置 · 展开</button><div id="advancedSettings" hidden><div class="uxRow"><span>运行状态</span><span id="menuStats"></span></div><p class="uxNote">总音量控制场景音乐、环境、拟音及人物语音。中文合成语音来源：Chaowen / Piper；Hi-Fi TTS reader 92（Cori Samuel，CC BY 4.0）；本作调音。</p><div class="uxRow"><span>重置本次旅程</span><span id="menuReset"></span></div></div></div></div></section><section id="restartDialog" class="uxOverlay" role="alertdialog" aria-modal="true" aria-labelledby="restartTitle" hidden><div class="uxPanel uxConfirm"><h2 id="restartTitle">重新踏上旅程？</h2><p>本次旅程的进化、灵物、信物与已发现见闻将被重置。</p><div><button id="resetCancel">继续历险</button><button id="resetConfirm">确认重开</button></div></div></section></main></body>')
  s=s.replace('<button id="viewReset" aria-label="恢复默认视角">视角</button>','<button id="viewReset" aria-label="恢复默认视角">视角复位</button> <button id="menuOpen" aria-expanded="false">菜单</button>')
  s=s.replace('</style>', '.top .brand,.top .name,.top #memoryCount{display:none}.top #chapter{font-size:clamp(12px,2.8cqw,18px);font-weight:700;margin:0 0 5px}.mission button{min-height:34px}#menuOpen{background:#4a5868;color:#ffe8b9}#gameStage .info{max-width:26%;font-size:11px;opacity:.85}#gameStage .info #hint{font-size:11px;line-height:1.45}#interact:disabled{visibility:hidden}#gameStage .actions{gap:9px}.awakening #menuOpen{visibility:hidden}.uxOverlay{position:absolute;inset:0;display:grid;place-items:center;background:#101a2aa8;z-index:10;padding:10px;touch-action:none}.uxOverlay[hidden],#advancedSettings[hidden]{display:none!important}.uxPanel{display:flex;flex-direction:column;width:min(440px,94%);max-height:94%;min-height:0;border-radius:17px;padding:12px 16px;background:#242e40f8;color:#f8e7c8;border:1px solid #d8b57970;box-shadow:0 12px 42px #111927aa}.uxPanel header{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-bottom:8px;border-bottom:1px solid #b9a57845;flex:none}.uxPanel h2{margin:0;font-size:20px}.uxScroll{min-height:0;overflow:auto;overscroll-behavior:contain;touch-action:pan-y;padding:2px 4px 5px}.uxRow{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 0;border-bottom:1px solid #b9a57822;font-size:13px;min-height:44px}.uxRow button{min-width:86px;min-height:34px;padding:7px 10px;touch-action:pan-y}.uxRow #lorePeek,.uxRow #stats{position:static!important;max-width:none;opacity:1;transform:none;margin:0}.uxRow #lorePeek[hidden]{display:none}.uxRow #menuLore:empty:after,.uxRow #menuLore:has(#lorePeek[hidden]):after{content:"尚未发现";color:#bdbaac;font-size:12px}#masterVolume{width:42%;accent-color:#dfbd7d;touch-action:none}#volumeValue{min-width:36px;text-align:right}#advancedToggle{width:100%;margin-top:9px;min-height:36px;text-align:left;color:#e5c78e;touch-action:pan-y}.uxNote{font-size:11px;color:#c3bcaa;line-height:1.5;margin:8px 0}.uxConfirm{padding:22px;text-align:center;gap:12px}.uxConfirm p{margin:0;line-height:1.7;color:#dcd1be;font-size:14px}.uxConfirm>div{display:flex;gap:12px;justify-content:center}.uxConfirm button{min-height:42px}#reset,#resetConfirm{color:#ffe1d2;background:#674448;border-color:#d6a29788}#resetCancel,#menuClose{background:#527669;color:#fff5df}.uxOverlay button:focus-visible{outline:2px solid #f2d795;outline-offset:2px}#gameStage[data-rotation="90"] .uxScroll,#gameStage[data-rotation="90"] .uxScroll button{touch-action:none}#gameStage.wide .uxPanel{max-height:95%;width:min(470px,90%)}#gameStage.tall .uxPanel{width:min(420px,95%)}#gameStage.tall #viewReset{font-size:11px;padding:7px 5px}#gameStage.tall #menuOpen{font-size:11px;padding:7px 8px}</style>')

  s=s.replace('</main></body>','<div id="speechCaption" role="status" aria-live="polite" hidden></div><div id="interactionCue" hidden aria-hidden="true"><span></span><i></i></div></main></body>')
  s=s.replace('</style>', '#speechCaption{position:absolute;left:50%;top:65%;transform:translateX(-50%);max-width:78%;width:max-content;padding:7px 12px;color:#f7e3b8;background:#202c40d9;border:1px solid #e6cc9760;border-radius:9px;z-index:3;font-size:clamp(12px,2.4cqw,17px);text-align:center;pointer-events:none;line-height:1.45}#speechCaption[hidden]{display:none}#interactionCue{position:absolute;left:50%;top:31%;transform:translateX(-50%);max-width:76%;min-width:100px;width:max-content;padding:5px 10px 7px;border:1px solid #e4cd9270;border-radius:10px;color:#f7e5ba;background:#253846de;pointer-events:none;font-size:clamp(11px,2.2cqw,14px);text-align:center;z-index:1;overflow:hidden}#interactionCue[hidden]{display:none}#interactionCue i{position:absolute;bottom:0;left:0;height:2px;background:#b4d8b6;transition:width .1s linear}#interactionCue.ready{border-color:#e8ce93b0}#interact.feelReady{outline:2px solid #eed09299;outline-offset:2px;box-shadow:0 0 12px #e6c58155}#interact.feelReady:active{transform:scale(.96)}#gameStage:has(#wardCaption:not([hidden])) #toast{visibility:hidden}#gameStage:has(#wardCaption:not([hidden])):has(#speechCaption:not([hidden])) #wardCaption span{visibility:hidden}</style>')

 p.write_text(s,encoding='utf-8')
report={'source_base':'fc79067358ab404c366dc7dfeafba110fb2f44ab','derived_game':new,'runtime_assets':lock,'pages':{p:hashlib.sha256((docs/p).read_bytes()).hexdigest() for p in ['index.html','sw.js','manifest.json']}}
(root/'evidence'/'world3-build.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
