import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
F=pathlib.Path('_base/F.html').read_text();s=F
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(F)=='b67fc0799db572c3ed60c6c2770b8a46cbcc52f74a9900c4f9b5fbd6f36b465f'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch('N=diam>.5?16:12,rings=[[0,.34],[.09,.64],[.25,.94],[.5,1],[.75,.94],[.91,.64],[1,.34]];', 'N=diam>.5?40:12,rings=diam>.5?[[0,.37],[.08,.72],[.23,.95],[.5,1],[.77,.95],[.92,.72],[1,.37]]:[[0,.34],[.09,.64],[.25,.94],[.5,1],[.75,.94],[.91,.64],[1,.34]];')
patch('r=diam*.5*rings[j][1]*(k%2===0?1:.95),v=k%2===0?.95:.77;', 'r=diam*.5*rings[j][1]*(diam>.5?.94+.06*Math.cos(10*a):(k%2===0?1:.95)),v=diam>.5?.88+.10*Math.cos(10*a):(k%2===0?.95:.77);')
patch("const p=swingRoot('large ivory lantern '+side,gx+side*2.4,gy+3.64,gz-.53,side*.9,.11,1.25);", """const p=swingRoot('large ivory lantern '+side,gx+side*2.4,gy+3.64,gz-1.12,side*.9,.095,1.03);
  add(box('ivory lantern eave bracket',p.anchor[0],gy+3.72,gz-.66,.15,.16,.98,wood));""")
patch("pendant('large ivory paper lantern',p.root,-.32,.86,1.10,ivory);","p.body=pendant('large ivory paper lantern',p.root,-.32,1.44,.94,ivory);")
patch("ivory.emissiveColor=C('#b0a38b').scale(1+.055*Math.sin(t*2.1));","ivory.emissiveColor=C('#958873').scale(1+.045*Math.sin(t*1.6));")
patch("white:pendulums.slice(0,2).map(p=>({anchor:p.anchor,rotation:p.root.rotation.asArray()}))","white:pendulums.slice(0,2).map(p=>{p.body.computeWorldMatrix(true);const b=p.body.getBoundingInfo().boundingBox;return {anchor:p.anchor,rotation:p.root.rotation.asArray(),localMin:b.minimum.asArray(),localMax:b.maximum.asArray(),worldMin:b.minimumWorld.asArray(),worldMax:b.maximumWorld.asArray(),vertices:p.body.getTotalVertices()};})")
patch('V0.20 · 灯影纸魂 · 义庄探秘','V0.20 · 灯影纸魂 · 玉灯垂月')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==F
(E/'F.html').write_text(F);(E/'J.html').write_text(s)
(E/'ivory-build.json').write_text(json.dumps({'F':sha(F),'J':sha(s),'reversible':True,'scope':'two existing ivory bodies only; ten lobes, 1.44m wide/.94m tall, front brackets, no new lights; red/ground/wind/hall unchanged'},indent=2))
