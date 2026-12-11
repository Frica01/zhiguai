import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
V=pathlib.Path('_base/V.html').read_text();s=V;sha=lambda x:hashlib.sha256(x.encode()).hexdigest()
assert sha(V)=='ded4a0db87ed501caebeb1476271954396f4371ff7b9dcfc6c5278f889e2d42f'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a[:100];s=s.replace(a,b,1);patches.append((a,b))
# Dedicated first-person materials: do not alter shared third-person texture objects.
patch("const rig=new B.TransformNode('first person arms',scene);rig.parent=cam;", """const rig=new B.TransformNode('first person arms',scene);rig.parent=cam;
const nearSkin=pale.clone('first person dry skin'),nearCloth=sleeve.clone('first person cloth'),nearCuff=trim.clone('first person cuff'),nearNail=nail.clone('first person nails');
for(const m of [nearSkin,nearCloth,nearCuff]){m.diffuseTexture=m.diffuseTexture.clone();m.diffuseTexture.updateSamplingMode(B.Texture.TRILINEAR_SAMPLINGMODE);m.diffuseTexture.anisotropicFilteringLevel=8;}
nearSkin.emissiveColor=C('#262723');nearCloth.emissiveColor=C('#121922');nearCuff.emissiveColor=C('#211a10');nearNail.emissiveColor=C('#161813');""")
patch("arm.position=V(s*.205,-.31,.48);arm.scaling.set(.72,.72,1);arm.rotation.y=-s*.035;", "arm.position=V(s*.205,-.255,.56);arm.scaling.set(.72,.72,1);arm.rotation.y=-s*.025;")
patch(".15,.105,sleeve);localPole('cuff',arm,V(s*.015,.005,.43),V(0,.01,.51),.111,.11,trim);sculptMesh('continuous dry hand '+s,arm,HAND_DATA.skin,s,pale);sculptMesh('five fitted nails '+s,arm,HAND_DATA.nails,s,nail);", ".15,.105,nearCloth);localPole('cuff',arm,V(s*.015,.005,.43),V(0,.01,.51),.111,.11,nearCuff);sculptMesh('continuous dry hand '+s,arm,HAND_DATA.skin,s,nearSkin);sculptMesh('five fitted nails '+s,arm,HAND_DATA.nails,s,nearNail);")
patch("let hop=moved.lift,camLift=hop*(steady?.06:.22);", "let hop=moved.lift,first=perspective.inspect().mode==='first',camLift=hop*(steady?.06:first?.72:.22);")
patch("rig.position.y=hop*(steady?.12:.25);", "rig.position.y=first?-hop*(steady?.035:.18):hop*(steady?.12:.25);")
patch("arms[i].rotation.x=swing*.055;arms[i].rotation.z=(i?1:-1)*swing*.018;", "arms[i].rotation.x=first?(steady?.018:.045)*swing:swing*.055;arms[i].rotation.z=first?(i?1:-1)*swing*.009:(i?1:-1)*swing*.018;")
patch("window.qa={mobile:mobileInspect,", "window.qa={near:()=>({rig:rig.position.asArray(),arms:arms.map(a=>({p:a.position.asArray(),r:a.rotation.asArray()})),materials:[nearSkin,nearCloth,nearCuff].map(m=>({name:m.name,anisotropy:m.diffuseTexture.anisotropicFilteringLevel,sampling:m.diffuseTexture.samplingMode})),steady}),mobile:mobileInspect,")
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==V
(E/'V.html').write_text(V);(E/'J.html').write_text(s)
(E/'build.json').write_text(json.dumps({'V':sha(V),'J':sha(s),'reversible':True},indent=2))
