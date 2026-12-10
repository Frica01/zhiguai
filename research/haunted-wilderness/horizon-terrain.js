// HORIZON I: same 384 terrain and 384 distant-forest triangles, visual only.
 const rings=[10.7,23,48,93,160],N=48,points=[],faces=[];
 const heights=[-.008,-.035,2.2,15,12];
 for(let k=0;k<5;k++)for(let j=0;j<N;j++){
  const a=j*2*Math.PI/N;
  const rad=rings[k]+(k===0||k===4?0:rings[k]*(.065*Math.sin(3*a+k*.8)+.035*Math.sin(7*a-k*.7)));
  const y=k===0?-.008:k===1?-.035+.025*Math.sin(3*a+.7)+.015*Math.sin(7*a):heights[k]+[0,0,2.2,11,9][k]*(.62*Math.sin(3*a+k*.8)+.38*Math.sin(5*a-k*.6))+.7*k*Math.sin(9*a+.5*k);
  points.push([rad*Math.cos(a),y,rad*Math.sin(a)]);
 }
 for(let k=0;k<4;k++)for(let j=0;j<N;j++){const a=k*N+j,b=k*N+(j+1)%N;faces.push(a,a+N,b,b,a+N,b+N);}
 const normals=[];
 for(let k=0;k<5;k++)for(let j=0;j<N;j++){
  const t=V(...points[k*N+(j+1)%N]).subtract(V(...points[k*N+(j+N-1)%N]));
  const r=V(...points[Math.min(4,k+1)*N+j]).subtract(V(...points[Math.max(0,k-1)*N+j]));
  normals.push(...B.Vector3.Cross(t,r).normalize().asArray());
 }
 const palette=['#586169','#586169','#485967','#374b5e','#34495c'].map(C);
 const earth=mat('horizon shared earth','#ffffff');earth.specularColor=B.Color3.Black();earth.backFaceCulling=false;
 const grain=new B.Texture(HORIZON_GRAIN,scene,false,false,B.Texture.TRILINEAR_SAMPLINGMODE);grain.wrapU=grain.wrapV=B.Texture.WRAP_ADDRESSMODE;earth.diffuseTexture=grain;
 for(let k=0;k<4;k++){
  const p=[],ix=[],n=[],uv=[],colors=[];
  for(let q=0;q<2;q++)for(let j=0;j<N;j++){const idx=(k+q)*N+j,pt=points[idx],c=palette[k+q];p.push(...pt);n.push(...normals.slice(idx*3,idx*3+3));uv.push(pt[0]/8.5,pt[2]/8.5);const shade=k+q<2?1:.97+.03*Math.sin(j*2.399963+k+q);colors.push(c.r*shade,c.g*shade,c.b*shade,1);}
  for(let j=0;j<N;j++){const next=(j+1)%N;ix.push(j,N+j,next,next,N+j,N+next);}
  const o=new B.Mesh('moon wild terrain band '+k,scene),d=new B.VertexData();d.positions=p;d.indices=ix;d.normals=n;d.uvs=uv;d.colors=colors;d.applyToMesh(o);finish(o,0,0,0,earth,null,false);o.receiveShadows=false;
 }
 function groundAt(x,z){
  for(let i=0;i<faces.length;i+=3){
   const a=points[faces[i]],b=points[faces[i+1]],c=points[faces[i+2]],u=b[0]-a[0],v=b[2]-a[2],w=c[0]-a[0],q=c[2]-a[2],det=u*q-v*w;
   if(Math.abs(det)<1e-9)continue;
   const s=((x-a[0])*q-(z-a[2])*w)/det,t=(u*(z-a[2])-v*(x-a[0]))/det;
   if(s>=-1e-6&&t>=-1e-6&&s+t<=1+1e-6)return a[1]+s*(b[1]-a[1])+t*(c[1]-a[1]);
  }
  throw Error('horizon tree outside terrain');
 }
 const p=[],ix=[],roots=[];
 for(let j=0;j<96;j++){
  const cluster=j%8,row=Math.floor(j/8),a=cluster*Math.PI/4+.15*Math.sin(cluster*2.4)+(row-5.5)*.041+.018*Math.sin(j*7.13),rad=(cluster%2?42:25)+row*2.65+6*Math.sin(j*1.618),x=rad*Math.cos(a),z=rad*Math.sin(a),h=2.7+(j%7)*.49+(rad>45?1.2:0);
  const y=groundAt(x,z)-.025,b=p.length/3,lean=.28*Math.sin(j*1.7),side=j%2?1:-1;
  roots.push([x,y,z,groundAt(x,z)]);
  p.push(x-.14,y,z,x+.14,y,z,x+lean,y+h,z,x,y,z-.14,x,y,z+.14,x,y+h,z+lean,x,y+h*.39,z,x+side*.92,y+h*.79,z+.25,x+side*.24,y+h*.51,z,x,y+h*.56,z,x-side*.73,y+h*.94,z-.45,x-side*.18,y+h*.64,z-.12);
  ix.push(b,b+1,b+2,b+3,b+4,b+5,b+6,b+7,b+8,b+9,b+10,b+11);
 }
 const silhouette=mat('moon wild distant pines','#24313d');silhouette.backFaceCulling=false;const far=mesh('moon wild distant forest',p,ix,silhouette);shadow.removeShadowCaster(far);far.receiveShadows=false;
 const dress=hauntedDress();
 // Shared world-space ground UVs preserve the path and collision geometry.
 const ground=scene.getMeshByName('diorama ground');
 if(ground){ground.computeWorldMatrix(true);const xyz=ground.getVerticesData(B.VertexBuffer.PositionKind),uv=[];for(let i=0;i<xyz.length;i+=3){const v=B.Vector3.TransformCoordinates(V(xyz[i],xyz[i+1],xyz[i+2]),ground.getWorldMatrix());uv.push(v.x/8.5,v.z/8.5);}ground.setVerticesData(B.VertexBuffer.UVKind,uv);ground.material.diffuseColor=C('#586169');ground.material.specularColor=B.Color3.Black();ground.material.diffuseTexture=grain;}
 const path=scene.getMeshByName('path slab');if(path){path.material.diffuseColor=C('#81858a');path.material.specularColor=B.Color3.Black();}
 dress.horizon={terrainFaces:faces.length/3,forestFaces:ix.length/3,roots,extent:320};
