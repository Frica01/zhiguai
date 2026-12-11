import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
J=pathlib.Path('_base/J.html').read_text();s=J
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(J)=='6541f80ee0dfdfec6ac7ca2efa36b81b676f5b98ec62887c61d2b064f3819502'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch("box('gate sign',gx,gy+3.15,gz-.37,2.65,.68,.15,wood)","box('gate sign',gx,gy+3.17,gz-.40,3.05,.82,.20,wood)")
a=s.index("const signT=new B.DynamicTexture('gate inscription'")
b=s.index("const glowT=new B.DynamicTexture('lamp halo'",a)
patch(s[a:b],"""// Original film-inspired worn wooden gate plaque; geometry remains editable.
const gateArt=(()=>{
 const parts=[],frame=mat('gate aged lacquer','#3d2921'),bronze=mat('gate muted bronze trim','#88714b'),stone=mat('gate gray plaster','#69675e');
 frame.emissiveColor=C('#231a15');bronze.emissiveColor=C('#493d2b');stone.emissiveColor=C('#32322d');
 function add(n,x,y,z,w,h,d,m){const q=box(n,x,y,z,w,h,d,m);parts.push(q);q.isPickable=false;return q;}
 const t=new B.DynamicTexture('gate original inscription',{width:1024,height:256},scene,true),c=t.getContext();
 c.fillStyle='#2e2520';c.fillRect(0,0,1024,256);
 for(let i=0;i<120;i++){const y=(i*59)%256;c.fillStyle=i%3===0?'rgba(180,136,83,.035)':'rgba(0,0,0,.06)';c.fillRect(0,y,1024,1+(i%3));}
 c.strokeStyle='#6e5535';c.lineWidth=5;c.strokeRect(12,12,1000,232);c.strokeStyle='#9b8050';c.lineWidth=2;c.strokeRect(23,23,978,210);
 c.font='bold 166px serif';c.textBaseline='middle';c.textAlign='center';c.fillStyle='#110e0b';c.fillText('義',365,139);c.fillText('莊',665,139);c.fillStyle='#c0a06a';c.fillText('義',360,132);c.fillText('莊',660,132);
 t.update();const m=mat('gate original inscription material','#ffffff');m.diffuseTexture=t;m.emissiveTexture=t;m.emissiveColor=C('#8c806d');m.disableLighting=true;
 const sign=B.MeshBuilder.CreatePlane('gate inscription',{width:2.87,height:.66},scene);sign.position=V(gx,gy+3.17,gz-.514);sign.material=m;parts.push(sign);
 for(const side of [-1,1]){
  add('plaque raised horizontal moulding',gx,gy+3.17+side*.39,gz-.53,3.12,.085,.13,frame);
  add('plaque raised vertical moulding',gx+side*1.51,gy+3.17,gz-.53,.09,.78,.13,frame);
  add('plaque narrow metal edge',gx,gy+3.17+side*.335,gz-.603,2.86,.022,.018,bronze);
  add('plaque carved end cap',gx+side*1.54,gy+3.17,gz-.57,.15,.32,.11,frame);
  // Layered lintel and knee brackets under the existing roof, wholly above walking clearance.
  for(let k=0;k<3;k++)add('stepped eave corbel',gx+side*(2.90-k*.17),gy+3.57+k*.14,gz,.38+k*.28,.15,.62,frame);
  add('weathered stone pillar base collar',gx+side*3.05,gy+.43,gz,.91,.13,.91,stone);
  // Inner pillar face, away from the preserved exterior talisman and lantern.
  const ct=new B.DynamicTexture('gate original couplet '+side,{width:128,height:512},scene,true),cc=ct.getContext();
  cc.fillStyle='#3a2a24';cc.fillRect(0,0,128,512);cc.strokeStyle='#715537';cc.lineWidth=3;cc.strokeRect(6,6,116,500);
  cc.fillStyle='#b9a17a';cc.font='bold 72px serif';cc.textAlign='center';cc.textBaseline='middle';
  Array.from(side===1?'客路千山遠':'歸途一盞燈').forEach((ch,i)=>cc.fillText(ch,64,58+i*98));ct.update();
  const cm=mat('gate couplet material '+side,'#ffffff');cm.diffuseTexture=ct;cm.emissiveTexture=ct;cm.emissiveColor=C('#9c8e78');cm.disableLighting=true;
  const q=B.MeshBuilder.CreatePlane('gate couplet '+side,{width:.29,height:1.16},scene);q.position=V(gx+side*3.05,gy+1.65,gz-.283);q.material=cm;parts.push(q);
 }
 function inspect(){return {count:parts.length,triangles:parts.reduce((n,q)=>n+q.getTotalIndices()/3,0),ready:t.isReady(),bounds:parts.map(q=>{q.computeWorldMatrix(true);const b=q.getBoundingInfo().boundingBox;return {name:q.name,min:b.minimumWorld.asArray(),max:b.maximumWorld.asArray()};})};}
 return {inspect};
})();
""")
patch('festival:()=>festival.inspect(),','festival:()=>festival.inspect(),gateArt:()=>gateArt.inspect(),')
patch('V0.20 · 灯影纸魂 · 玉灯垂月','V0.22 · 古门遗韵')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==J
(E/'J.html').write_text(J);(E/'G.html').write_text(s)
(E/'gate-build.json').write_text(json.dumps({'J':sha(J),'G':sha(s),'reversible':True,'scope':'original plaque, mouldings, corbels, pillar collars and couplets; unchanged roof and collisions'},indent=2))
