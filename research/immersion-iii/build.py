import pathlib,hashlib,json,re,sys,base64
track=sys.argv[1];E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
B=pathlib.Path('_base');raw=(B/'G.html').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='8db4334e233d4cd41f5033279b9fdabe681b0bf22a7a26c961814293af103ffd'
s=raw.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:130],s.count(a))
 s=s.replace(a,b,1)
def css(v):rep('</style>',v+'\n</style>')
if track in ('coffin','all'):
 css('#mobile-stage.rest-cinematic #hud,#mobile-stage.rest-cinematic #stick,#mobile-stage.rest-cinematic #hint,#mobile-stage.rest-cinematic #hall-inspect,#mobile-stage.rest-cinematic #road-story,#mobile-stage.rest-cinematic #hall-clue{visibility:hidden}#coffin-cinema{position:absolute;z-index:4;inset:0;pointer-events:auto;touch-action:none;background:linear-gradient(0deg,#080d13aa,transparent 20%,transparent 80%,#080d13aa);display:grid;place-items:end center;padding:22px;color:#d6c6a7;letter-spacing:.14em}')
 rep('<div id="coffin-dream" hidden','<div id="coffin-cinema" hidden role="status"></div><div id="coffin-dream" hidden')
 start=s.index('function wakeRest(){');end=s.index("document.getElementById('coffin-wake').onclick=wakeRest;",start)+len("document.getElementById('coffin-wake').onclick=wakeRest;")
 s=s[:start]+r'''const cinema=document.getElementById('coffin-cinema');let restAnim=null,restPhase='idle',restProgress=0;const restArmBase=arms.map(a=>({p:a.position.clone(),r:a.rotation.clone()}));
 function restHands(power,alt=0){rig.setEnabled(power>0);for(let i=0;i<arms.length;i++){const a=arms[i],b=restArmBase[i],p=power*(.87+.13*Math.sin(alt+i*2));a.position.copyFrom(b.p);a.position.y+=.13*p;a.position.z+=.18*p;a.rotation.copyFrom(b.r);a.rotation.x=-.25*p;a.rotation.z=(i?1:-1)*.12*p;}}
 function restRestore(){restAnim=null;restPhase='idle';restProgress=0;cinema.hidden=true;dream.hidden=true;document.getElementById('mobile-stage').classList.remove('rest-cinematic');for(let i=0;i<arms.length;i++){arms[i].position.copyFrom(restArmBase[i].p);arms[i].rotation.copyFrom(restArmBase[i].r);}resting=false;perspective.set(restMode==='third');releaseInputs();tick(0);syncNightScore(true);}
 function restView(){return {p:cam.position.clone(),r:cam.rotation.clone()}}
 function restLerp(a,b,t){const u=t*t*(3-2*t),d=Math.atan2(Math.sin(b.r.y-a.r.y),Math.cos(b.r.y-a.r.y));cam.position.copyFrom(B.Vector3.Lerp(a.p,b.p,u));cam.rotation.set(a.r.x+(b.r.x-a.r.x)*u,a.r.y+d*u,a.r.z+(b.r.z-a.r.z)*u);}
 function restRoute(q){const slot=V(q.x-.23,q.y+.24,q.z-.55),outside=V(restBefore.x,height(restBefore.x,restBefore.z)+1.66,restBefore.z);const angle=Math.atan2(q.x-restBefore.x,q.z-restBefore.z);
 return [{p:outside,r:V(restBefore.pitch,restBefore.yaw,0)},{p:V(outside.x,Math.max(outside.y,q.y+1.05),outside.z),r:V(.52,angle,0)},{p:V(q.x-.23,q.y+.91,q.z-.55),r:V(.72,0,0)},{p:slot,r:V(-1.25,0,0)}];}
 function restStep(dt){if(!restAnim)return;const a=restAnim;a.t=Math.min(a.d,a.t+dt);if(a.d-a.t<=1e-9)a.t=a.d;const u=a.t/a.d,seg=Math.min(2,Math.floor(u*3)),local=Math.min(1,u*3-seg);restProgress=u;restLerp(a.route[seg],a.route[seg+1],local);restHands(a.exit?Math.sin(Math.PI*u)*.95:Math.sin(Math.PI*u)*.95,u*8);
 if(u>=1){restAnim=null;restHands(0);if(a.exit){restRestore();return;}restPhase='asleep';cinema.hidden=true;dream.hidden=false;}}
 function wakeRest(immediate=false){if(!resting)return;if(immediate===true){restRestore();return;}if(restPhase!=='asleep')return;const q=mortuary.restBed(),route=restRoute(q).reverse();route[0]=restView();restPhase='climb-out';restProgress=0;dream.hidden=true;cinema.hidden=false;cinema.textContent='撑棺 · 起身';restAnim={route,t:0,d:matchMedia('(prefers-reduced-motion: reduce)').matches?.45:2.25,exit:true};releaseInputs();}
 restButton.onclick=()=>{if(!running||paused||resting||!restNear())return;const q=mortuary.restBed(),start=restView();restBefore={x,z,yaw,pitch,steps};restMode=perspective.inspect().mode;resting=true;restCount++;paperSet.stopVoice();suona?.stop();graveSync();releaseInputs();perspective.set(false);rig.setEnabled(false);const route=restRoute(q);route[0]=start;restPhase='climb-in';restProgress=0;restAnim={route,t:0,d:matchMedia('(prefers-reduced-motion: reduce)').matches?.45:2.4,exit:false};dream.hidden=true;cinema.hidden=false;cinema.textContent='扶棺 · 入眠';document.getElementById('mobile-stage').classList.add('rest-cinematic');restSync();syncNightScore(true);};
 document.getElementById('coffin-wake').onclick=()=>wakeRest();
 '''+s[end:]
 rep('function tick(dt){if(!running||paused||resting)return;', 'function tick(dt){if(!running||paused)return;if(resting){restStep(dt);return;}')
 rep('function setPause(v){if(resting)wakeRest();','function setPause(v){if(resting){if(!document.hidden)return;wakeRest(true);}')
 rep('if(!running||paused||!fixedStick)return;','if(!running||paused||resting||!fixedStick)return;')
 rep('if(!running||paused)return;const p=point(e.clientX,e.clientY);','if(!running||paused||resting)return;const p=point(e.clientX,e.clientY);')
 rep("if(k==='escape'&&running){setPause(!paused);return}if(!running||paused)return;","if(resting)return;if(k==='escape'&&running){setPause(!paused);return}if(!running||paused)return;")
 rep("coffinRest:()=>({resting,count:","coffinRest:()=>({resting,phase:restPhase,progress:restProgress,hands:rig.isEnabled(),count:")
