import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
src=pathlib.Path('_accepted/U.html');s=src.read_text()
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(s)=='840946a51325e819429e66dda69b3e4ac48112aea1555fc21e22dcb895d0447d'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch("lamp(gx-2.4,gy+2.65,gz-.5);lamp(gx+2.4,gy+2.65,gz-.5);", """// V0.20 · paired single large ivory lanterns and four vertical red strings.
const festival=(()=>{
 const parts=[],pendulums=[],strings=[],groundInfo=[],air=[],whiteLights=[];
 const ivory=mat('ritual ivory paper','#d3c4a5'),red=mat('deep vermilion lantern paper','#a72d28'),trim=mat('lantern aged brass','#60422a'),cord=mat('old hemp cord','#66513e');
 ivory.emissiveColor=C('#b0a38b');red.emissiveColor=C('#9e211a');trim.emissiveColor=C('#302015');cord.emissiveColor=C('#221a12');
 const paperM=['#c1a35c','#c9c6b5','#51483f','#88745b','#372e28'].map((c,i)=>{const m=mat('joss debris '+i,c);m.backFaceCulling=false;m.emissiveColor=C(['#61502b','#62635c','#292521','#483b30','#191815'][i]);return m;});
 function add(q){parts.push(q);q.isPickable=false;return q;}
 function lanternBody(name,diam,h,m){
  // Ribbed paper envelope, actual mesh and UV shading, one body per pendant.
  const pp=[],ii=[],cc=[],N=diam>.5?16:12,rings=[[0,.34],[.09,.64],[.25,.94],[.5,1],[.75,.94],[.91,.64],[1,.34]];
  for(let j=0;j<rings.length;j++)for(let k=0;k<N;k++){const a=k/N*Math.PI*2,r=diam*.5*rings[j][1]*(k%2===0?1:.95),v=k%2===0?.95:.77;pp.push(Math.cos(a)*r,-h*rings[j][0],Math.sin(a)*r);cc.push(v,v,v,1);}
  for(let j=0;j<rings.length-1;j++)for(let k=0;k<N;k++){const a=j*N+k,b=j*N+(k+1)%N;ii.push(a,b,a+N,b,b+N,a+N);}
  for(let k=1;k<N-1;k++){ii.push(0,k+1,k);let a=(rings.length-1)*N;ii.push(a,a+k,a+k+1);}
  const q=add(mesh(name,pp,ii,cc,null,m));q.useVertexColors=true;m.backFaceCulling=false;return q;
 }
 function pendant(name,root,top,diam,h,m){
  const q=lanternBody(name,diam,h,m);q.parent=root;q.position.y=top;
  const cap=add(B.MeshBuilder.CreateCylinder(name+' upper collar',{height:.055,diameter:diam*.35,tessellation:diam>.5?12:8},scene));cap.parent=root;cap.position.y=top;cap.material=trim;
  const base=add(B.MeshBuilder.CreateCylinder(name+' lower collar',{height:.055,diameter:diam*.35,tessellation:diam>.5?12:8},scene));base.parent=root;base.position.y=top-h;base.material=trim;
  return q;
 }
 function swingRoot(name,x,y,z,phase,amp,rate){const root=new B.TransformNode(name,scene);root.position=V(x,y,z);const p={root,anchor:[x,y,z],phase,amp,rate};pendulums.push(p);return p;}
 for(const side of [-1,1]){
  const p=swingRoot('large ivory lantern '+side,gx+side*2.4,gy+3.64,gz-.53,side*.9,.11,1.25);
  const rope=add(box('ivory suspension',0,-.16,0,.025,.32,.025,cord));rope.parent=p.root;
  pendant('large ivory paper lantern',p.root,-.32,.86,1.10,ivory);
  const light=new B.PointLight('gate ivory local lamp',V(p.anchor[0],p.anchor[1]-.86,p.anchor[2]-.3),scene);light.diffuse=C('#e9ddc3');light.range=11;light.intensity=1.35;lamps.push(light);whiteLights.push({light,p});
 }
 for(const zz of [88,94])for(const side of [-1,1]){
  const xx=path(zz)+side*3.55,yy=height(xx,zz),outer=xx+side*.7,top=yy+4.45;
  add(pole('red string timber post',V(outer,height(outer,zz),zz),V(outer,top+.14,zz),.075,.06,wood,6));
  add(pole('red string hanging arm',V(outer,top,zz),V(xx,top,zz),.045,.04,wood,6));
  const p=swingRoot('red lantern string',xx,top,zz,zz*.63+side,.19,1.9);
  const rope=add(box('red string cord',0,-1.22,0,.018,2.44,.018,cord));rope.parent=p.root;
  const bulbs=[];
  for(let k=0;k<5;k++){const y=-.13-k*.48,diam=.27+(k%2)*.035,bulb=pendant('small red lantern',p.root,y,diam,.34,red);bulbs.push(bulb);}
  strings.push({p,bulbs});
 }
 // Independent seeded PRNG: never advances the established scene's random streams.
 let seed=0x7d4c2311;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
 // Match the existing triangulated terrain surface, not merely its analytical height.
 function floor(x,z){const u=x/1.7+62,v=(z+25)/1.5,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,X=(i-62)*1.7,Z=-25+j*1.5;
  const h0=height(X,Z),h1=height(X+1.7,Z),h2=height(X,Z+1.5),h3=height(X+1.7,Z+1.5);
  return a+b<=1?h0+(h1-h0)*a+(h2-h0)*b:h3+(h2-h3)*(1-a)+(h1-h3)*(1-b);
 }
 // Coin-like round paper with square opening; irregular half fragments and ash polygons.
 function shape(kind){const p=[],idx=[];if(kind<2){const N=12;for(let ring=0;ring<2;ring++)for(let k=0;k<N;k++){const a=k/N*Math.PI*2,r=ring?.26/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a))):1;p.push([Math.cos(a)*r,Math.sin(a)*r]);}for(let k=0;k<N;k++){const b=(k+1)%N;idx.push(k,b,k+N,b,b+N,k+N);}}
  else if(kind===3){p.push([-.95,-.21],[-.56,-.77],[.19,-.95],[.87,-.42],[.93,.13],[.31,.03],[.12,.25],[-.37,.06]);for(let k=1;k<p.length-1;k++)idx.push(0,k,k+1);}
  else{p.push([0,0]);for(let k=0;k<9;k++){const a=k/9*Math.PI*2,r=.55+.35*rnd();p.push([Math.cos(a)*r,Math.sin(a)*r]);}for(let k=1;k<=9;k++)idx.push(0,k,k===9?1:k+1);}return {p,idx};}
 const buckets=paperM.map(()=>({p:[],idx:[]}));
 for(let i=0;i<104;i++){const kind=i<32?0:i<64?1:i<80?2:i<96?3:4;
  const side=i%2?1:-1,zz=(i%3===0?94.4:i%3===1?101.0:104.0)+(rnd()-.5)*3.2,xx=gx+side*(1.0+rnd()*1.8),angle=rnd()*6.283,r=kind===2||kind===4?.12+rnd()*.15:.095+rnd()*.075;
  const sh=shape(kind),b=buckets[kind],off=b.p.length/3;let min=1;
  for(const [a,c] of sh.p){const X=xx+r*(a*Math.cos(angle)-c*Math.sin(angle)),Z=zz+r*(a*Math.sin(angle)+c*Math.cos(angle)),lift=.018+(kind===3?.016*Math.max(0,a):0);b.p.push(X,floor(X,Z)+lift,Z);min=Math.min(min,lift);}
  b.idx.push(...sh.idx.map(k=>k+off));groundInfo.push({kind,x:xx,z:zz,min});
 }
 buckets.forEach((b,i)=>{const q=add(mesh('ground joss debris '+i,b.p,b.idx,null,null,paperM[i]));q.freezeWorldMatrix();});
 for(let i=0;i<24;i++){const sh=shape(i%2),p=sh.p.flatMap(([a,b])=>[a*.11,b*.11,0]),q=add(mesh('windborne joss paper',p,sh.idx,null,null,paperM[i%2]));q.setEnabled(false);air.push({q,start:0,x:0,z:0,y:0,vx:0,vz:0,speed:0,spin:0});}
 let next=0,bursts=[],inside=false,active=0;
 function reset(){seed=0xa213c7e1;next=0;bursts=[];inside=false;active=0;for(const p of pendulums)p.root.rotation.set(0,0,0);for(const a of air)a.q.setEnabled(false);}
 function tick(t,x,z){for(const p of pendulums){p.root.rotation.z=p.amp*(.72*Math.sin(t*p.rate+p.phase)+.28*Math.sin(t*p.rate*2.17+p.phase));p.root.rotation.x=p.amp*.35*Math.sin(t*p.rate*.71+p.phase);}
  ivory.emissiveColor=C('#b0a38b').scale(1+.055*Math.sin(t*2.1));red.emissiveColor=C('#9e211a').scale(1+.075*Math.sin(t*3.1));
  for(const {light,p} of whiteLights){light.position.set(p.anchor[0]+Math.sin(p.root.rotation.z)*.86,p.anchor[1]-.86,p.anchor[2]-.3);}
  const here=z>=83&&z<=109&&Math.abs(x-gx)<12;
  if(!here){if(inside)for(const a of air)a.q.setEnabled(false);inside=false;active=0;return;}
  if(!inside){inside=true;next=t+2.2+rnd()*2.4;}
  if(t>=next){bursts.push({at:t,x,z});if(bursts.length>32)bursts.shift();next=t+11+rnd()*7;
   air.forEach((a,i)=>{a.start=t+i*.075;a.x=x+(rnd()-.5)*6;a.z=Math.min(112,z+3+rnd()*6);a.y=floor(a.x,a.z)+3.8+rnd()*2.2;a.vx=.4+rnd()*.6;a.vz=(rnd()-.5)*.55;a.speed=.85+rnd()*.45;a.spin=.8+rnd()*2;a.q.setEnabled(false);});}
  active=0;
  for(const a of air){const age=t-a.start;if(!bursts.length||a.start<bursts[bursts.length-1].at||age<0||age>6){a.q.setEnabled(false);continue;}const X=a.x+a.vx*age+.25*Math.sin(age*2+a.spin),Z=a.z+a.vz*age,Y=a.y-a.speed*age+.12*Math.sin(age*4+a.spin);
   if(Y<floor(X,Z)+.12){a.q.setEnabled(false);continue;}a.q.position.set(X,Y,Z);a.q.rotation.set(age*a.spin,age*1.13+a.spin,age*.8);a.q.setEnabled(true);active++;}
 }
 function inspect(){return {white:pendulums.slice(0,2).map(p=>({anchor:p.anchor,rotation:p.root.rotation.asArray()})),red:strings.map(s=>({anchor:s.p.anchor,rotation:s.p.root.rotation.asArray(),count:s.bulbs.length})),ground:groundInfo,air:air.map(a=>({enabled:a.q.isEnabled(),position:a.q.position.asArray()})),bursts:bursts.map(b=>({...b})),inside,active,meshCount:parts.length,triangles:parts.reduce((n,m)=>n+m.getTotalIndices()/3,0),paperColors:paperM.map(m=>m.diffuseColor.asArray())};}
 reset();return {tick,reset,inspect};
})();""")
patch('visitors.step(dt,elapsed);roadStory.step(dt);perspective.apply(hop)','visitors.step(dt,elapsed);roadStory.step(dt);festival.tick(elapsed,x,z);perspective.apply(hop)')
patch('visitors.reset();roadStory.reset();setPause(false);tick(0)','visitors.reset();roadStory.reset();festival.reset();setPause(false);tick(0)')
patch('roadStory:()=>roadStory.inspect(),','roadStory:()=>roadStory.inspect(),festival:()=>festival.inspect(),')
patch('V0.18 · 义庄初望 · 烛影摇红','V0.20 · 灯影纸魂')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(src.read_text())
shutil.copyfile(src,E/'U.html');(E/'L.html').write_text(s)
(E/'lantern-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'reversible':True,'scope':'replace two existing gate lanterns; four red strings, terrain-conforming grouped paper and ash, seeded intermittent 24-paper pool; no map expansion'},indent=2))
