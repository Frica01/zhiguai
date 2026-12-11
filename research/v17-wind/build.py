import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
source=pathlib.Path('_frozen/R.html')
s=source.read_text()
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(s)=='30c56203428fe23358d464ae8eb431e4b7c50fdc15ff5ec3f32d2e75a5118c7e'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch('let shrineWanted=true,shrineLevel=1,shrineNear=false;',"""const flameCenters=shrineFlames.map(m=>m.position.clone());
 let shrineWanted=true,shrineLevel=1,shrineNear=false,windPhase=0,windPulse=1;
 function shrineWind(t){return .6*Math.sin(t*2.7)+.28*Math.sin(t*5.1+.4)+.12*Math.sin(t*9.3);}
 """)
patch('shrineGlow.intensity=.85*shrineLevel*envelope;',"""windPhase=t;windPulse=1+.19*shrineWind(t)+.08*Math.sin(t*7.1+.9);
 shrineGlow.intensity=.85*shrineLevel*envelope*windPulse;""")
patch("const size=shrineWanted?(.18+1.52*f):1;m.scaling.copyFrom(flameRest[i].scale(size));m.position.y=S.y+.702+m.scaling.y*.5;", """const size=shrineWanted?(.18+1.52*f):1;
 const w=shrineWind(t+i*.31),lean=shrineWanted?.26*w*f:0;
 m.scaling.copyFrom(flameRest[i].scale(size));
 if(shrineWanted){m.scaling.y*=1+.58*f+.18*w*f;m.scaling.x*=1-.10*w*f;m.scaling.z*=1-.10*w*f;}
 m.rotation.z=lean;const h=m.scaling.y*.5;
 m.position.x=flameCenters[i].x-Math.sin(lean)*h;
 m.position.y=S.y+.702+Math.cos(lean)*h;
 m.position.z=flameCenters[i].z;""")
patch('scale:m.scaling.asArray()}))','scale:m.scaling.asArray(),center:m.position.asArray(),lean:m.rotation.z,anchor:[m.position.x+Math.sin(m.rotation.z)*m.scaling.y*.5,m.position.y-Math.cos(m.rotation.z)*m.scaling.y*.5,m.position.z]}))')
patch('wanted:shrineWanted,level:shrineLevel,','wanted:shrineWanted,phase:windPhase,pulse:windPulse,level:shrineLevel,')
patch('shrineWanted=true;shrineLevel=1;shrineNear=false;shrineGlow.intensity=0;', 'shrineWanted=true;shrineLevel=1;shrineNear=false;windPhase=0;windPulse=1;shrineGlow.intensity=0;')
patch('m.scaling.copyFrom(flameRest[i]);m.position.y=S.y+.735;m.setEnabled(true);','m.scaling.copyFrom(flameRest[i]);m.position.copyFrom(flameCenters[i]);m.rotation.z=0;m.setEnabled(true);')
patch('V0.16 · 荒山有异 · 古龛应魄','V0.17 · 烛影摇红')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(source.read_text())
shutil.copyfile(source,E/'R.html');(E/'W.html').write_text(s)
(E/'wind-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'scope':'two existing flames elongated, deterministic multi-frequency sway and localized warm material modulation; no new geometry or lights','reversible':True},indent=2))