if track in ('mobile','all'):
 # Keep current rotation and pointer ownership. Smaller activation zone, independent of joystick visual.
 rep("p[0]<stageW*.42&&p[1]>58","p[0]<Math.min(stageW*.30,220)&&p[1]>Math.max(58,stageH*.50)&&moveId===null&&!lookPoints.size")
 css('#mobile-stage #stick{width:88px;height:88px}#mobile-stage #knob{width:34px;height:34px}#mobile-stage #menu section{width:min(420px,100%);max-width:420px;max-height:calc(100% - 8px);display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:14px;background:#14202af2;border:1px solid #69766a55;border-radius:12px;overscroll-behavior:contain;touch-action:pan-y}#mobile-stage #menu h2,#menu #resume,#menu #advanced-toggle,#menu #advanced-settings,#menu #offline-status{grid-column:1/-1;margin:0}#menu #advanced-settings{display:grid;grid-template-columns:1fr 1fr;gap:8px}#menu button{min-height:44px;padding:8px 10px}#menu #resume{background:#b29a6d;color:#191b1b}#menu #advanced-settings[hidden]{display:none!important}#menu #restart{grid-column:1/-1}')
 rep('<div id="hud"><button id="perspective">第一人称</button><button id="direction" hidden>横屏</button><button id="reset-view">复位</button><button id="full">全屏</button><button id="pause">暂停</button></div>','<div id="hud"><button id="reset-view">视角复位</button><button id="pause" aria-expanded="false">菜单</button></div>')
 rep('<button id="resume">继续</button><button id="steady">稳镜：关</button><button id="stick-mode">摇杆：跟手</button><button id="quality">画质：高清优先</button><small id="offline-status" role="status" style="width:100%;font-size:12px"></small><button id="sound">声音：开</button><button id="music-level">音乐：高</button><button id="restart">回到起点</button>','<button id="resume">继续夜行</button><button id="perspective">第一人称</button><button id="direction" hidden>横屏</button><button id="full">全屏</button><button id="sound">声音：开</button><button id="music-level">音乐：高</button><button id="advanced-toggle" aria-expanded="false">进阶设置 ▾</button><div id="advanced-settings" hidden><button id="steady">稳镜：关</button><button id="stick-mode">摇杆：跟手</button><button id="quality">画质：高清优先</button><small id="offline-status" role="status" style="font-size:12px"></small><button id="restart">回到起点</button></div>')
 rep("menu.hidden=!v;graveSync();","menu.hidden=!v;pause.setAttribute('aria-expanded',String(v));if(!v){document.getElementById('advanced-settings').hidden=true;document.getElementById('advanced-toggle').setAttribute('aria-expanded','false');}graveSync();")
 rep("document.getElementById('perspective').onclick=()=>{if(!running||paused)return;perspective.toggle();tick(0)};","document.getElementById('perspective').onclick=()=>{if(!running)return;perspective.toggle();if(!paused)tick(0)};")
 rep("pause.onclick=()=>setPause(!paused);","pause.onclick=()=>setPause(!paused);document.getElementById('advanced-toggle').onclick=e=>{const a=document.getElementById('advanced-settings');a.hidden=!a.hidden;e.target.setAttribute('aria-expanded',String(!a.hidden));};menu.addEventListener('click',e=>{if(e.target===menu)setPause(false)});")
 rep("center=[clamp(p[0],half+4,stageW-half-4),clamp(p[1],half+4,stageH-half-4)];stick.style.left=(center[0]-half)+'px';stick.style.top=(center[1]-half)+'px';","center=p.slice();stick.style.left=(center[0]-half)+'px';stick.style.top=(center[1]-half)+'px';")
