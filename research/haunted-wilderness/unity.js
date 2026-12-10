// UNITY I — shared surface language. First chapter only; original positions, indices, and physics unchanged.
function hauntedUnity(grain){
 const count=()=>scene.meshes.reduce((n,m)=>n+(m.getTotalIndices?.()||0)/3,0);
 const before=count(),rows=[];
 const bark=new B.Texture(HAUNTED_STATIC.tree.image,scene,false,false,B.Texture.TRILINEAR_SAMPLINGMODE);
 bark.wrapU=bark.wrapV=B.Texture.WRAP_ADDRESSMODE;
 const steles=scene.meshes.filter(m=>m.name==='haunted weathered stele');
 if(steles.length!==9)throw Error('unity stone baseline');
 const rock=steles[0].material.diffuseTexture;rock.wrapU=rock.wrapV=B.Texture.WRAP_ADDRESSMODE;
 function finishMaterial(m,t,color){
  m.diffuseTexture=t;m.diffuseColor=C(color);m.specularColor=B.Color3.Black();
 }
 // Face-axis projection on existing flat-shaded branches and masonry; no new mesh or index.
 function project(m,sx,sy,sz,world=false){
  const p=m.getVerticesData(B.VertexBuffer.PositionKind),n=m.getVerticesData(B.VertexBuffer.NormalKind),uv=[];
  m.computeWorldMatrix(true);
  for(let i=0;i<p.length;i+=3){
   const v=world?B.Vector3.TransformCoordinates(V(p[i],p[i+1],p[i+2]),m.getWorldMatrix()):V(p[i],p[i+1],p[i+2]);
   const x=Math.abs(n[i]),y=Math.abs(n[i+1]),z=Math.abs(n[i+2]);
   if(y>=x&&y>=z)uv.push(v.x/sx,v.z/sz);
   else if(x>=z)uv.push(v.z/sz,1-v.y/sy);
   else uv.push(v.x/sx,1-v.y/sy);
  }
  if(uv.length!==p.length/3*2||!uv.every(Number.isFinite))throw Error('unity invalid UV');
  m.setVerticesData(B.VertexBuffer.UVKind,uv);
 }
 function record(m,kind){rows.push({name:m.name,kind,triangles:m.getTotalIndices()/3});}
 for(const m of scene.meshes.filter(m=>m.name==='haunted tapered branch tree')){
  finishMaterial(m.material,bark,'#a5a7a6');project(m,.58,1.75,.58);record(m,'bark');
 }
 for(const m of steles){finishMaterial(m.material,rock,'#b1b6b8');project(m,1.02,1.35,1.02);record(m,'stone');}
 for(const m of scene.meshes.filter(m=>m.name==='stele pedestal'||m.name==='path slab')){
  // Pedestal shared with original removed stele material; path shared within chapter only.
  finishMaterial(m.material,rock,m.name==='path slab'?'#9ca2a3':'#a0a4a6');
  project(m,1.15,1.15,1.15);record(m,'stone');
 }
 for(const m of scene.meshes.filter(m=>m.name==='mound')){
  finishMaterial(m.material,grain,'#636b70');m.computeWorldMatrix(true);
  const p=m.getVerticesData(B.VertexBuffer.PositionKind),uv=[],colors=[];
  for(let i=0;i<p.length;i+=3){
   const v=B.Vector3.TransformCoordinates(V(p[i],p[i+1],p[i+2]),m.getWorldMatrix());
   uv.push(v.x/2.6,v.z/2.6);
   const t=Math.max(0,Math.min(1,(p[i+1]+.5)));
   const a=.75+.25*t;colors.push(a,a,a,1);
  }
  m.setVerticesData(B.VertexBuffer.UVKind,uv);m.setVerticesData(B.VertexBuffer.ColorKind,colors);
  record(m,'soil');
 }
 const expected={bark:11,stone:33,soil:9};
 for(const k of Object.keys(expected))if(rows.filter(r=>r.kind===k).length!==expected[k])throw Error('unity surface count '+k);
 if(count()!==before)throw Error('unity altered triangle budget');
 return {surfaces:rows,counts:expected,triangles:before};
}
const HAUNTED_NOTES=Object.freeze({
 'coffin-custom':'棺盖落定之后，荒山又恢复了寂静。是谁把你留在这里？棺木没有回答。',
 'foxfire':'青光在坟间浮动，似乎并不急着引你前往何处。也许只是夜风，也许有人尚未离去。',
 'rooster':'鸡鸣是黑夜将尽的消息。小僵尸第一次听见它时，竟不知道自己该欢喜，还是该躲避。',
 'real-guardian':'风吹过枯枝，石像始终守在原处。你回头时，那双眼睛仿佛仍望着来路。究竟是月光，还是别的什么？'
});
