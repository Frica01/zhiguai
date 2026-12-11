import pathlib,hashlib,json,shutil
out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
source=pathlib.Path('_accepted/M.html')
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
s=source.read_text();assert sha(s)=='b4e7a6462e2c97beea4d588279259fde42e9b3a3b513b87a86bdd7bf3c832ef7'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch("let extinguished=false,seen=false,vanished=false,nearShrine=false,fade=0;",'''let extinguished=false,seen=false,vanished=false,nearShrine=false,fade=0;
 const shrineFlames=scene.meshes.filter(m=>m.name==='visitor candle flame'),flameRest=shrineFlames.map(m=>m.scaling.clone());
 const shrineReceivers=scene.meshes.filter(m=>/^(visitor shrine |visitor incense |visitor unlit incense|visitor candle$|visitor paper ingot |visitor couplet )/.test(m.name));
 if(shrineFlames.length!==2||shrineReceivers.length<8)throw Error('shrine geometry contract');
 const shrineGlow=new B.PointLight('shrine local candle response',S.add(V(0,.9,-.32)),scene);
 shrineGlow.diffuse=C('#ffc18a');shrineGlow.specular=C('#805438');shrineGlow.range=4.2;shrineGlow.includedOnlyMeshes=shrineReceivers;
 let shrineWanted=true,shrineLevel=1,shrineNear=false;
 function updateShrine(dt,t,ds){const target=ds<=2.5?0:ds>=5.5?1:(ds-2.5)/3;shrineNear=ds<5.5;
 shrineLevel+=clamp(target-shrineLevel,-dt*1.8,dt*.85);
 const envelope=shrineWanted&&ds<12?clamp((12-ds)/3,0,1):0;
 shrineGlow.intensity=.85*shrineLevel*envelope;shrineGlow.setEnabled(shrineGlow.intensity>.0001);
 shrineFlames.forEach((m,i)=>{const f=shrineWanted?shrineLevel:1;m.scaling.copyFrom(flameRest[i].scale(.18+.82*f));m.setEnabled(!shrineWanted||f>.015);});
 }
 function shrineInfo(){return {wanted:shrineWanted,level:shrineLevel,near:shrineNear,light:shrineGlow.intensity,enabled:shrineGlow.isEnabled(),receiverNames:shrineReceivers.map(m=>m.name),flames:shrineFlames.map(m=>({enabled:m.isEnabled(),scale:m.scaling.asArray()}))};}
 function shrineReset(){shrineWanted=true;shrineLevel=1;shrineNear=false;shrineGlow.intensity=0;shrineGlow.setEnabled(false);shrineFlames.forEach((m,i)=>{m.scaling.copyFrom(flameRest[i]);m.setEnabled(true);});}
 ''')
patch('if(dl<7)extinguished=true;if(ds<5)nearShrine=true;', 'if(dl<7)extinguished=true;if(ds<5)nearShrine=true;updateShrine(dt,t,ds);')
patch('function reset(){extinguished=seen=vanished=nearShrine=false;', 'function reset(){shrineReset();extinguished=seen=vanished=nearShrine=false;')
patch('reset();return {step,reset,inspect};\n})();\nlet yaw=', '''reset();return {step,reset,inspect,shrineInfo,shrineTest:v=>{shrineWanted=!!v;updateShrine(0,elapsed,Math.hypot(x-S.x,z-S.z));}};
})();
let yaw=''')
patch('visitors:()=>visitors.inspect(),ambience:', 'visitors:()=>visitors.inspect(),shrineResponse:()=>visitors.shrineInfo(),shrineTest:v=>visitors.shrineTest(v),ambience:')
patch('V0.13 · 尸行有形 · 衣袍动态实验','V0.16 · 荒山有异 · 古龛应魄')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(source.read_text())
shutil.copyfile(source,out/'M.html');(out/'Q.html').write_text(s)
(out/'shrine-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'scope':'two existing shrine flames and local restricted warm point light; reversible','new_geometry':0},indent=2))
