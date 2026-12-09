// REBIRTH II: visual wilderness, not collision or navigation. Original geometry.
// REBIRTH IV visual-only provisional geometry; photo-reconstruction candidates separately quarantined.
function hauntedDress(){
 const wood=mat('haunted old bark','#38383b'),stone=mat('haunted weathered stone','#6c6a63'),ink=mat('haunted eroded marks','#343c3d');
 const nearTrees=scene.transformNodes.filter(n=>n.name==='pine'||n.name==='withered tree'),graves=scene.transformNodes.filter(n=>n.name==='grave');
 const perched=[];let oldFaces=0,newFaces=0;const count=()=>scene.meshes.reduce((s,m)=>s+(m.getTotalIndices?.()||0)/3,0);
 const before=count();
 function segment(P,I,a,b,r0,r1,n=5){
  const av=V(...a),bv=V(...b),dir=bv.subtract(av).normalize(),side=B.Vector3.Cross(dir,Math.abs(dir.y)>.95?V(1,0,0):V(0,1,0)).normalize(),up=B.Vector3.Cross(dir,side).normalize(),k=P.length/3;
  for(const [v,r] of [[av,r0],[bv,r1]])for(let i=0;i<n;i++){const th=2*Math.PI*i/n,q=v.add(side.scale(r*Math.cos(th))).add(up.scale(r*Math.sin(th)));P.push(...q.asArray());}
  for(let i=0;i<n;i++){const j=(i+1)%n;I.push(k+i,k+j,k+n+i,k+j,k+n+j,k+n+i);}
  for(let i=1;i<n-1;i++)I.push(k,k+i+1,k+i,k+n,k+n+i,k+n+i+1);
 }
 function remove(m){shadow.removeShadowCaster(m);m.dispose(false,false);}
 for(let j=0;j<nearTrees.length;j++){
  const node=nearTrees[j];for(const m of node.getChildMeshes()){oldFaces+=m.getTotalIndices()/3;remove(m);}
  const P=[],I=[],h=4.45+.48*(j%4),bend=(j%2?1:-1)*.25,mid=[bend,h*.53,.05],top=[bend*.5,h,-.16];
  segment(P,I,[0,-.04,0],mid,.27,.13,5);segment(P,I,mid,top,.13,.028,4);
  let rest=null;
  for(let k=0;k<4;k++){
   const a=j*1.1+k*2.399963,y=h*(.48+.095*k),s=[bend*y/(h*.53),y,.03],len=1.05+.22*(k%3),end=[s[0]+Math.cos(a)*len,y+.70+.10*k,Math.sin(a)*len];
   segment(P,I,s,end,.095-.012*k,.025,4);
   if(k<2){const tip=[end[0]+Math.cos(a+.50)*.40,end[1]+.45,end[2]+Math.sin(a+.50)*.43];segment(P,I,end,tip,.03,.008,3);}
   if(k===2)rest=end;
  }
  const m=mesh('haunted tapered branch tree',P,I,wood,node);newFaces+=m.getTotalIndices()/3;
  // Crow silhouette: geometric stand-in pending real photo asset. Parent branch follows tree wind.
  if(j<5&&rest){
   const p=group('haunted perched crow '+j,rest[0],rest[1]+.015,rest[2],node);p.rotation.y=j*.8;
   const c=mat('haunted crow silhouette','#141c28');c.backFaceCulling=false;
   const o=mesh('perched crow body',[-.11,.10,-.19,.11,.10,-.19,0,.31,.02,-.095,.14,.13,.095,.14,.13,0,.35,.17,0,.31,.28,0,.07,-.43,0,0,0],[0,1,2,0,2,3,1,4,2,2,4,5,2,5,3,3,5,6,5,4,6,0,7,1,0,8,3,1,4,8],c,p);shadow.removeShadowCaster(o);o.receiveShadows=false;perched.push(p);
  }
 }
 // Replace existing simple upper stele geometry; retain mound, exact placement and plinth.
 for(let j=0;j<graves.length;j++){
  const node=graves[j];
  for(const m of node.getChildMeshes().filter(m=>['stele','stele crown','inset'].includes(m.name))){oldFaces+=m.getTotalIndices()/3;remove(m);}
  const h=.83+.13*(j%4),w=.31,z=.59,pts=[[-w,.22],[w,.22],[w*.96,h*.88],[w*.63,h],[-w*.52,h+.05],[-w*.98,h*.82]];
  const P=[],I=[],n=pts.length;
  for(const d of [-.13,.13])for(const [x,y] of pts)P.push(x,y+.11,z+d);
  for(let k=1;k<n-1;k++)I.push(0,k+1,k,n,n+k,n+k+1);
  for(let k=0;k<n;k++){const l=(k+1)%n;I.push(k,l,n+k,l,n+l,n+k);}
  const m=mesh('haunted weathered stele',P,I,stone,node);m.rotation.z=(j%3-1)*.075;newFaces+=m.getTotalIndices()/3;
  // Non-linguistic weathering incisions, not invented historical inscriptions.
  const q=[],ix=[];for(let k=0;k<3;k++){const x=-.11+.11*k,y=.35+.04*(j%3);const b=q.length/3;q.push(x-.014,y,.723,x+.012,y,.723,x+.018,y+.38,.723,x-.008,y+.36,.723);ix.push(b,b+1,b+2,b,b+2,b+3);}
  const marks=mesh('haunted eroded traces',q,ix,ink,node);marks.material.backFaceCulling=false;marks.rotation.z=m.rotation.z;shadow.removeShadowCaster(marks);
 }
 const groundMat=scene.meshes.find(m=>m.name==='diorama ground')?.material;
 if(groundMat)groundMat.diffuseColor=C('#343e46');
 const pathMat=scene.meshes.find(m=>m.name==='path slab')?.material;
 if(pathMat)pathMat.diffuseColor=C('#657079');
 return {perched,trees:nearTrees.length,graves:graves.length,oldFaces,newFaces,delta:count()-before};
}