if track in ('loading','all'):
 css('#mobile-stage #loading{inset:0;z-index:12;display:grid;place-items:center;background:#0b141df5;padding:24px;top:0;left:0}#loading section{width:min(360px,90%);text-align:center}#loading h2{letter-spacing:.18em;font-weight:500;margin-bottom:18px}#load-progress{width:100%;height:9px;accent-color:#b29a6d}#load-text{font-size:13px;color:#d5cbb8}#load-retry{margin:10px auto}#loading[hidden]{display:none!important}')
 rep('<span id="loading">山雾渐起…</span>','<div id="loading" role="status"><section><small>華夏志怪 · 荒山夜路</small><h2>山雾渐起</h2><progress id="load-progress" max="7" value="0"></progress><p id="load-text">读取游戏资源 · 0 / 7</p><button id="load-retry" hidden onclick="location.reload()">重新加载</button></section></div>')
 rep("<script>(()=>{'use strict';const B=BABYLON","<script>(async()=>{'use strict';const loadEl=document.getElementById('loading'),loadBar=document.getElementById('load-progress'),loadText=document.getElementById('load-text');let loadReady=false;const loadHistory=[{n:0,label:'读取游戏资源',t:performance.now()}];async function stageLoad(n,label){loadBar.value=n;loadText.textContent=label+' · '+n+' / 7';loadHistory.push({n,label,t:performance.now()});await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}await stageLoad(1,'引擎已读取');const B=BABYLON")
 for a,n,label in [("const graveRecords=[],graveAtlas=",2,"山野地形已建立"),("const mortuary=(()=>{",3,"夜路景观已建立"),("let moon=ell('moon'",4,"义庄场景已建立"),("const paperSet=(()=>{",5,"角色与视角已建立"),("const roadStory=(()=>{",6,"纸扎生灵已建立")]:
  rep(a,"await stageLoad("+str(n)+",'"+label+"');"+a)
 rep("function begin(){running=true;","function begin(){if(!loadReady)return;running=true;")
 rep("window.qa={nightScore:scoreInfo,","window.qa={loading:()=>({ready:loadReady,history:loadHistory.slice(),value:loadBar.value,max:loadBar.max}),nightScore:scoreInfo,")
 rep("document.getElementById('loading').hidden=true;setupOffline();","await Promise.race([scene.whenReadyAsync(),new Promise((_,reject)=>setTimeout(()=>reject(Error('场景纹理准备超时')),45000))]);if(!perspective.inspect().l2.textureLoaded||!mortuary.inspect().altar.image.ready)throw Error('必要纹理未就绪');await stageLoad(7,'夜路已就绪');loadReady=true;loadEl.hidden=true;setupOffline();")
 assert s.endswith("})();\n</script></html>\n")
 s=s[:-len("})();\n</script></html>\n")]+'''})().catch(e=>{console.error(e);document.getElementById('loading').hidden=false;document.getElementById('load-text').textContent='加载失败：'+String(e.message||e);document.getElementById('load-retry').hidden=false;});
</script></html>'''
data=s.encode();assert data!=raw
scripts=lambda x:re.findall(rb'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',x,re.I)
assert len(scripts(data))==len(scripts(raw))==2 and scripts(data)[0]==scripts(raw)[0]
for var,h in [('scoreBytes','5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953'),('suonaBytes','3810c48e0526ec5079bcb569840f398194bee3955c464c40ad7cbee0ad79e7e9')]:
 get=lambda x:re.search(rb"const "+var.encode()+rb"='([^']+)'",x)[1]
 assert get(data)==get(raw) and sha(base64.b64decode(get(data)))==h
(E/'G.html').write_bytes(data);(E/'baseline.html').write_bytes(raw);(E/'syntax.js').write_bytes(scripts(data)[1])
sw=(B/'site/preview/night-road/sw.js').read_bytes();assert sha(sw)=='52ac2e3f37c2c02b67ba022b5e75f7b04e0017d280d1bf95cd888d1f268c6e91' and sw.count(sha(raw).encode())==1
new=sw.replace(sha(raw).encode(),sha(data).encode())
for root in ('live','site'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(data);(d/'sw.js').write_bytes(new)
(E/'build.json').write_text(json.dumps({'track':track,'base':sha(raw),'G':sha(data),'C':sha(data),'sw':sha(new),'triangles':171970,'engine_unchanged':True,'audio_unchanged':True},indent=2))
