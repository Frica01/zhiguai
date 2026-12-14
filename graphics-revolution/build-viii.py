from pathlib import Path
import sys,hashlib,re,json,subprocess
src=Path(sys.argv[1]).read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src)=='18782cfebe848765b89b00557c29dc521dc234385c10b2ff7334c85ea77b12d7'
s=src.decode();orig=s
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep('虚实相生 · Three.js R180','万籁有灵 · Three.js R180')
rep('华夏志怪 · 虚实相生</h1>','华夏志怪 · 万籁有灵</h1>')
rep('GRAPHICS REVOLUTION VII<br>铜炉 · 古物 · 义庄','GRAPHICS REVOLUTION VIII<br>香烟 · 风声 · 灯影')
rep("system-ui,'Microsoft YaHei',sans-serif","'Noto Sans CJK SC','Microsoft YaHei','PingFang SC',system-ui,sans-serif")
rep('</style></head>', '''#quick{position:absolute;top:max(12px,env(safe-area-inset-top));right:max(12px,env(safe-area-inset-right));z-index:3;display:flex;gap:5px;flex-wrap:wrap;justify-content:flex-end;max-width:68vw}#quick button{min-height:32px;background:#121920c9}#quick[hidden],#panel[hidden]{display:none}#hud{right:auto;max-width:45vw}#heading{max-width:100%;background:#11192085}#tag{display:none}body.immersive #stats,body.immersive #status{display:none}body.immersive #heading{padding:4px 8px}body.immersive h1{font-size:13px;margin:0;letter-spacing:.05em}body.immersive #controls .nav{margin-left:auto;opacity:.78}#panel{max-width:min(630px,70vw)}@media(max-width:700px),(max-height:460px){#quick button{min-height:30px;font-size:11px}#quick{max-width:72vw}body.immersive h1{font-size:11px}body.immersive #heading{max-width:24vw}#panel{max-height:50dvh;overflow:auto}}
</style></head>''')
rep('<div id="controls" hidden><div id="panel">','''<div id="quick" hidden><button data-quick-view="0">门前</button><button data-quick-view="1">堂内</button><button data-quick-view="2">半开棺</button><button data-quick-view="3">祭坛</button><button id="audioToggle" aria-pressed="false">声音 关</button><button id="motionToggle" aria-pressed="true">生灵 开</button><button id="panelToggle" aria-expanded="false">调试</button></div><div id="controls" hidden><div id="panel" hidden>''')
rep('<body><canvas','<body class="immersive"><canvas')
rep('const batches={},objects=[];','const batches={},objects=[],lanternRanges=[];')
rep("function lantern(x,y,z,r,red=false){const id=","function lantern(x,y,z,r,red=false){const before=Object.fromEntries(Object.entries(batches).map(([k,b])=>[k,b.p.length/3]));const id=")
rep("box('red',x,y-r*.93,z,.04,r*.48,.04,.004);}","box('red',x,y-r*.93,z,.04,r*.48,.04,.004);lanternRanges.push({pivot:[x,y+r*.70,z],center:[x,y,z],ranges:Object.entries(batches).map(([k,b])=>({key:k,start:before[k]||0,end:b.p.length/3})).filter(q=>q.end>q.start)});}")
rep('lighting:{hemi:.62','lanternRanges,lighting:{hemi:.62')
rep(' for(let b of H.batches){let cfg=',' const meshByKey=new Map();for(let b of H.batches){let cfg=')
rep('q.updateMatrix();scene.add(q);}','q.updateMatrix();scene.add(q);meshByKey.set(b.mat+"|"+(b.cast?"1":"0"),q);}')
rep('const reduced=matchMedia', '''let immersion=true,lastMoving=false,immersionState={enabled:false,smoke:0,angles:[]};
 const smokeCanvas=document.createElement('canvas');smokeCanvas.width=smokeCanvas.height=64;
 const sc=smokeCanvas.getContext('2d'),sg=sc.createRadialGradient(32,32,2,32,32,31);
 sg.addColorStop(0,'rgba(205,210,216,0.72)');sg.addColorStop(.42,'rgba(200,205,214,0.32)');sg.addColorStop(1,'rgba(195,200,210,0)');sc.fillStyle=sg;sc.fillRect(0,0,64,64);
 const smokeTex=new T.CanvasTexture(smokeCanvas);smokeTex.colorSpace=T.SRGBColorSpace;
 const smokeGeo=new T.BufferGeometry(),smokeN=12,smokePos=new Float32Array(smokeN*3);
 smokeGeo.setAttribute('position',new T.BufferAttribute(smokePos,3).setUsage(T.DynamicDrawUsage));
 const smoke=new T.Points(smokeGeo,new T.PointsMaterial({map:smokeTex,color:'#b9c1c7',size:.19,transparent:true,opacity:.23,depthWrite:false,sizeAttenuation:true}));smoke.frustumCulled=false;smoke.visible=false;scene.add(smoke);
 const moving=H.lanternRanges.map((q,i)=>({...q,i,parts:q.ranges.map(a=>{const m=meshByKey.get(a.key),g=m.geometry;g.boundingSphere.radius+=.12;return {...a,g,positions:g.attributes.position.array.slice(a.start*3,a.end*3),normals:g.attributes.normal.array.slice(a.start*3,a.end*3)};})}));
 function sway(t){const enabled=immersion&&advanced&&!reduced.matches;smoke.visible=enabled;const angles=[];
  if(enabled||lastMoving){const dirty=new Set();for(const q of moving){const a=enabled?(.017*Math.sin(t*1.17+q.i*.67)+.008*Math.sin(t*2.08+q.i*.41)):0,c=Math.cos(a),s=Math.sin(a);angles.push(a);
   for(const part of q.parts){const p=part.g.attributes.position,n=part.g.attributes.normal;for(let j=part.start;j<part.end;j++){const k=(j-part.start)*3,x=part.positions[k]-q.pivot[0],y=part.positions[k+1]-q.pivot[1],z=part.positions[k+2],nx=part.normals[k],ny=part.normals[k+1];p.setXYZ(j,q.pivot[0]+x*c-y*s,q.pivot[1]+x*s+y*c,z);n.setXYZ(j,nx*c-ny*s,nx*s+ny*c,part.normals[k+2]);}dirty.add(part.g);}
   if(q.i===0||q.i===4){const l=lanterns[q.i===0?0:1],dy=q.center[1]-q.pivot[1];l.position.set(q.center[0]-dy*s,q.pivot[1]+dy*c,q.center[2]);}
  }for(const g of dirty){g.attributes.position.needsUpdate=true;g.attributes.normal.needsUpdate=true;}}
  if(enabled){for(let i=0;i<smokeN;i++){const f=((t*.19+i/smokeN)%1+1)%1,side=i%3-1;smokePos[i*3]=side*.075+.105*f*Math.sin(f*5+t*.43+side);smokePos[i*3+1]=1.80+f*.88;smokePos[i*3+2]=1.99+.09*f*Math.sin(t*.37+f*6+i*.4);}smokeGeo.attributes.position.needsUpdate=true;}
  lastMoving=enabled;immersionState={enabled,smoke:enabled?smokeN:0,angles:enabled?angles:Array(moving.length).fill(0),smokePositions:enabled?Array.from(smokePos):[]};}
 const reduced=matchMedia''')
