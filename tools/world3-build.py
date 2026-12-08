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
a=g.index(' let drag=null; if(false)')
b=g.index(' function drawSoftware()',a) if ' function drawSoftware()' in g[a:] else g.index('function drawSoftware()',a)
g=g[:a]+(root/'world3/view-controls.js').read_text(encoding='utf-8')+'\n'+g[b:]
rep("let v=V(dx,0,-dz).normalize()", "let v=V(dx*Math.sin(cam.alpha)-dz*Math.cos(cam.alpha),0,-dx*Math.cos(cam.alpha)-dz*Math.sin(cam.alpha)).normalize()")
rep("function releaseMovement(){keys={};", "function releaseMovement(){clearView();keys={};")
rep("function setup(k){forest=null;", "function setup(k){clearView();forest=null;")
rep("function overlay(title,body,button,action){mode=", "function overlay(title,body,button,action){clearView();mode=")
rep("camera", "camera") if False else None
rep("inspect:()=>({forest:", "inspect:()=>({camera:{alpha:cam.alpha,beta:cam.beta,radius:cam.radius,pointers:viewTouches.size},heroStyle:'rounded-q',forest:")
# Keep a visible fullscreen affordance on the title/pause panel as well as the HUD.
rep("full.onclick=async()=>{", "const modalFull=document.getElementById('modalFull');full.onclick=async()=>{")
rep("document.addEventListener('fullscreenchange',()=>{syncViewport();releaseMovement();full.textContent=", "modalFull.onclick=()=>full.click();document.getElementById('rotateHint').onclick=()=>full.click();document.addEventListener('fullscreenchange',()=>{syncViewport();releaseMovement();displayNote.textContent='';full.textContent=")
rep("?'退出全屏':'全屏';if(!document.fullscreenElement)", "?'退出全屏':'全屏';modalFull.textContent=document.fullscreenElement?'退出全屏':'横屏全屏';if(!document.fullscreenElement)")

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
 if name=='sw.js':s=s.replace('a8455538d12d76fa-v3',digest[:16]+'-world3-comfort-v1')
 if name=='index.html':
  s=s.replace('<button id="pause">暂停</button>','<button id="pause">暂停</button><button id="viewReset" aria-label="恢复默认视角">视角</button>')
  s=s.replace('<div id="rotateHint" role="status">建议横持手机 · 体验完整画面</div>','<button id="rotateHint" aria-label="尝试横屏全屏">横持手机 · 点击尝试全屏</button>')
  s=s.replace('<button id="modalGo"></button>','<button id="modalGo"></button><button id="modalFull" type="button">横屏全屏</button>')
  s=s.replace('</style>', '#rotateHint{pointer-events:auto;cursor:pointer;white-space:normal;max-width:85%}#viewReset{padding:9px 7px}.mission button{margin-left:2px}#modalFull{margin-left:7px;background:#43566b;color:#fff3d4;padding:9px 13px}.top{padding-right:max(12px,env(safe-area-inset-right));padding-left:max(12px,env(safe-area-inset-left))}@media(max-height:450px){.mission button{padding:7px 7px}.mission{min-width:145px}}@media(orientation:portrait){.mission button{padding:7px 5px}}canvas:active{cursor:grabbing}</style>')

 p.write_text(s,encoding='utf-8')
report={'source_base':'fc79067358ab404c366dc7dfeafba110fb2f44ab','derived_game':new,'runtime_assets':lock,'pages':{p:hashlib.sha256((docs/p).read_bytes()).hexdigest() for p in ['index.html','sw.js','manifest.json']}}
(root/'evidence'/'world3-build.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
