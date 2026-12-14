window.RebirthHero=async function(T,scene){
 const d=window.RebirthAssets,unpack=async(s,C)=>{const u=Uint8Array.from(atob(s),c=>c.charCodeAt(0));const raw=await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();return new C(raw);};
 const [p,n,uv,i]=await Promise.all([unpack(d.geometry.p,Float32Array),unpack(d.geometry.n,Float32Array),unpack(d.geometry.uv,Float32Array),unpack(d.geometry.i,Uint32Array)]);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p.slice(),3).setUsage(T.DynamicDrawUsage));g.setAttribute('normal',new T.BufferAttribute(n.slice(),3).setUsage(T.DynamicDrawUsage));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(new T.BufferAttribute(i,1));g.computeBoundingSphere();g.boundingSphere.radius+=.05;
 const map=await new T.TextureLoader().loadAsync(d.texture);map.colorSpace=T.SRGBColorSpace;map.flipY=false;
 const m=new T.MeshStandardMaterial({map,roughness:.95,metalness:0,side:T.DoubleSide});const root=new T.Group(),body=new T.Mesh(g,m);root.add(body);scene.add(root);body.receiveShadow=true;
 // Original source mesh is right-handed +Z forward; no reflection applied. 
 const w=new Float32Array(p.length/3),dw=w.slice(),clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
 for(let j=0;j<w.length;j++){const y=p[j*3+1],u=clamp((.93-y)/.75,0,1);w[j]=u*u*(3-2*u);dw[j]=u>0&&u<1?-6*u*(1-u)/.75:0;}
 let last=-1,changed=0,visible=true;
 function pose(q){root.position.set(q.x,q.y,q.z);root.rotation.y=q.yaw;root.visible=visible=q.visible;const a=q.active?Math.pow(Math.sin(Math.PI*q.phase),2)*(.6+.4*Math.sin(2*Math.PI*q.phase-.4)):0;if(Math.abs(a-last)<1e-7)return;last=a;changed=0;
 const pos=g.attributes.position.array,nor=g.attributes.normal.array;for(let j=0;j<w.length;j++){const k=j*3,z=w[j]*a,scale=1+.025*z,x=p[k],nx=n[k]/scale,nz=n[k+2],ny=n[k+1]-.025*dw[j]*a*(x*nx+nz),l=Math.hypot(nx,ny,nz)||1;pos[k]=x*scale;pos[k+1]=p[k+1];pos[k+2]=p[k+2]+.025*z;nor[k]=a?nx/l:n[k];nor[k+1]=a?ny/l:n[k+1];nor[k+2]=a?nz/l:n[k+2];if(z>1e-6)changed++;}
 g.attributes.position.needsUpdate=true;g.attributes.normal.needsUpdate=true;}
 return{pose,info:()=>({visible,triangles:i.length/3,vertices:p.length/3,texture:[map.image.width,map.image.height],deformed:changed,amplitude:last,position:root.position.toArray()})};
};