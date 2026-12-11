import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
H=pathlib.Path('_base/H.html').read_text();s=H
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(H)=='ca822961134bb039d1500ea519285196a8554a851413e58389672e1d2c464158'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch(' // Independent seeded PRNG: never advances the established scene\'s random streams.',""" // V0.23: additional red lantern strings, using the established paper envelope and shared materials.
 for(const zz of [80,84,91])for(const side of [-1,1]){
  const xx=path(zz)+side*3.55,yy=height(xx,zz),outer=xx+side*.7,top=yy+4.45;
  add(pole('red array timber post',V(outer,height(outer,zz),zz),V(outer,top+.14,zz),.075,.06,wood,6));
  add(pole('red array hanging arm',V(outer,top,zz),V(xx,top,zz),.045,.04,wood,6));
  const p=swingRoot('red array string',xx,top,zz,zz*.63+side,.16,1.65);
  const rope=add(box('red array cord',0,-1.22,0,.018,2.44,.018,cord));rope.parent=p.root;
  const bulbs=[];
  for(let k=0;k<5;k++){const q=lanternBody('red array paper',.27+(k%2)*.035,.34,red);q.parent=p.root;q.position.y=-.13-k*.48;bulbs.push(q);}
  strings.push({p,bulbs});
 }
 // Red silk knots on the outer side of existing lantern posts. Each panel is a single dynamic mesh.
 // The crossing and curved fabric loops are original decor, not a ritual reconstruction.
 const silk=mat('weathered vermilion silk','#9a2728');silk.emissiveColor=C('#7d2225');silk.disableLighting=true;silk.backFaceCulling=false;silk.specularColor=C('#000000');
 const panels=[];
 function postAt(z,side){const x=path(z)+side*3.55;return [x+side*.7,height(x,z)+4.45,z];}
 function panel(z0,z1,side){
  const A=postAt(z0,side),B0=postAt(z1,side),p=[],idx=[],weights=[],colors=[],center=[(A[0]+B0[0])*.5,(A[1]+B0[1])*.5-1.05,(z0+z1)*.5];
  // Four spokes tied to actual posts, two curved cross ties, one central folded bow and short tails.
  const paths=[
   {a:A,b:center,sag:.16,w:.16},{a:B0,b:center,sag:.16,w:.16},
   {a:[A[0],A[1]-1.85,z0],b:center,sag:.13,w:.14},{a:[B0[0],B0[1]-1.85,z1],b:center,sag:.13,w:.14},
   {a:[A[0],A[1]-.52,z0],b:[B0[0],B0[1]-.52,z1],sag:.55,w:.12},
   {a:[A[0],A[1]-1.3,z0],b:[B0[0],B0[1]-1.3,z1],sag:.30,w:.10}
  ];
  function strip(fn,width,amp){const start=p.length/3,S=16;
   for(let i=0;i<=S;i++){const t=i/S,c=fn(t),d=fn(Math.min(1,t+.002)),e=fn(Math.max(0,t-.002)),dy=d[1]-e[1],dz=d[2]-e[2],norm=Math.hypot(dy,dz)||1;const taper=.84+.16*Math.sin(Math.PI*t);
    for(const k of [-1,0,1]){const fold=k===0?.025:0; p.push(c[0]+side*fold,c[1]+k*width*.5*taper*dz/norm,c[2]-k*width*.5*taper*dy/norm);weights.push(amp*Math.sin(Math.PI*t));const shade=k===0?.98:k===1?.69:.84;colors.push(shade,shade,shade,1);}
    if(i<S)for(let k=0;k<2;k++){const v=start+i*3+k;idx.push(v,v+3,v+1,v+1,v+3,v+4);}
   }
  }
  for(const f of paths)strip(t=>[f.a[0]*(1-t)+f.b[0]*t+side*.07*Math.sin(Math.PI*t),f.a[1]*(1-t)+f.b[1]*t-f.sag*Math.sin(Math.PI*t),f.a[2]*(1-t)+f.b[2]*t],f.w,.07);
  for(const dir of [-1,1]){
   strip(t=>[center[0]+side*.03*Math.sin(2*Math.PI*t),center[1]+.20*Math.sin(2*Math.PI*t),center[2]+dir*.40*Math.sin(Math.PI*t)],.20,.10);
   strip(t=>[center[0]+side*.08*t,center[1]-.68*t,center[2]+dir*.23*t+.08*Math.sin(3*t)],.16,.11);
  }
  const q=add(mesh('knotted red silk panel',p,idx,colors,null,silk));q.useVertexColors=true;q.setVerticesData(B.VertexBuffer.PositionKind,p,true);const base=p.slice(),work=p.slice();panels.push({q,base,work,weights,side,anchors:[A,B0],center,phase:z0*.47+side});
 }
 for(const [z0,z1] of [[84,88],[91,94]])for(const side of [-1,1])panel(z0,z1,side);
 function silkTick(t){for(const a of panels){for(let i=0;i<a.weights.length;i++){const k=i*3;a.work[k]=a.base[k]+a.side*a.weights[i]*Math.sin(t*1.8+a.phase+a.base[k+2]*.65);a.work[k+1]=a.base[k+1];a.work[k+2]=a.base[k+2];}a.q.updateVerticesData(B.VertexBuffer.PositionKind,a.work,true,false);}}
 function silkInspect(){return panels.map(a=>({anchors:a.anchors,center:a.center,vertices:a.weights.length,triangles:a.q.getTotalIndices()/3,maxDisplacement:Math.max(...a.weights.map((w,i)=>Math.abs(a.work[i*3]-a.base[i*3]))),anchorError:Math.max(...a.weights.map((w,i)=>Math.abs(w)<1e-9?Math.abs(a.work[i*3]-a.base[i*3]):0)),sample:a.work.filter((_,i)=>i%51===0)}));}
 // Independent seeded PRNG: never advances the established scene's random streams.""")
patch('function tick(t,x,z){for(const p of pendulums)', 'function tick(t,x,z){silkTick(t);for(const p of pendulums)')
patch('red:strings.map(s=>({anchor:s.p.anchor,rotation:s.p.root.rotation.asArray(),count:s.bulbs.length})),ground:', 'red:strings.map(s=>({anchor:s.p.anchor,rotation:s.p.root.rotation.asArray(),count:s.bulbs.length})),silk:silkInspect(),ground:')
patch('V0.22 · 白灯照夜 · 棺中旧事','V0.23 · 红绸引魂')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==H
(E/'H.html').write_text(H);(E/'R.html').write_text(s)
(E/'red-build.json').write_text(json.dumps({'H':sha(H),'R':sha(s),'reversible':True,'scope':'six additional five-lantern strings, four side silk panels, no changes to white lights, terrain, gate, story, or original PRNG'},indent=2))
