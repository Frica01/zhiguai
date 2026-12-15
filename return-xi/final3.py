import pathlib,hashlib,json,re,gzip,base64,subprocess
R=pathlib.Path.cwd(); E=R/'preview-evidence'; E.mkdir(exist_ok=True)
raw=(R/'_xi_original/index.html').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
receipt=json.loads((R/'_xi_evidence/XI-build.json').read_text())
assert len(raw)==18607593 and sha(raw)==receipt['candidate_sha256']
s=raw.decode(); m=list(re.finditer(r'<script([^>]*)>(.*?)</script>',s,re.S));assert len(m)==7
scene=gzip.decompress(base64.b64decode(m[3][2])).decode()
game=gzip.decompress(base64.b64decode(m[4][2])).decode()
assert 'function detailedCrow(o)' in scene and 'function detailedWing(h,s)' in scene
# Preserve all existing event, motion and sound code. Compare II and III with query parameter.
start=scene.index(' function detailedCrow(o)')
end=scene.index('\n',scene.index(' function detailedWing(h,s)',start))
old=scene[start:end]
new=r"""
 const xiOrganic=!new URLSearchParams(location.search).has('final2');
 // Single longitudinal surface: tail root through torso, neck, cranium and beak root.
 const rings=[[-.34,.012,.012,-.012],[-.28,.055,.041,-.018],[-.19,.108,.092,-.01],[-.075,.133,.132,0],[.055,.118,.121,.015],[.15,.071,.085,.048],[.205,.078,.090,.078],[.263,.082,.085,.081],[.314,.051,.055,.075],[.346,.022,.025,.064],[.352,.001,.001,.064]];
 function loft(rings,N){const p=[],idx=[];for(const [z,w,h,y] of rings)for(let j=0;j<N;j++){const a=j*Math.PI*2/N;p.push(w*Math.cos(a),y+h*Math.sin(a),z);}for(let k=0;k<rings.length-1;k++)for(let j=0;j<N;j++){const a=k*N+j,b=k*N+(j+1)%N,c=b+N,d=a+N;idx.push(a,c,b,a,d,c);}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();return g;}
 // Interpolate the section profiles to remove polygonal transitions.
 function smoothRings(a){const out=[];for(let i=0;i<a.length-1;i++)for(let j=0;j<4;j++){const t=j/4,p=a[Math.max(0,i-1)],q=a[i],r=a[i+1],s=a[Math.min(a.length-1,i+2)];out.push(q.map((v,k)=>{const x=.5*((2*v)+(-p[k]+r[k])*t+(2*p[k]-5*v+4*r[k]-s[k])*t*t+(-p[k]+3*v-3*r[k]+s[k])*t*t*t);return k===1||k===2?Math.max(.001,x):x;}));}out.push(a[a.length-1]);return out;}
 const crowSurface=loft(smoothRings(rings),32);
 const billSurface=loft(smoothRings([[.32,.043,.032,.061],[.36,.043,.031,.062],[.42,.030,.021,.053],[.482,.001,.001,.038]]),20);
 const irisMat=new T.MeshStandardMaterial({color:0x161210,roughness:.28});
 // Curved, closed feather meshes with tapered rachis and cambered vanes.
 function vane(x0,z0,x1,z1,w,side,camber){const p=[],idx=[],dx=x1-x0,dz=z1-z0,L=Math.hypot(dx,dz),nx=-dz/L,nz=dx/L;const N=12,K=8;for(let i=0;i<=N;i++){const t=i/N,r=w*Math.pow(Math.sin(Math.PI*t),.64)+.0005;for(let j=0;j<K;j++){const a=j*2*Math.PI/K;p.push(side*(x0+dx*t+nx*r*Math.cos(a)),camber*Math.sin(Math.PI*t)+.010*Math.sin(a)*Math.sin(Math.PI*t),z0+dz*t+nz*r*Math.cos(a));}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){const a=i*K+j,b=i*K+(j+1)%K,c=b+K,d=a+K;idx.push(a,b,c,a,c,d);}if(side<0)for(let i=0;i<idx.length;i+=3){const a=idx[i];idx[i]=idx[i+1];idx[i+1]=a;}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();return g;}
 function feather(parent,x,z,tx,tz,w,side,c){const g=vane(x,z,tx,tz,w,side,c);const o=new T.Mesh(g,featherMat);parent.add(o);}
 function organicCrow(o){o.add(new T.Mesh(crowSurface,plumage));o.add(new T.Mesh(billSurface,beakMat));for(const k of [-1,1])oval(o,k*.073,.104,.271,.018,.018,.018,irisMat);for(let i=0;i<7;i++){const a=(i-3)/3;feather(o,0,-.18,a*.13,-.48+Math.abs(a)*.055,.037,1,.012);}}
 function organicWing(h,s){const core=vane(0,.035,.53,.045,.132,s,.043);h.add(new T.Mesh(core,plumage));for(let i=0;i<10;i++){const t=i/9;feather(h,.22+.32*t,.09-.05*t,.35+.45*t,-.24+.19*t,.038,s,.026);}for(let i=0;i<7;i++){const t=i/6;feather(h,.035+.37*t,.07,.12+.40*t,-.20+.04*t,.047,s,.028);}for(let i=0;i<6;i++){const t=i/5;feather(h,.04+.38*t,.11,.13+.40*t,-.035,.041,s,.048);}}
"""
# Keep the exact II mesh implementations for comparison.
new=old+new+'\n'
scene=scene[:start]+new+scene[end:]
def rep(a,b):
 global scene
 assert scene.count(a)==1,(a,scene.count(a))
 scene=scene.replace(a,b)
