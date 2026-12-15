/* RETURN XI: independent outdoor effects. Original authored prototype; no third-party animal asset claim. */
(()=> {
 const T=window.THREE;
 if(!T||new URLSearchParams(location.search).has('returnX'))return;
 const prior=T.Scene.prototype.onBeforeRender;
 const states=new WeakMap();
 const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches||document.querySelector('#motionToggle')?.getAttribute('aria-pressed')==='false';
 function create(scene,q){
  const root=new T.Group();root.name='RETURN XI outdoor';scene.add(root);
  const fogMat=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{clock:{value:0},alpha:{value:.13}},vertexShader:'varying vec2 v; void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;uniform float clock,alpha;void main(){vec2 p=v*2.-1.;float e=exp(-4.*dot(p,p))*smoothstep(0.,.18,v.x)*smoothstep(0.,.18,1.-v.x);float n=.6+.4*sin(p.x*6.+sin(p.y*4.)+clock*.22);gl_FragColor=vec4(.40,.49,.55,e*n*alpha);}'});
  const fog=[];
  for(let i=0;i<6;i++){let z=-52+i*4.8,x=q.roadCenter(z)+(i%2?3.8:-3.8);const m=new T.Mesh(new T.PlaneGeometry(9,1.15),fogMat);m.position.set(x,q.roadGround(x,z)+.65,z);m.rotation.y=i%2?.7:-.7;root.add(m);fog.push({m,x});}
  const black=new T.MeshStandardMaterial({color:0x161a20,roughness:.84,side:T.DoubleSide});
  function bird(z,i){
   const x=q.roadCenter(z)+(i%2?3.3:-3.3),y=q.roadGround(x,z)+2.3;
   const g=new T.Group(),body=new T.Mesh(new T.SphereGeometry(.17,12,8),black);body.scale.set(.72,.83,1.65);g.add(body);
   const head=new T.Mesh(new T.SphereGeometry(.103,10,8),black);head.position.set(0,.10,-.19);g.add(head);
   const beak=new T.Mesh(new T.ConeGeometry(.045,.16,8),black);beak.rotation.x=-Math.PI/2;beak.position.set(0,.08,-.31);g.add(beak);
   const wings=[];
   for(const side of [-1,1]){
    const pivot=new T.Group();pivot.position.x=side*.10;
    const shape=new T.Shape();shape.moveTo(0,-.11);shape.quadraticCurveTo(side*.42,-.29,side*.68,-.12);shape.lineTo(side*.53,.08);shape.lineTo(side*.40,.20);shape.lineTo(side*.22,.17);shape.lineTo(0,.13);shape.closePath();
    const wing=new T.Mesh(new T.ShapeGeometry(shape,8),black);wing.rotation.x=-Math.PI/2;pivot.add(wing);g.add(pivot);wings.push({pivot,side});
   }
   g.position.set(x,y,z);root.add(g);return {g,wings,x,y,z,age:-1};
  }
  const birds=[bird(-46,0),bird(-34,1)];
  const z=-39,x=q.roadCenter(z)+3.0,y=q.roadGround(x,z);
  const ember=new T.Mesh(new T.SphereGeometry(.045,12,8),new T.MeshBasicMaterial({color:0xffb76a}));ember.position.set(x,y+.18,z);root.add(ember);
  const glow=new T.PointLight(0xff9b57,.5,1.8,2);glow.position.copy(ember.position);root.add(glow);
  return {root,fog,fogMat,birds,ember,glow,t:0,last:null,flights:0};
 }
 T.Scene.prototype.onBeforeRender=function(renderer,scene,camera,geometry,material,group){
  prior?.apply(this,arguments);
  const q=window.hallEvidence;
  if(!q?.roadCenter||!camera?.isPerspectiveCamera||this.children.length<5)return;
  let s=states.get(this);
  if(!s){if(camera.position.z>-8)return;s=create(this,q);states.set(this,s);}
  const outside=camera.position.z<-8;
  s.root.visible=outside;
  if(!outside)return;
  const test=new URLSearchParams(location.search).has('genesisTest');
  const now=performance.now(),dt=s.last===null?0:Math.min(.05,(now-s.last)/1000);s.last=now;
  const stop=reduced();if(!test&&!stop)s.t+=dt;
  s.fogMat.uniforms.clock.value=s.t;
  for(let i=0;i<s.fog.length;i++){const f=s.fog[i];f.m.position.x=f.x+.5*Math.sin(s.t*.21+i);}
  for(const b of s.birds){
   if(!stop&&!test&&b.age<0&&Math.hypot(camera.position.x-b.x,camera.position.z-b.z)<5){b.age=0;s.flights++;}
   if(b.age>=0&&!stop){b.age+=dt;const a=Math.min(b.age,4);b.g.position.set(b.x+Math.sin(a*.7)*a,b.y+a*.9,b.z-a*1.4);b.g.rotation.y=.5;}
   for(const w of b.wings)w.pivot.rotation.z=w.side*(b.age>=0?Math.sin(b.age*13)*.8:-.95);
  }
  s.glow.intensity=.48+.12*Math.sin(s.t*2.1);s.ember.scale.setScalar(1+.08*Math.sin(s.t*2.1));
  window.returnXI={report:()=>({fog:s.fog.length,birds:s.birds.length,flights:s.flights,t:s.t,visible:s.root.visible}),advance:(seconds)=>{if(!test)throw Error('test only');s.t+=seconds;for(const b of s.birds){b.age=seconds;s.flights++;}},assetTier:'authored prototype, not mature scanned fauna'};
 };
})();