let moonWild=null;
function moonWildBuild(){
 const sky=scene.lights.find(l=>l.name==='sky'),sun=scene.lights.find(l=>l.name==='moon light');
 scene.clearColor=B.Color4.FromHexString('#172437ff');scene.fogColor=C('#29384b');scene.fogDensity=.0085;
 scene.ambientColor=C('#8295ad');sky.intensity=.66;sky.diffuse=C('#b9cce8');sky.groundColor=C('#4f6074');
 sun.direction=V(.64,-1,.67);sun.position=V(-12,20,-13);sun.diffuse=C('#cedcf7');sun.intensity=1.30;
 const moonNode=scene.meshes.find(n=>n.name==='moon');if(moonNode){moonNode.position.set(-28,22,-98);moonNode.scaling.setAll(14);}
 // Three continuous concentric terrain bands, from underneath the old foundation to distant ridgelines.
 const rings=[10.7,19,45,90,160],N=48;
 function ridge(r,j){const a=j*Math.PI*2/N;return r===0?-.16:r===1?-.10+.10*Math.sin(a*5):r===2?1.2+4.5*Math.sin(a*3+.4)**2:r===3?4.5+11*Math.sin(a*4+.7)**2:8+22*Math.sin(a*5+.25)**2;}
 for(let k=0;k<4;k++){
  const p=[],ix=[];for(let q=0;q<2;q++)for(let j=0;j<N;j++){const a=j*Math.PI*2/N,rad=rings[k+q];p.push(rad*Math.cos(a),ridge(k+q,j),rad*Math.sin(a));}
  for(let j=0;j<N;j++){const n=(j+1)%N;ix.push(j,N+j,n,n,N+j,N+n);}
  const m=mat('moon wild ridge '+k,['#34414e','#293a4c','#223348','#1b2c43'][k]);m.backFaceCulling=false;
  const o=mesh('moon wild terrain band '+k,p,ix,m);shadow.removeShadowCaster(o);o.receiveShadows=false;
 }
 // Far silhouettes use one mesh, no foliage transparency, no physics.
 const p=[],ix=[];
 // Fixed 384 triangles: 96 crossed bare trunks and leaning branch silhouettes at two depths.
 for(let j=0;j<96;j++){
  const a=j*2.399963,rad=j<52?17+(j%10)*1.65:40+(j%17)*2.1,x=rad*Math.cos(a),z=rad*Math.sin(a),h=3.3+(j%7)*.62;
  const y=rad<19?-.12:rad<45?-.1+(rad-19)/26*(1.2+4.5*Math.sin(a*3+.4)**2):1.2+4.5*Math.sin(a*3+.4)**2;
  const b=p.length/3,lean=.3*Math.sin(j*1.7);p.push(x-.17,y,z,x+.17,y,z,x+lean,y+h,z,x,y,z-.17,x,y,z+.17,x,y+h,z+lean,x,y+h*.47,z,x+1.2,y+h*.82,z,x+.34,y+h*.57,z,x,y+h*.58,z,x-.8,y+h*.96,z-.6,x-.20,y+h*.62,z-.16);ix.push(b,b+1,b+2,b+3,b+4,b+5,b+6,b+7,b+8,b+9,b+10,b+11);
 }
 const silhouette=mat('moon wild distant pines','#1b2634');silhouette.backFaceCulling=false;const far=mesh('moon wild distant forest',p,ix,silhouette);shadow.removeShadowCaster(far);far.receiveShadows=false;
 const dress=hauntedDress();
 const trees=scene.transformNodes.filter(n=>n.name==='pine'||n.name==='withered tree').map(n=>({node:n,base:n.position.clone(),rx:n.rotation.x,rz:n.rotation.z}));
 const birds=[],dark=mat('moon wild crow','#172332',.12);dark.backFaceCulling=false;
 for(let i=0;i<5;i++){
  const root=group('moon wild crow '+i),body=mesh('crow silhouette body',[0,0,.30,-.10,0,-.09,0,.06,-.27,.10,0,-.09,0,-.06,-.11],[0,1,2,0,2,3,0,4,1,0,3,4],dark,root);
  const wings=[];for(const s of [-1,1]){const hinge=group('crow wing hinge',0,0,0,root);const w=mesh('crow flight wing',[0,0,.10,s*.28,.03,.20,s*.71,0,-.07,s*.50,0,-.17,s*.12,0,-.14],[0,1,2,0,2,4,2,3,4],dark,hinge);shadow.removeShadowCaster(w);w.receiveShadows=false;wings.push(hinge);}
  shadow.removeShadowCaster(body);body.receiveShadows=false;root.scaling.setAll(.9+i*.07);root.setEnabled(false);birds.push({root,wings});
 }
 moonWild={trees,birds,clock:0,gust:0,flights:0,active:false,cycle:-1,dress,guardian:guardianBuild()};
}
function moonWildStep(dt){
 const q=moonWild;if(!q||chapter!==1)return;q.clock+=dt;
 const cycle=Math.floor(q.clock/22),local=q.clock-cycle*22;
 const gust=Math.max(0,Math.sin(Math.PI*Math.min(1,Math.max(0,(local-2)/5))))**2;
 q.gust=gust;guardianStep(q.guardian,gust);
 for(let i=0;i<q.trees.length;i++){const t=q.trees[i],wave=Math.sin(q.clock*1.5+i*.63);t.node.rotation.z=t.rz+(.012+.045*gust)*wave;t.node.rotation.x=t.rx+.015*Math.sin(q.clock*1.1+i*.4);}
 const active=local>=4&&local<12;
 if(active&&q.cycle!==cycle){q.cycle=cycle;q.flights++;fxEmit('crow',V(-4,3,-2));}
 q.active=active;
 for(let i=0;i<q.dress.perched.length;i++){const p=q.dress.perched[i];p.setEnabled(!active);p.rotation.y=i*.8+.11*Math.sin(q.clock*.7+i);}
 for(let i=0;i<q.birds.length;i++){const b=q.birds[i],u=Math.max(0,Math.min(1,(local-4-i*.15)/7.4));b.root.setEnabled(active&&local>=4+i*.15);
  b.root.position.set(-5.6+i*.48+u*19,2.5+i*.16+2.2*Math.sin(u*1.35),3.8-i*.58-u*9);b.root.rotation.y=Math.atan2(19,-9);
  const flap=.62*Math.sin(q.clock*12-i*.8);b.wings[0].rotation.z=-flap;b.wings[1].rotation.z=flap;
 }
}
function moonWildInspect(){const q=moonWild;return q?{clock:q.clock,gust:q.gust,flights:q.flights,active:q.active,extent:320,dress:{trees:q.dress.trees,graves:q.dress.graves,oldFaces:q.dress.oldFaces,newFaces:q.dress.newFaces,delta:q.dress.delta,perched:q.dress.perched.map(p=>({enabled:p.isEnabled(),position:p.getAbsolutePosition().asArray()}))},guardian:guardianInspect(q.guardian),trees:q.trees.map(t=>({position:t.node.position.asArray(),rotation:t.node.rotation.asArray()})),birds:q.birds.map(b=>({enabled:b.root.isEnabled(),position:b.root.position.asArray(),wings:b.wings.map(w=>w.rotation.z)}))}:null;}
