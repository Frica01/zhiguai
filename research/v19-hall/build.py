import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
src=pathlib.Path('_wind/W.html');s=src.read_text()
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(s)=='395fed677c4dffe1c5f705cf6ddf895811647fe7ec2a544956fd52fbd9621402'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch('// Moon and sparse drifting fog cards, actual spatial depth.',"""// V0.19: a small open-front mortuary hall inside the existing cleared yard.
const mortuary=(()=>{
 const hx=gx,hz=109.0,hy=height(hx,hz),parts=[],obstacles=[];
 const timber=wood.clone('hall old timber'),plaster=wall.clone('hall worn plaster'),tile=roof.clone('hall gray tile'),stone=rock.clone('hall stone'),lacquer=mat('hall aged black lacquer','#392a25'),gold=mat('hall faded gold','#a18a60');
 timber.emissiveColor=C('#291b12');plaster.emissiveColor=C('#29231c');lacquer.emissiveColor=C('#281810');gold.emissiveColor=C('#44331c');
 function block(n,x,y,z,w,h,d,m,solid=false){const q=box(n,x,y,z,w,h,d,m);parts.push(q);if(solid){const b={x,z,w,d};boxes.push(b);obstacles.push(b);}return q;}
 for(const side of [-1,1]){
  for(const zz of [105.8,112.2]){const xx=hx+side*3.45,y=height(xx,zz);block('hall stone footing',xx,y+.09,zz,.64,.35,.64,stone,true);block('hall post',xx,(y+hy+3.25)/2,zz,.36,hy+3.25-y,.36,timber);}
  const xx=hx+side*3.45;block('hall side wall',xx,hy+1.05,hz,.22,2.8,6.4,plaster,true);block('hall eave beam',xx,hy+3.12,hz,.30,.35,6.8,timber);
 }
 block('hall rear wall',hx,hy+1.05,112.2,6.9,2.8,.24,plaster,true);
 for(const zz of [105.8,112.2])block('hall crossbeam',hx,hy+3.12,zz,7.25,.36,.34,timber);
 for(const side of [-1,1]){const q=block('hall sloping roof',hx,hy+3.65+side*0,hz+side*1.85,7.9,.18,4.15,tile);q.rotation.x=side*.39;}
 block('hall roof ridge',hx,hy+4.42,hz,8.1,.19,.22,tile);
 // Coffin: actual tapered eight-vertex rings, slightly overhanging lid, no decal-only silhouette.
 const cx=hx-1.48,cz=109.05,base=height(cx,cz)+.24;
 function shell(n,rings,m){let p=[],ind=[];for(const [y,w1,w2,l] of rings)p.push(cx-w1/2,y,cz-l/2,cx+w1/2,y,cz-l/2,cx+w2/2,y,cz+l/2,cx-w2/2,y,cz+l/2);
 for(let j=0;j<rings.length-1;j++)for(let k=0;k<4;k++){const a=j*4+k,b=j*4+(k+1)%4;ind.push(a,b,b+4,a,b+4,a+4);}
 const e=(rings.length-1)*4;ind.push(0,2,1,0,3,2,e,e+1,e+2,e,e+2,e+3);
 const q=mesh(n,p,ind,null,null,m);q.material.backFaceCulling=false;parts.push(q);return q;}
 const cy=base+.07;
 shell('hall tapered coffin body',[[cy,.60,.43,2.03],[cy+.48,.76,.55,2.17]],lacquer);
 shell('hall coffin lid',[[cy+.48,.83,.62,2.24],[cy+.63,.65,.45,2.12]],timber);
 for(const dz of [-.67,.67]){const zz=cz+dz,y=height(cx,zz);block('hall coffin trestle',cx,(y+cy)/2,zz,1.02,cy-y,.22,timber);}
 const cb={x:cx,z:cz,w:1.04,d:2.24};boxes.push(cb);obstacles.push(cb);
 const ax=hx+1.55,az=110.8,ay=height(ax,az);
 for(const dx of [-.48,.48])for(const dz of [-.25,.25])block('hall offering table leg',ax+dx,ay+.45,az+dz,.14,.90,.14,timber);
 block('hall offering table top',ax,ay+.95,az,1.3,.14,.75,timber,true);
 block('hall memorial tablet base',ax,ay+1.06,az,.37,.09,.23,lacquer);
 block('hall memorial tablet',ax,ay+1.33,az+.04,.28,.49,.10,lacquer);
 const tex=new B.DynamicTexture('hall memorial text',{width:128,height:256},scene,true),ctx=tex.getContext();
 ctx.fillStyle='#392a25';ctx.fillRect(0,0,128,256);ctx.fillStyle='#bda36a';ctx.font='bold 64px serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('無',64,81);ctx.fillText('名',64,173);tex.update();
 const labelMat=mat('hall memorial text material','#ffffff');labelMat.diffuseTexture=tex;labelMat.emissiveColor=C('#51452e');labelMat.backFaceCulling=false;
 const plaque=B.MeshBuilder.CreatePlane('hall memorial inscription',{width:.24,height:.44},scene);plaque.position=V(ax,ay+1.33,az-.012);plaque.material=labelMat;parts.push(plaque);
 const sensor={x:ax,z:az-1.25};let observed=false;
 function inspect(){return {center:[hx,hy,hz],coffin:[cx,cy,cz],tablet:[ax,ay+1.33,az],near:Math.hypot(x-sensor.x,z-sensor.z)<1.55,observed,obstacles:obstacles.map(b=>({...b})),meshes:parts.length,triangles:parts.reduce((n,m)=>n+m.getTotalIndices()/3,0),bounds:parts.map(m=>{m.computeWorldMatrix(true);const b=m.getBoundingInfo().boundingBox;return {name:m.name,min:b.minimumWorld.asArray(),max:b.maximumWorld.asArray()};})};}
 function interact(){if(!running||paused||Math.hypot(x-sensor.x,z-sensor.z)>=1.55)return;observed=true;document.getElementById('hall-clue').textContent='无名牌位……为何连姓名也没有？';}
 function sync(){const near=running&&!paused&&Math.hypot(x-sensor.x,z-sensor.z)<1.55;document.getElementById('hall-inspect').hidden=!near;document.getElementById('hall-clue').hidden=!(near&&observed);}
 function reset(){observed=false;document.getElementById('hall-clue').textContent='';sync();}
 return {inspect,interact,sync,reset};
})();
// Moon and sparse drifting fog cards, actual spatial depth.""")
patch('</style><canvas id="view">','''#hall-inspect{position:fixed;right:18px;bottom:100px;z-index:3;padding:9px 15px;color:#e7d6b7;background:#342a22df;border:1px solid #8a7356;border-radius:5px}#hall-clue{position:fixed;bottom:65px;left:50%;transform:translateX(-50%);background:#11191ddd;color:#e7d6b7;padding:8px 12px;z-index:2;font-size:15px;pointer-events:none}#hall-inspect[hidden],#hall-clue[hidden]{display:none}</style><canvas id="view">''')
patch('<span id="hint">','<button id="hall-inspect" hidden>查看牌位</button><div id="hall-clue" hidden role="status"></div><span id="hint">')
patch('visitors.step(dt,elapsed);perspective.apply(hop)','visitors.step(dt,elapsed);mortuary.sync();perspective.apply(hop)')
patch('visitors.reset();setPause(false);tick(0)','visitors.reset();mortuary.reset();setPause(false);tick(0)')
patch("start.onclick=begin;function setPause(v)","start.onclick=begin;document.getElementById('hall-inspect').onclick=()=>{mortuary.interact();mortuary.sync()};function setPause(v)")
patch('paused=v;menu.hidden=!v;keys.clear();','paused=v;menu.hidden=!v;mortuary.sync();keys.clear();')
patch('shrineResponse:()=>visitors.shrineInfo(),','shrineResponse:()=>visitors.shrineInfo(),mortuary:()=>mortuary.inspect(),')
patch('V0.17 · 烛影摇红','V0.19 · 义庄探秘 · 停灵堂样板')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(src.read_text())
shutil.copyfile(src,E/'W.html');(E/'Y.html').write_text(s)
(E/'hall-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'scope':'existing yard, original procedural materials, physical hall/coffin/tablet and local inspection; no historical reconstruction claim','reversible':True},indent=2))
