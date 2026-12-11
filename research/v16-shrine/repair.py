import pathlib,json,hashlib
E=pathlib.Path('evidence')
s=(E/'Q.html').read_text()
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(s)=='0d6ad839288b288ab8624b6ed77c5069ddd1a251561ecdfb495eb5da962f5c25'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch("const shrineGlow=new B.PointLight('shrine local candle response',S.add(V(0,.9,-.32)),scene);\n shrineGlow.diffuse=C('#ffc18a');shrineGlow.specular=C('#805438');shrineGlow.range=4.2;shrineGlow.includedOnlyMeshes=shrineReceivers;", """const shrineGlow={intensity:0,active:false,setEnabled(v){this.active=v},isEnabled(){return this.active}};
 const shrineLit=shrineReceivers.filter(m=>['visitor shrine rear','visitor shrine altar','visitor shrine pillar'].includes(m.name)).map(m=>{const original=m.material,local=original.clone('shrine candle bounce '+m.uniqueId);return {m,original,local};});
 if(shrineLit.length!==4)throw Error('shrine local material contract');""")
patch("shrineGlow.intensity=.85*shrineLevel*envelope;shrineGlow.setEnabled(shrineGlow.intensity>.0001);", """shrineGlow.intensity=.85*shrineLevel*envelope;shrineGlow.setEnabled(shrineGlow.intensity>.0001);
 for(const q of shrineLit){const l=shrineGlow.intensity;q.local.emissiveColor.set(.32*l,.145*l,.055*l);q.m.material=l>0?q.local:q.original;}""")
patch("m.scaling.copyFrom(flameRest[i].scale(.18+.82*f));", """const size=shrineWanted?(.18+1.52*f):1;m.scaling.copyFrom(flameRest[i].scale(size));m.position.y=S.y+.702+m.scaling.y*.5;""")
patch("m.scaling.copyFrom(flameRest[i]);m.setEnabled(true);","m.scaling.copyFrom(flameRest[i]);m.position.y=S.y+.735;m.setEnabled(true);")
patch("shrineGlow.setEnabled(false);shrineFlames","shrineGlow.setEnabled(false);for(const q of shrineLit)q.m.material=q.original;shrineFlames")
patch("receiverNames:shrineReceivers.map(m=>m.name),","receiverNames:shrineReceivers.map(m=>m.name),bounce:shrineLit.map(q=>({name:q.m.name,active:q.m.material===q.local,emissive:q.local.emissiveColor.asArray()})),")
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha((E/'Q.html').read_text())
(E/'R.html').write_text(s)
(E/'shrine-repair-build.json').write_text(json.dumps({'baseline_Q':sha(rev),'candidate':sha(s),'scope':'local material bounce approximation, not physical light; original mesh positions retained except flame center anchoring'},indent=2))