# original two white lanterns occur in groups of four; all body/rib/tassel vertices share same rigid transform.
rep('render(t=lightTime){candle(t);r.render(scene,cam);},living','render(t=lightTime){candle(t);sway(t);r.render(scene,cam);},immersion(on){immersion=on;sway(lightTime);},immersionInfo(){return immersionState;},living')
rep("lightingInfo(){return {version:","lightingInfo(){return {immersion:immersionState,version:")
# source geometry unchanged, no new triangles; one points draw. Original static shadow map retained for subtle swaying.
rep("note:'RAF wall-clock intervals, not GPU-only time; display refresh may cap FPS; no gameplay or audio in this micro scene.'","note:'RAF wall-clock intervals; procedural spatial audio, static lantern shadow approximation; micro scene, not full game.',audio:audio.info()")
rep("view();R.render((now-startTime)/1000);","view();R.render((now-startTime)/1000);audio.update(p,yaw,pitch);")
rep("$('#controls').hidden=false;window.addEventListener","$('#controls').hidden=false;$('#quick').hidden=false;window.addEventListener")
rep("let living=true,materialVI=true;","""const audio=(()=>{let ctx,master,nodes=[],wanted=false,err=null;const set=(v,x,t)=>v.setTargetAtTime(x,t,.08);
 function create(){ctx=new (window.AudioContext||window.webkitAudioContext)();master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);let seed=0x28fa3d21;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296*2-1;};
 for(const [pos,freq,amp] of [[[0,2,-3.15],260,.19],[[0,1.8,2],620,.035]]){const b=ctx.createBuffer(1,ctx.sampleRate*5,ctx.sampleRate),d=b.getChannelData(0);let low=0;for(let i=0;i<d.length;i++){low=.975*low+.025*rnd();d[i]=low*4*(.72+.28*Math.cos(2*Math.PI*i/d.length));}const fade=Math.floor(ctx.sampleRate*.03);for(let i=0;i<fade;i++){d[i]*=i/fade;d[d.length-1-i]*=i/fade;}const source=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain(),pan=ctx.createPanner();source.buffer=b;source.loop=true;filter.type='lowpass';filter.frequency.value=freq;gain.gain.value=amp;pan.panningModel='HRTF';pan.distanceModel='inverse';pan.refDistance=1;pan.maxDistance=25;pan.rolloffFactor=.85;pan.positionX.value=pos[0];pan.positionY.value=pos[1];pan.positionZ.value=pos[2];source.connect(filter).connect(gain).connect(pan).connect(master);source.start();nodes.push({source,pan});}}
 async function sync(){if(!ctx)return;if(wanted&&!document.hidden){await ctx.resume();set(master.gain,.55,ctx.currentTime);}else{master.gain.setValueAtTime(0,ctx.currentTime);await ctx.suspend();}}
 async function toggle(){try{if(!ctx)create();wanted=!wanted;await sync();}catch(e){err=String(e);wanted=false;}return wanted;}
 function update(p,yaw,pitch){if(!ctx||ctx.state!=='running')return;const l=ctx.listener,t=ctx.currentTime,c=Math.cos(pitch);l.positionX.value=p[0];l.positionY.value=p[1];l.positionZ.value=p[2];l.forwardX.value=Math.sin(yaw)*c;l.forwardY.value=Math.sin(pitch);l.forwardZ.value=Math.cos(yaw)*c;l.upX.value=-Math.sin(yaw)*Math.sin(pitch);l.upY.value=c;l.upZ.value=-Math.cos(yaw)*Math.sin(pitch);}
 document.addEventListener('visibilitychange',()=>sync().catch(e=>err=String(e)));window.addEventListener('pagehide',()=>{if(ctx){master.gain.value=0;ctx.suspend().catch(()=>{});}});window.addEventListener('pageshow',()=>sync().catch(e=>err=String(e)));
 return {toggle,update,info:()=>({wanted,state:ctx?.state??'uninitialized',sources:nodes.length,master:master?.gain.value??0,listener:ctx?[ctx.listener.positionX.value,ctx.listener.positionY.value,ctx.listener.positionZ.value]:null,error:err,kind:'original procedural wind, Web Audio HRTF'})};})();
let motion=true;$('#audioToggle').onclick=async()=>{const on=await audio.toggle();$('#audioToggle').textContent='声音 '+(on?'开':'关');$('#audioToggle').setAttribute('aria-pressed',String(on));};
$('#motionToggle').onclick=()=>{if(!R||measure)return;motion=!motion;R.immersion(motion);$('#motionToggle').textContent='生灵 '+(motion?'开':'关');$('#motionToggle').setAttribute('aria-pressed',String(motion));};
$('#panelToggle').onclick=()=>{const open=$('#panel').hidden;$('#panel').hidden=!open;document.body.classList.toggle('immersive',!open);$('#panelToggle').setAttribute('aria-expanded',String(open));};
$('#quick').addEventListener('click',e=>{if(e.target.dataset.quickView!=null&&R&&!measure)setView(+e.target.dataset.quickView);});
let living=true,materialVI=true;""")
rep('view();R.render();}},benchmark','view();R.render();audio.update(p,yaw,pitch);}},benchmark')
rep('view();R.render(t);return R.lightingInfo();','view();R.render(t);audio.update(p,yaw,pitch);return R.lightingInfo();')
out=Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(s.encode())
a,b=[re.findall(r'<script>(.*?)</script>',q,re.S) for q in (orig,s)]
assert len(a)==len(b)==6 and a[1]==b[1] and a[5]==b[5]
for i,x in enumerate(b):
 p=out.parent/f'.check-{i}.js';p.write_text(x);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
def mesh(js):
 p=out.parent/'.mesh.cjs';p.write_text('global.window=global;'+js+'\nconsole.log(JSON.stringify(Hall));');v=json.loads(subprocess.check_output(['node',str(p)]));p.unlink();return v
old,new=mesh(a[2]),mesh(b[2]);assert new['triangles']==old['triangles']==29488
assert old['batches']==new['batches'] and old['portraitURI']==new['portraitURI'] and old['plaqueURI']==new['plaqueURI']
assert len(new['lanternRanges'])==8 and all(q['ranges'] for q in new['lanternRanges'])
seen=set()
for q in new['lanternRanges']:
 for a in q['ranges']:
  for i in range(a['start'],a['end']):
   k=(a['key'],i);assert k not in seen;seen.add(k)
report={'base_sha256':sha(src),'sha256':sha(out.read_bytes()),'bytes':out.stat().st_size,'triangles':new['triangles'],'unchanged_batches':len(new['batches']),'lanterns':8,'lantern_vertices':len(seen),'portrait_unchanged':True,'smoke_points':12,'audio':'procedural HRTF, not field recording','shadow':'subtle sway uses original static shadow approximation'}
assert report['bytes']<1430000
(out.parent/'build-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
