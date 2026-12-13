// Same physical world; reversible exterior presentation layer, no route/map changes.
const ghostRealm=(()=>{
 const base={sky:scene.clearColor.clone(),fog:scene.fogColor.clone(),density:scene.fogDensity,ambient:scene.ambientColor.clone(),hemi:hemi.diffuse.clone(),moon:moonlight.diffuse.clone(),soil:soil.diffuseColor.clone(),bark:bark.diffuseColor.clone(),rock:rock.diffuseColor.clone()};
 // Static geometry has already been merged by material; only the pine-needle batch is reversible.
 const canopies=scene.meshes.filter(m=>m.name==='batch '+pine.name||m.name==='pine silhouette').map(q=>({q,enabled:q.isEnabled()}));
 if(!canopies.length||canopies.some(a=>!a.q.getTotalIndices()))throw Error('missing original pine canopy batch');
 const oldMoon=scene.getMeshByName('moon');if(!oldMoon)throw Error('missing original moon');const oldMoonEnabled=oldMoon.isEnabled();
 const tx=new B.DynamicTexture('original blood moon disc',{width:256,height:256},scene,true);tx.hasAlpha=true;const ct=tx.getContext();ct.clearRect(0,0,256,256);let g=ct.createRadialGradient(112,103,8,128,128,120);g.addColorStop(0,'#f6a77d');g.addColorStop(.65,'#b94537');g.addColorStop(.92,'#821c23');g.addColorStop(1,'#410a13');ct.fillStyle=g;ct.beginPath();ct.arc(128,128,119,0,Math.PI*2);ct.fill();ct.save();ct.clip();for(let i=0;i<27;i++){ct.fillStyle='rgba(51,5,15,.11)';ct.beginPath();ct.ellipse(40+(i*73)%180,35+(i*47)%190,8+(i*19)%34,5+(i*11)%21,i*.51,0,Math.PI*2);ct.fill();}ct.restore();tx.update();
 const lunar=mat('blood moon unlit','#ffffff');lunar.diffuseTexture=tx;lunar.emissiveTexture=tx;lunar.emissiveColor=C('#f7b69f');lunar.disableLighting=true;lunar.useAlphaFromDiffuseTexture=true;lunar.alpha=0;lunar.backFaceCulling=false;
 const moon=B.MeshBuilder.CreatePlane('realm blood moon',{size:19},scene);moon.position=V(gx-10,25,19);moon.billboardMode=B.Mesh.BILLBOARDMODE_ALL;moon.material=lunar;moon.applyFog=false;moon.isPickable=false;moon.setEnabled(false);
 const fx=new B.DynamicTexture('original spectral wick',{width:64,height:128},scene,true);fx.hasAlpha=true;const fc=fx.getContext();fc.clearRect(0,0,64,128);const fg=fc.createRadialGradient(32,68,2,32,68,31);fg.addColorStop(0,'rgba(205,237,207,.85)');fg.addColorStop(.35,'rgba(100,176,157,.5)');fg.addColorStop(1,'rgba(30,70,67,0)');fc.fillStyle=fg;fc.fillRect(0,36,64,64);fx.update();
 const wick=mat('realm ghost wick','#ffffff');wick.diffuseTexture=fx;wick.emissiveTexture=fx;wick.emissiveColor=C('#91bcae');wick.disableLighting=true;wick.useAlphaFromDiffuseTexture=true;wick.alpha=0;wick.backFaceCulling=false;
 const wisps=Array.from({length:8},(_,i)=>{const zz=72+i*3.1,xx=path(zz)+(i%2?-1:1)*(3.6+(i%3)*.45),q=B.MeshBuilder.CreatePlane('realm spectral wick '+i,{width:.95,height:1.9},scene);q.position=V(xx,height(xx,zz)+1.28,zz);q.billboardMode=B.Mesh.BILLBOARDMODE_ALL;q.material=wick;q.isPickable=false;q.setEnabled(false);return {q,x:xx,z:zz,y:q.position.y};});
 let entered=false,unlocked=false,inside=false,age=0,blend=0,applied=false,events=[];
 const hall=()=>{const [hx,hy,hz]=mortuary.inspect().center;return {hx,inside:z>=105.82&&z<=112.08&&Math.abs(x-hx)<5.54,exit:z>=99&&z<105.6&&Math.abs(x-hx)<2.6};};
 function apply(v){
  scene.clearColor.copyFrom(B.Color4.Lerp(base.sky,new B.Color4(.13,.012,.025,1),v));scene.fogColor.copyFrom(B.Color3.Lerp(base.fog,new B.Color3(.21,.028,.043),v));scene.fogDensity=base.density+v*.012;
  scene.ambientColor.copyFrom(B.Color3.Lerp(base.ambient,new B.Color3(.19,.075,.083),v));hemi.diffuse.copyFrom(B.Color3.Lerp(base.hemi,C('#d47e75'),v));moonlight.diffuse.copyFrom(B.Color3.Lerp(base.moon,C('#f08970'),v));soil.diffuseColor.copyFrom(B.Color3.Lerp(base.soil,C('#99605c'),v));bark.diffuseColor.copyFrom(B.Color3.Lerp(base.bark,C('#292129'),v));rock.diffuseColor.copyFrom(B.Color3.Lerp(base.rock,C('#5b353b'),v));
  for(const a of canopies)a.q.setEnabled(v>.48?false:a.enabled);
  oldMoon.setEnabled(v>.48?false:oldMoonEnabled);moon.setEnabled(v>.005);lunar.alpha=v*.87;wick.alpha=v*.68;for(let i=0;i<wisps.length;i++){const a=wisps[i];a.q.setEnabled(v>.005);a.q.position.y=a.y+v*.13*Math.sin(age*1.5+i);}
 }
 function restore(){if(applied){apply(0);applied=false;}blend=0;}
 function step(dt){if(dt<=0)return;const h=hall();inside=h.inside;
  if(roadStory.inspect().chapterComplete){restore();return;}
  if(inside&&!entered){entered=true;events.push({kind:'entered',x,z});}
  if(entered&&!unlocked&&h.exit){unlocked=true;events.push({kind:'crossed',x,z});}
  if(!unlocked)return;age+=dt;const target=inside?0:1;
  blend=clamp(blend+(target>blend?1:-1)*Math.min(Math.abs(target-blend),dt/2.8),0,1);
  if(blend>0){apply(blend*blend*(3-2*blend));applied=true;}else restore();
 }
 function reset(){restore();entered=unlocked=inside=false;age=0;events=[];}
 function inspect(){return {entered,unlocked,inside,blend,applied,events:events.slice(),sky:scene.clearColor.asArray(),fog:scene.fogColor.asArray(),density:scene.fogDensity,canopies:canopies.length,canopyBatches:canopies.map(a=>({name:a.q.name,triangles:a.q.getTotalIndices()/3,enabled:a.q.isEnabled()})),hidden:canopies.filter(a=>!a.q.isEnabled()).length,originalMoon:oldMoon.isEnabled(),moon:moon.isEnabled(),wisps:wisps.filter(a=>a.q.isEnabled()).length,triangles:moon.getTotalIndices()/3+wisps.reduce((s,a)=>s+a.q.getTotalIndices()/3,0)};}
 return {step,reset,inspect};
})();