rep('if(returnXI2)detailedCrow(o);','if(returnXI2){if(xiOrganic)organicCrow(o);else detailedCrow(o);}')
rep('if(returnXI2)detailedWing(h,s);','if(returnXI2){if(xiOrganic)organicWing(h,s);else detailedWing(h,s);}')
# Preserve original smoke sprite positions for II; III uses irregular alpha texture and rising curl.
rep("cv.width=cv.height=64;const c=cv.getContext('2d'),g=c.createRadialGradient(32,32,1,32,32,31);g.addColorStop(0,'rgba(171,180,185,.22)');g.addColorStop(1,'rgba(171,180,185,0)');c.fillStyle=g;c.fillRect(0,0,64,64);const map=new T.CanvasTexture(cv);","""cv.width=cv.height=64;const c=cv.getContext('2d'),g=c.createRadialGradient(32,32,1,32,32,31);g.addColorStop(0,'rgba(171,180,185,.22)');g.addColorStop(1,'rgba(171,180,185,0)');c.fillStyle=g;c.fillRect(0,0,64,64);
 if(!new URLSearchParams(location.search).has('final2')){const im=c.createImageData(64,64);for(let y=0;y<64;y++)for(let x=0;x<64;x++){const i=(y*64+x)*4,u=(x-32)/32,v=(y-32)/32,r=Math.hypot(u,v),n=.65+.20*Math.sin(u*11+v*8)+.15*Math.cos(u*17-v*13);im.data[i]=175;im.data[i+1]=185;im.data[i+2]=195;im.data[i+3]=Math.round(110*Math.max(0,1-r)**1.7*n);}c.putImageData(im,0,0);}
 const map=new T.CanvasTexture(cv);""")
rep('for(let i=0;i<5;i++){const o=new T.Sprite(new T.SpriteMaterial({map,transparent:true,depthWrite:false,opacity:.5}));sh.add(o);smoke.push(o);}','for(let i=0;i<(new URLSearchParams(location.search).has("final2")?5:12);i++){const o=new T.Sprite(new T.SpriteMaterial({map,transparent:true,depthWrite:false,opacity:.5}));sh.add(o);smoke.push(o);}')
rep('const u=(i/5+((on?clock:0)*.20)%1)%1,o=smoke[i];o.position.set(.05*Math.sin(u*5+(on?clock*.7:0)),.84+u*.42,-.15+u*.12);o.scale.set(.11+u*.18,.15+u*.17,1);o.material.opacity=.50*(1-u)*level;','''const old=new URLSearchParams(location.search).has('final2'),u=(i/smoke.length+((on?clock:0)*.20)%1)%1,o=smoke[i];o.position.set(old?.05*Math.sin(u*5+(on?clock*.7:0)):(.015+.13*u*u)*Math.sin(u*8+(on?clock*.7:0)),.84+u*(old?.42:.68),-.15+u*(old?.12:.19));o.scale.set(old?.11+u*.18:.045+u*.19,old?.15+u*.17:.08+u*.25,1);o.material.rotation=old?0:.35*Math.sin(u*7);o.material.opacity=(old?.50:.90)*(1-u)*level;''')
p=E/'scene-check.js';p.write_text(scene);subprocess.run(['node','--check',str(p)],check=True);p.unlink()
enc=base64.b64encode(gzip.compress(scene.encode(),compresslevel=6,mtime=0)).decode()
s=s[:m[3].start(2)]+enc+s[m[3].end(2):]
out=R/'_site/preview/return-xi';out.mkdir(parents=True,exist_ok=True);(out/'index.html').write_text(s)
(E/'XI-build.json').write_text(json.dumps({'base_sha256':sha(raw),'candidate_sha256':sha(s.encode()),'bytes':len(s.encode()),'controller_sha256':sha(game.encode()),'fauna':'original smooth loft and closed cambered feather geometry; no external model','scope':'crow meshes and shrine smoke only'},ensure_ascii=False,indent=2))
