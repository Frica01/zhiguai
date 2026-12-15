import pathlib,hashlib,json,re,gzip,base64,subprocess
R=pathlib.Path.cwd(); E=R/'preview-evidence'; E.mkdir(exist_ok=True)
raw=(R/'_xi_original/index.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==18610197 and sha(raw)=='9ffb4b82e41c997e9c5a7e571ec29c7a3289d30b9f40eb55c7e1a57d0675c63c'
s=raw.decode(); m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
scene=gzip.decompress(base64.b64decode(m[3][2])).decode()
game=gzip.decompress(base64.b64decode(m[4][2])).decode()
# Remove the redundant first XI prototype; patch the existing road lifecycle instead.
a=scene.index('/* RETURN III: legacy road formula')
assert 'RETURN XI: independent outdoor effects' in scene[:a]
scene='const returnXI2=!new URLSearchParams(location.search).has("returnX");\n'+scene[a:]
changes=[]
def replace(old,new):
 global scene
 assert scene.count(old)==1,(old[:100],scene.count(old))
 scene=scene.replace(old,new);changes.append(old[:80])
# Keep existing flock, event and PCM. Improve the body/head/beak/tail and feather silhouette, no duplicate flock.
replace('function mesh(parent,v,i,m){const g=new T.BufferGeometry();g.setAttribute(\'position\',new T.Float32BufferAttribute(v.flat(),3));g.setIndex(i);const o=new T.Mesh(g,m);parent.add(o);return o;}','''function mesh(parent,v,i,m){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v.flat(),3));g.setIndex(i);g.computeVertexNormals();const o=new T.Mesh(g,m);parent.add(o);return o;}''')
replace('const birds=[],dark=new T.MeshBasicMaterial({color:\'#18212b\',side:T.DoubleSide}),wingMat=new T.MeshBasicMaterial({color:\'#202a35\',side:T.DoubleSide});','''const birds=[],dark=new T.MeshBasicMaterial({color:'#18212b',side:T.DoubleSide}),wingMat=new T.MeshBasicMaterial({color:'#202a35',side:T.DoubleSide});
 const plumage=new T.MeshStandardMaterial({color:'#18212b',roughness:.65,metalness:.08}),beakMat=new T.MeshStandardMaterial({color:'#28313a',roughness:.54}),featherMat=new T.MeshStandardMaterial({color:'#27323e',roughness:.76,side:T.DoubleSide});
 const bodyGeo=new T.SphereGeometry(1,16,12),beakGeo=new T.ConeGeometry(.041,.17,8);
 function oval(parent,x,y,z,a,b,c,mat){const mesh=new T.Mesh(bodyGeo,mat);mesh.position.set(x,y,z);mesh.scale.set(a,b,c);parent.add(mesh);return mesh;}
 function detailedCrow(o){oval(o,0,0,0,.115,.12,.26,plumage);oval(o,0,.075,.215,.093,.094,.105,plumage);const beak=new T.Mesh(beakGeo,beakMat);beak.rotation.x=Math.PI/2;beak.position.set(0,.055,.348);o.add(beak);for(const sign of [-1,1])oval(o,sign*.077,.10,.253,.017,.018,.017,beakMat);mesh(o,[[-.07,0,-.15],[.07,0,-.15],[.15,0,-.42],[-.15,0,-.42]],[0,1,2,0,2,3],featherMat);}
 function detailedWing(h,s){mesh(h,[[0,0,.10],[s*.24,.025,.20],[s*.46,.018,.12],[s*.76,-.01,-.02],[s*.64,0,-.075],[s*.69,0,-.13],[s*.52,0,-.12],[s*.53,0,-.19],[s*.36,0,-.16],[s*.31,0,-.23],[s*.10,0,-.14]],[0,1,2,0,2,10,2,3,4,2,4,5,2,5,6,2,6,7,2,7,8,2,8,9,2,9,10],featherMat);}
''')
replace("detail.add(o);mesh(o,[[0,0,.30]","detail.add(o);if(returnXI2)detailedCrow(o);else mesh(o,[[0,0,.30]")
replace("o.add(h);mesh(h,[[0,0,.10]","o.add(h);if(returnXI2)detailedWing(h,s);else mesh(h,[[0,0,.10]")
replace("o.scale.setScalar(.9+i*.07)","o.scale.setScalar((returnXI2?1.22:.9)+i*.07)")
# Existing road lifecycle owns fog and shrine smoke; no prototype scene hook.
replace("let time=0,flight=-1,triggered=false,enabled=true,launch=0;",'''const haze=[];
 if(returnXI2){
  const cv=document.createElement('canvas');cv.width=256;cv.height=64;const c=cv.getContext('2d');
  c.scale(4,1);const g=c.createRadialGradient(32,32,1,32,32,31);g.addColorStop(0,'rgba(143,165,181,.33)');g.addColorStop(.5,'rgba(132,153,171,.18)');g.addColorStop(1,'rgba(132,153,171,0)');c.fillStyle=g;c.fillRect(0,0,64,64);
  const map=new T.CanvasTexture(cv);map.colorSpace=T.SRGBColorSpace;
  for(let i=0;i<8;i++){const z=-53+i*4.6,x=R.center(z)+(i%2?3.6:-3.6),o=new T.Sprite(new T.SpriteMaterial({map,transparent:true,depthWrite:false,opacity:.62}));o.position.set(x,R.ground(x,z)+.60,z);o.scale.set(9.4,1.35,1);detail.add(o);haze.push({o,x});}
 }
 let time=0,flight=-1,triggered=false,enabled=true,launch=0;''')
replace("const active=on&&!reduced.matches&&outside;let event=null;","const active=on&&!reduced.matches&&outside;for(let i=0;i<haze.length;i++){const h=haze[i];h.o.position.x=h.x+(active?.65*Math.sin(time*.23+i):0);}let event=null;")
# Sound coordinates now match the first original flock launch rather than a point seven metres ahead.
replace("event=[launch,3.5,z+7]","event=returnXI2?[launch,3.3,-42]:[launch,3.5,z+7]")
replace("const glow=new T.PointLight('#ffb86c',1.08,4);","""const smoke=[];
 if(returnXI2){
 const cv=document.createElement('canvas');cv.width=cv.height=64;const c=cv.getContext('2d'),g=c.createRadialGradient(32,32,1,32,32,31);g.addColorStop(0,'rgba(171,180,185,.22)');g.addColorStop(1,'rgba(171,180,185,0)');c.fillStyle=g;c.fillRect(0,0,64,64);const map=new T.CanvasTexture(cv);
 for(let i=0;i<5;i++){const o=new T.Sprite(new T.SpriteMaterial({map,transparent:true,depthWrite:false,opacity:.5}));sh.add(o);smoke.push(o);}
 }
 const glow=new T.PointLight('#ffb86c',1.08,4);""")
replace("glow.intensity=1.08*level*(1+.19*shrineWind(clock));return wild.step","""for(let i=0;i<smoke.length;i++){const u=(i/5+((on?clock:0)*.20)%1)%1,o=smoke[i];o.position.set(.05*Math.sin(u*5+(on?clock*.7:0)),.84+u*.42,-.15+u*.12);o.scale.set(.11+u*.18,.15+u*.17,1);o.material.opacity=.50*(1-u)*level;o.visible=level>.03;}glow.intensity=1.08*level*(1+.19*shrineWind(clock));return wild.step""")
assert game.count('window.hallEvidence={')==1
game=game.replace('window.hallEvidence={','''window.hallEvidence={xiRoad:(z,dt,on=true)=>{if(!new URLSearchParams(location.search).has("genesisTest"))throw Error("test only");const px=returnRoad.center(z);const cue=R.road.step(px,z,dt,on);if(cue)cues.emit("crow",cue);return {cue,visual:R.road.info()};},xiReset:()=>{if(!new URLSearchParams(location.search).has("genesisTest"))throw Error("test only");R.road.reset();},''')
for i,code in reversed([(3,scene),(4,game)]):
 p=E/f'code-{i}.js';p.write_text(code);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
 enc=base64.b64encode(gzip.compress(code.encode(),compresslevel=6,mtime=0)).decode();s=s[:m[i].start(2)]+enc+s[m[i].end(2):]
out=R/'_site/preview/return-xi';out.mkdir(parents=True,exist_ok=True);(out/'index.html').write_text(s)
(E/'XI-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'patches':changes,'fauna':'historical authored flock with original local mesh refinement; no mature external model claim','audio':'original spatial crow cue, corrected launch location; indoor bat preserved'},ensure_ascii=False,indent=2))
