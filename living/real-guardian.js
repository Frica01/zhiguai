// Source-study original low-poly reconstruction; not a scan or an exact replica.
// Met 1979.438, Northern Wei/Northern Qi painted earthenware tomb guardian.
// Static intersecting closed loft components, compact allocation; local +Z faces forward.
const GUARDIAN_SOURCE='MET-1979.438';
// Approved original hybrid GLB, exactly rebuilt and hash locked by prepare.py.
function guardianBuild(){
 const root=group('real-source tomb guardian',3.15,0,5.75);
 const A=GUARDIAN_ASSET;const arr=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new Float32Array(u.buffer)};
 const o=new B.Mesh('MET1979.438 hybrid ceramic',scene),d=new B.VertexData();d.positions=arr(A.positions);d.normals=arr(A.normals);d.uvs=arr(A.uv);d.indices=Array.from({length:3000},(_,i)=>i);d.applyToMesh(o);
 const material=new B.PBRMaterial('MET1979.438 photo ceramic',scene);material.albedoColor=B.Color3.White();material.roughness=.88;material.metallic=0;material.emissiveColor=C('#000000');
 // No mipmaps for this small triangle atlas: retain tile gutters, avoid deep-mip cross-tile bleed.
 material.albedoTexture=new B.Texture(A.albedo,scene,true,false,B.Texture.BILINEAR_SAMPLINGMODE);
 material.emissiveTexture=new B.Texture(A.eye,scene,true,false,B.Texture.BILINEAR_SAMPLINGMODE);
 material.emissiveTexture.gammaSpace=false;finish(o,0,0,0,material,root);
 registerInteractable({id:'lore:real-guardian',label:'镇墓兽',position:()=>root.position,radius:2.08,onObserve:()=>{const fresh=discoverLore('real-guardian');selectedLore='real-guardian';openLore();return fresh;}});
 return {root,parts:[o],eyeMat:material,glow:0,saved:null};
}
function guardianStep(g,gust){if(!g)return;g.glow=gust<1e-12?0:.7*gust;g.eyeMat.emissiveColor=C('#d66a32').scale(g.glow);}
function guardianInspect(g){
 if(!g)return null;const bounds=[];let triangles=0,finite=true,validIndices=true,nondegenerate=true;
 for(const m of g.parts){m.computeWorldMatrix(true);const v=m.getVerticesData(B.VertexBuffer.PositionKind),ix=m.getIndices();triangles+=ix.length/3;
  finite=finite&&Array.from(v).every(Number.isFinite);validIndices=validIndices&&Array.from(ix).every(i=>Number.isInteger(i)&&i>=0&&i<v.length/3);
  for(let j=0;j<ix.length;j+=3){const a=B.Vector3.FromArray(v,ix[j]*3),b=B.Vector3.FromArray(v,ix[j+1]*3),c=B.Vector3.FromArray(v,ix[j+2]*3);if(B.Vector3.Cross(b.subtract(a),c.subtract(a)).lengthSquared()<1e-15)nondegenerate=false;}
  const b=m.getBoundingInfo().boundingBox;bounds.push({name:m.name,min:b.minimumWorld.asArray(),max:b.maximumWorld.asArray()});}
 return {source:GUARDIAN_SOURCE,triangles,meshes:g.parts.length,finite,validIndices,nondegenerate,bounds,root:g.root.position.asArray(),glow:g.glow,emissive:g.eyeMat.emissiveColor.asArray(),asset:GUARDIAN_ASSET.glbSha,textureReady:g.eyeMat.albedoTexture.isReady()&&g.eyeMat.emissiveTexture.isReady(),textureSize:g.eyeMat.albedoTexture.getSize(),uvCount:g.parts[0].getVerticesData(B.VertexBuffer.UVKind).length};
}
// QA camera only: no new player controls and no simulation advancement.
function guardianDetail(view){const g=moonWild?.guardian;if(!g)return false;
 if(view==='restore'){if(!g.saved)return false;cam.target=g.saved.target;cam.alpha=g.saved.alpha;cam.beta=g.saved.beta;cam.lowerRadiusLimit=g.saved.limit;cam.radius=g.saved.radius;g.saved=null;return true;}
 if(!g.saved)g.saved={target:cam.target.clone(),alpha:cam.alpha,beta:cam.beta,radius:cam.radius,limit:cam.lowerRadiusLimit};
 cam.target=g.root.position.add(V(0,.65,0));cam.lowerRadiusLimit=1.5;cam.alpha=view==='front'?3*Math.PI/4:Math.PI/4;cam.beta=1.32;cam.radius=2.45;return true;
}
