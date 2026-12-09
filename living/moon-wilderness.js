// REBIRTH II: visual wilderness, not collision or navigation. Original geometry.
let moonWild=null;
function moonWildBuild(){
 const sky=scene.lights.find(l=>l.name==='sky'),sun=scene.lights.find(l=>l.name==='moon light');
 scene.clearColor=B.Color4.FromHexString('#334561ff');scene.fogColor=C('#41546e');scene.fogDensity=.011;
 scene.ambientColor=C('#8fa8c2');sky.intensity=.78;sky.diffuse=C('#c5d9f7');sky.groundColor=C('#687d98');
 sun.direction=V(.64,-1,.67);sun.position=V(-12,20,-13);sun.diffuse=C('#f6e7ce');sun.intensity=1.48;
 const moonNode=scene.meshes.find(n=>n.name==='moon');if(moonNode){moonNode.position.set(-12,9,-45);moonNode.scaling.setAll(7);}
 // Three continuous concentric terrain bands, from underneath the old foundation to distant ridgelines.
 const rings=[10.7,15,25,43,70],N=48;
 function ridge(r,j){const a=j*Math.PI*2/N;return r===0?-.16:r===1?-.10+.10*Math.sin(a*5):r===2?1.2+2.5*Math.sin(a*3+.4)**2:r===3?3.5+6*Math.sin(a*4+.7)**2:6+10*Math.sin(a*5+.25)**2;}
 for(let k=0;k<4;k++){
  const p=[],ix=[];for(let q=0;q<2;q++)for(let j=0;j<N;j++){const a=j*Math.PI*2/N,rad=rings[k+q];p.push(rad*Math.cos(a),ridge(k+q,j),rad*Math.sin(a));}
  for(let j=0;j<N;j++){const n=(j+1)%N;ix.push(j,N+j,n,n,N+j,N+n);}
  const m=mat('moon wild ridge '+k,['#495e71','#354e62','#293e55','#24374e'][k]);m.backFaceCulling=false;
  const o=mesh('moon wild terrain band '+k,p,ix,m);shadow.removeShadowCaster(o);o.receiveShadows=false;
 }
 // Far silhouettes use one mesh, no foliage transparency, no physics.
 const p=[],ix=[];
 for(let j=0;j<64;j++){
  const a=j*2.399963,rad=17+((j*13)%19)*.82,x=rad*Math.cos(a),z=rad*Math.sin(a),h=2.6+(j%7)*.49,w=.6+(j%5)*.18;
  const y=rad<25?-.42+(rad-15)*.22:1.2+(rad-25)*.28;
  for(let t=0;t<3;t++){const b=p.length/3,base=y+h*t*.23,half=w*(1-t*.24);p.push(x-half,base,z,x+half,base,z,x,base+h*.67,z,x,base,z-half,x,base,z+half);ix.push(b,b+1,b+2,b+3,b+4,b+2);}
 }
 const silhouette=mat('moon wild distant pines','#263c50');silhouette.backFaceCulling=false;const far=mesh('moon wild distant forest',p,ix,silhouette);shadow.removeShadowCaster(far);far.receiveShadows=false;
 const trees=scene.transformNodes.filter(n=>n.name==='pine'||n.name==='withered tree').map(n=>({node:n,base:n.position.clone(),rx:n.rotation.x,rz:n.rotation.z}));
 const birds=[],dark=mat('moon wild crow','#172332',.12);dark.backFaceCulling=false;
 for(let i=0;i<5;i++){
  const root=group('moon wild crow '+i),body=mesh('crow silhouette body',[0,0,.30,-.10,0,-.09,0,.06,-.27,.10,0,-.09,0,-.06,-.11],[0,1,2,0,2,3,0,4,1,0,3,4],dark,root);
  const wings=[];for(const s of [-1,1]){const hinge=group('crow wing hinge',0,0,0,root);const w=mesh('crow flight wing',[0,0,.10,s*.28,.03,.20,s*.71,0,-.07,s*.50,0,-.17,s*.12,0,-.14],[0,1,2,0,2,4,2,3,4],dark,hinge);shadow.removeShadowCaster(w);w.receiveShadows=false;wings.push(hinge);}
  shadow.removeShadowCaster(body);body.receiveShadows=false;root.scaling.setAll(.9+i*.07);root.setEnabled(false);birds.push({root,wings});
 }
 moonWild={trees,birds,clock:0,gust:0,flights:0,active:false,cycle:-1,guardian:guardianBuild()};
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
 for(let i=0;i<q.birds.length;i++){const b=q.birds[i],u=Math.max(0,Math.min(1,(local-4-i*.15)/7.4));b.root.setEnabled(active&&local>=4+i*.15);
  b.root.position.set(-5.6+i*.48+u*19,2.5+i*.16+2.2*Math.sin(u*1.35),3.8-i*.58-u*9);b.root.rotation.y=Math.atan2(19,-9);
  const flap=.62*Math.sin(q.clock*12-i*.8);b.wings[0].rotation.z=-flap;b.wings[1].rotation.z=flap;
 }
}
function moonWildInspect(){const q=moonWild;return q?{clock:q.clock,gust:q.gust,flights:q.flights,active:q.active,extent:140,guardian:guardianInspect(q.guardian),trees:q.trees.map(t=>({position:t.node.position.asArray(),rotation:t.node.rotation.asArray()})),birds:q.birds.map(b=>({enabled:b.root.isEnabled(),position:b.root.position.asArray(),wings:b.wings.map(w=>w.rotation.z)}))}:null;}
