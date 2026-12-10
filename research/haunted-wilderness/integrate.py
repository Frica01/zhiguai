"""Rebuild the two reviewed static models from exact prior inputs; patch exact validated built preview.
No new inference, no source photo downloads, no change to original audio or geometry gates."""
from pathlib import Path
import json,hashlib,base64,io,wave,array,math,re,shutil
import numpy as np,cv2,trimesh,vtk
from PIL import Image,ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
E=Path('haunted-integration-evidence');E.mkdir(exist_ok=True)
SITE=Path('docs');P=Path('_base_site')
sha_b=lambda b:hashlib.sha256(b).hexdigest()
sha=lambda p:sha_b(Path(p).read_bytes())
def expect(p,h):assert sha(p)==h,(str(p),sha(p),h)
def dump(p,o):Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
BASE={'manifest.json':'3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92','index.html':'25b22b3ae6a550cd42213fb288ea471eca1f546ae91bfbf2b40e7101cbdf5797','sw.js':'8081652ad2f8e877ceade454ec698f29dc9aec279aaa28eb4eaa0d9ffb3e5294','assets/babylon-9.38.1.d7d3bb93f01d.js':'d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c','assets/game.35b8da95e623.js':'35b8da95e623cc1617f103fff518dd1fa3cf69e4aa50e6586aa24adb01ac9456','assets/rock.dc7460e71263.js':'dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3','assets/boot.6645d9fdde3f.js':'6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282'}
assert {p.relative_to(P).as_posix():sha(p) for p in P.rglob('*') if p.is_file()}==BASE
C=Path('_crow');T=Path('_source/dead-tree');S=Path('_photo/stele');A=Path('_voice')
expect(C/'crow-raw.glb','8a6c896a3d89604a2fabe415f7f46f432b67dd7c040770bbd001fa0a095eeb09')
expect(C/'crow-input.png','36348e446173458d91601b16362e7741cf44b5270ed2ea0e405375a9c320cb55')
expect(T/'original.bin','878db100fea488f67c2491caf30da23ec4fa8987f04bc8e52a1805225a3cbfe3')
expect(T/'reference.jpg','d6b49eab9f3fa0a581a218a04c498e968eb8c823b87f6e7db5aaffc566ef5edf')
expect(S/'original.bin','243076f44e34441721a72bde15307280f10c3e7cf306d3a3ceb64a1ed82d6509')
expect(S/'reference.jpg','64382db98e3d3ac33c3327d5a1e0757bf217dc4345b8cd9cd32ac816a0d04711')
assert json.loads((T/'metadata.json').read_text())['query']['pages'][0]['imageinfo'][0]['extmetadata']['LicenseShortName']['value']=='CC0'
assert json.loads((Path('_photo/crow/metadata.json')).read_text())['query']['pages'][0]['imageinfo'][0]['extmetadata']['LicenseShortName']['value']=='CC0'
assert json.loads((S/'metadata.json').read_text())['isPublicDomain'] is True
assert json.loads((A/'blind-key.json').read_text())['2']==1
expect(A/'raw-1.wav','1ac6314216d32400eb8ae1cde1b256349d4a79ea4928261ce7c1c3aa596a08b0')
expect(A/'sample-2.wav','966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc')
voice=(A/'sample-2.wav').read_bytes()
with wave.open(io.BytesIO(voice),'rb') as w:
 assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,24000)
 duration=w.getnframes()/w.getframerate();pcm=array.array('h',w.readframes(w.getnframes()))
assert duration==9.92
peak=max(map(abs,pcm))/32768;rms=math.sqrt(sum(x*x for x in pcm)/len(pcm))/32768;assert peak<.9 and .035<rms<.18
# Exact earlier 400-face VTK volume-preserving decimation and color interpolation.
m=trimesh.load(C/'crow-raw.glb',force='mesh',process=False)
pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.ascontiguousarray(m.vertices),deep=True))
cells=vtk.vtkCellArray();cells.SetCells(len(m.faces),numpy_to_vtkIdTypeArray(np.c_[np.full(len(m.faces),3),m.faces].astype(np.int64).ravel(),deep=True))
poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells)
d=vtk.vtkQuadricDecimation();d.SetInputData(poly);d.SetTargetReduction(1-400/len(m.faces));d.VolumePreservationOn();d.Update();o=d.GetOutput()
v=vtk_to_numpy(o.GetPoints().GetData()).copy();f=vtk_to_numpy(o.GetPolys().GetData()).reshape(-1,4)[:,1:].copy();l=trimesh.Trimesh(v,f,process=True)
if l.volume<0:l.invert()
dist,idx=cKDTree(m.vertices).query(l.vertices,k=3);ww=1/np.maximum(dist,1e-7);ww/=ww.sum(1)[:,None];l.visual.vertex_colors=np.round((m.visual.vertex_colors[idx]*ww[:,:,None]).sum(1)).astype(np.uint8)
assert len(l.faces)==400 and l.is_watertight and l.is_winding_consistent and len(l.split(only_watertight=False))==1
q=E/'crow-quadric-400.glb';q.write_bytes(l.export(file_type='glb'));expect(q,'162db8b5d57351b58dbd4490507dfee5d6b24b08b21697a2a4168f85ad90e087')
m=trimesh.load(q,force='mesh',process=False);v=m.vertices.copy();f=m.faces.copy();norm=m.vertex_normals.copy();src=np.array(Image.open(C/'crow-input.png').convert('RGB'));H,W=src.shape[:2];mask=np.max(np.abs(src.astype(int)-128),axis=-1)>5
n,l,stats,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8));mask=l==1+np.argmax(stats[1:,4]);small=cv2.resize(mask.astype(np.uint8),(128,128),interpolation=cv2.INTER_NEAREST)>0;ys,xs=np.where(small);mid=np.array([(xs.min()+xs.max())/2,(ys.min()+ys.max())/2]);ext=np.array([np.ptp(xs)+1,np.ptp(ys)+1])
p=np.array([-1.6368143606733152,-1.3984017135743667,-.12913446256874045,.9859241776268165,-.4367612329915728,-.21071068848057736])
a,e,roll=np.deg2rad(p[:3]);d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);r=np.array([-np.sin(a),np.cos(a),0]);u=np.cross(d,r);rr=r*np.cos(roll)+u*np.sin(roll);uu=-r*np.sin(roll)+u*np.cos(roll);xy=np.c_[v@rr,-v@uu];lo=xy.min(0);hi=xy.max(0);s=min(ext/(hi-lo))*p[3];xy=((xy-(lo+hi)/2)*s+mid+p[4:6])*4;z=v@d
D=np.full((H,W),-1e9)
for t in f:
 a=xy[t];lo=np.maximum(np.floor(a.min(0)).astype(int),0);hi=np.minimum(np.ceil(a.max(0)).astype(int)+1,[W,H])
 if np.any(hi<=lo):continue
 x,y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);b,c=a[1]-a[0],a[2]-a[0];det=b[0]*c[1]-b[1]*c[0]
 if abs(det)<1e-12:continue
 q=x-a[0,0];r=y-a[0,1];b1=(q*c[1]-r*c[0])/det;b2=(b[0]*r-b[1]*q)/det;ww=np.stack([1-b1-b2,b1,b2],-1);zz=ww@z[t];s=np.s_[lo[1]:hi[1],lo[0]:hi[0]];ok=(ww.min(-1)>=-1e-6)&(zz>D[s]);D[s][ok]=zz[ok]
mat=np.linalg.lstsq(np.c_[v,np.ones(len(v))],xy,rcond=None)[0];dt=distance_transform_edt(mask);size=1024;tile=40;tiles=size//tile;atlas=np.zeros((size,size,3),np.uint8);uv=np.zeros((len(f)*3,2));pts=np.array([[5.5,5.5],[34.5,5.5],[5.5,34.5]])
yy,xx=np.mgrid[0:tile,0:tile];b1=(xx+.5-5.5)/29;b2=(yy+.5-5.5)/29;weights=np.stack([1-b1-b2,b1,b2],-1);inside=weights.min(-1)>=-1e-8;weights=np.maximum(weights,0);weights/=weights.sum(-1,keepdims=True);weights=weights.reshape(-1,3);colors=m.visual.vertex_colors[:,:3].astype(float)
for j,t in enumerate(f):
 pos=weights@v[t];n=weights@norm[t];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);q=np.c_[pos,np.ones(len(pos))]@mat;xi=np.clip(np.floor(q[:,0]).astype(int),0,W-1);yi=np.clip(np.floor(q[:,1]).astype(int),0,H-1);depth=pos@d;vis=(D[yi,xi]>-1e8)&(np.abs(D[yi,xi]-depth)<.023);ok=(q[:,0]>=0)&(q[:,0]<W)&(q[:,1]>=0)&(q[:,1]<H);face=np.clip(n@d,0,1);edge=np.clip((dt[yi,xi]-1.5)/4,0,1);conf=np.clip(face**1.4*vis*edge*ok/.65,0,1)*.92;col=cv2.remap(src,q[:,0].astype(np.float32).reshape(-1,1),q[:,1].astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3).astype(float)
 base=weights@colors[t];gray=base.mean(1,keepdims=True);base=.40*base+.60*gray*np.array([.92,.96,1.05]);rgb=np.clip(base*(1-conf[:,None])+col*conf[:,None],0,255);x=(j%tiles)*tile;y=(j//tiles)*tile;atlas[y:y+tile,x:x+tile]=rgb.reshape(tile,tile,3).astype(np.uint8);uv[j*3:j*3+3]=np.c_[(pts[:,0]+x)/size,1-(pts[:,1]+y)/size]
tex=Image.fromarray(atlas);tex.save(E/'crow-albedo.png');out=trimesh.Trimesh(vertices=v[f].reshape(-1,3),faces=np.arange(len(f)*3).reshape(-1,3),vertex_normals=norm[f].reshape(-1,3),visual=TextureVisuals(uv=uv,material=PBRMaterial(name='Single photograph projected crow',baseColorTexture=tex,roughnessFactor=.88,metallicFactor=0.)),process=False)
crow=E/'crow-hybrid-400.glb';crow.write_bytes(out.export(file_type='glb'));expect(crow,'0636a42c3edd1d0b58e350663c11e2e8b10bd7368d363466f79d44d48dad54ef')
# Reviewed 148-face tree, actual traced image-space branches and authored depth.
paths=[
[(374,535,0,.049),(370,473,0,.043),(357,417,.01,.036),(350,365,.02,.027),(359,313,.01,.019),(351,270,.02,.013),(339,214,.02,.006),(325,154,.03,.0015)],
[(370,474,0,.032),(398,421,-.025,.029),(418,363,-.045,.021),(433,308,-.055,.016),(453,257,-.062,.009),(466,202,-.07,.004),(493,144,-.09,.0015)],
[(357,417,.01,.023),(315,393,.04,.018),(273,367,.06,.012),(224,330,.07,.008),(182,296,.07,.003),(151,259,.08,.0015)],
[(350,365,.02,.021),(322,326,-.035,.016),(287,289,-.055,.012),(253,256,-.07,.006),(216,203,-.08,.003),(193,158,-.095,.0015)],
[(359,313,.01,.014),(386,262,.055,.012),(399,214,.075,.007),(400,151,.08,.003),(415,95,.095,.0015)],
[(398,421,-.025,.018),(437,396,.02,.015),(488,375,.045,.010),(541,351,.06,.007),(594,319,.07,.004),(640,280,.09,.0015)],
[(418,363,-.045,.016),(463,327,-.03,.013),(508,305,-.04,.008),(548,266,-.05,.005),(590,235,-.06,.0015)],
[(433,308,-.055,.012),(427,257,-.095,.009),(430,205,-.12,.005),(448,160,-.14,.0015)]]
H=7.0;px=452.;im=Image.open(T/'reference.jpg').convert('RGB');assert im.size==(800,600);crop=im.crop((365,456,378,490)).resize((128,256),Image.Resampling.LANCZOS);a=np.asarray(crop).astype(float);gray=a.mean(2,keepdims=True);a=.25*a+.75*gray*np.array([.96,.99,1.04]);tex=Image.fromarray(np.clip(a,0,255).astype(np.uint8));tex.save(E/'tree-bark.png')
vv=[];ff=[];uv=[]
for j,path in enumerate(paths):
 points=[p for k,p in enumerate(path) if k%2==0 or k==len(path)-1]
 c=np.array([[(x-374)*H/px,(535-y)*H/px,z*H] for x,y,z,r in points]);rad=np.array([r*H for x,y,z,r in points]);n=3;start=len(vv);length=0
 for i,cp in enumerate(c):
  tangent=c[min(i+1,len(c)-1)]-c[max(0,i-1)];tangent/=np.linalg.norm(tangent);axis=np.array([0,0,1.]);s=np.cross(tangent,axis);s/=max(np.linalg.norm(s),1e-12);up=np.cross(tangent,s)
  if i:length+=np.linalg.norm(c[i]-c[i-1])
  for k in range(n+1):
   th=2*np.pi*k/n;v=cp+rad[i]*(np.cos(th)*s+np.sin(th)*up);vv.append(v);uv.append([k/n,length/(H*.38)])
 for i in range(len(c)-1):
  for k in range(n):
   a=start+i*(n+1)+k;b=a+1;d=a+n+1;e=d+1;ff.extend([[a,b,d],[b,e,d]])
 for k in range(1,n-1):
  ff.append([start,start+k+1,start+k]);e=start+(len(c)-1)*(n+1);ff.append([e,e+k,e+k+1])
m=trimesh.Trimesh(vertices=np.array(vv),faces=np.array(ff),process=False,visual=TextureVisuals(uv=np.array(uv),material=PBRMaterial(name='CC0 source bark',baseColorTexture=tex,roughnessFactor=1.,metallicFactor=0.)))
tree=E/'tree-photo-mid.glb';tree.write_bytes(m.export(file_type='glb'));expect(tree,'a2e5a47a08889aafadc2a161ef7ae905316418f0004f6e89132f7a2bfb802768')
# Same runtime conversion as the previous local NullEngine-tested derivative.
def b64(b):return base64.b64encode(b).decode('ascii')
def data(a,dtype='<f4'):return b64(np.ascontiguousarray(a,dtype=dtype).tobytes())
def jpg(im):
 b=io.BytesIO();im.convert('RGB').save(b,'JPEG',quality=92,subsampling=0,optimize=True);return 'data:image/jpeg;base64,'+b64(b.getvalue())
assets={};receipts={}
for name,path,target in [('tree',tree,148),('crow',crow,400)]:
 m=trimesh.load(path,force='mesh',process=False);assert len(m.faces)==target and m.is_winding_consistent and m.area_faces.min()>1e-12
 v=m.vertices.copy();n=m.vertex_normals.copy();uv=m.visual.uv.copy();uv[:,1]=1-uv[:,1]
 if name=='tree':
  scale=4.95/(v[:,1].max()-v[:,1].min());base_y=v[:,1].min();v[:,1]-=base_y;v*=scale
  # Select the outward, sloping lateral branch, not the near-vertical fork.
  # At 60% of traced segment (398,421)->(488,375), intersect actual triangles.
  t=.60;px=398+90*t;py=421-46*t;pz=-.025+.07*t
  branch_point=np.array([(px-374)*7/452*scale,((535-py)*7/452-base_y)*scale,pz*7*scale])
  hits=[]
  for i,tri in enumerate(v[m.faces]):
   a=tri[:,[0,2]];M=np.array([a[1]-a[0],a[2]-a[0]]).T
   if abs(np.linalg.det(M))<1e-10:continue
   b,c=np.linalg.solve(M,branch_point[[0,2]]-a[0])
   if b>=-1e-5 and c>=-1e-5 and b+c<=1+1e-5:hits.append((float(np.dot([1-b-c,b,c],tri[:,1])),i))
  top,face=max(hits);assert face in range(102,108) and 0<top-branch_point[1]<.09
  # Parent creation adds .015, offset it to place the foot pivot 4mm above actual branch surface.
  perch=[float(branch_point[0]),top+.004-.015,float(branch_point[2])]
  dump(E/'branch-contact.json',{'face':face,'segment_t':t,'surface_y':top,'root_y':top+.004,'pivot_gap':.004,'surface_xz':branch_point[[0,2]].tolist(),'note':'Local branch surface and pivot only; both claws and orientation require visual review.'})
 else:
  rot=np.array([[1,0,0],[0,0,-1],[0,1,0]]);assert np.linalg.det(rot)>0
  v=v@rot;n=n@rot;y=v[:,1].min();foot=v[v[:,1]<=y+.04];pivot=np.array([np.median(foot[:,0]),y,np.median(foot[:,2])]);v=(v-pivot)*(.37/np.ptp(v[:,1]))
 assets[name]={'positions':data(v),'normals':data(n),'uv':data(uv),'indices':data(m.faces.ravel(),'<u2'),'image':jpg(m.visual.material.baseColorTexture),'sha':sha(path),'faces':target}
 receipts[name]={'source_sha256':sha(path),'triangles':target,'runtime_bounds':[v.min(0).tolist(),v.max(0).tolist()],'positions_sha256':sha_b(np.asarray(v,dtype='<f4').tobytes())}
assert receipts['tree']['positions_sha256']=='36823db383cfc076b5651f2902b2d50dce315435921e134d2300a22aa1154766'
assert receipts['crow']['positions_sha256']=='6572216a5caefc3cad7c83be0ad2e348a39551b97d40e9235ea303966a1a9dc6'
# Use a square real-stone sample; suppress legible historical inscription, not copy it to fictional graves.
stone=Image.open(S/'reference.jpg').convert('RGB').crop((180,65,620,505)).filter(ImageFilter.GaussianBlur(5)).resize((256,256),Image.Resampling.LANCZOS)
rgb=np.asarray(stone).astype(float);gray=rgb.mean(2,keepdims=True);canvas=Image.fromarray(np.clip((.35*rgb+.65*gray)*1.15+9,0,255).astype(np.uint8))
canvas.save(E/'stone-source-swatch.jpg',quality=92);assets['stone']=jpg(canvas);assets['perch']=perch
assert assets['tree']['faces']==148 and assets['crow']['faces']==400 and all(isinstance(assets[k]['faces'],int) for k in ('tree','crow'))
js='const HAUNTED_STATIC='+json.dumps(assets,separators=(',',':'))+';\n'+'''function hauntedPhotoMesh(key,label,parent){
 const a=HAUNTED_STATIC[key],decode=(s,T)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)};
 const mesh=new B.Mesh(label,scene),d=new B.VertexData();d.positions=decode(a.positions,Float32Array);d.normals=decode(a.normals,Float32Array);d.uvs=decode(a.uv,Float32Array);d.indices=decode(a.indices,Uint16Array);d.applyToMesh(mesh);
 const mat=new B.PBRMaterial(label+' material',scene);mat.albedoColor=B.Color3.White();mat.roughness=.94;mat.metallic=0;mat.albedoTexture=new B.Texture(a.image,scene,true,false,B.Texture.BILINEAR_SAMPLINGMODE);return finish(mesh,0,0,0,mat,parent);
}
'''
if SITE.exists():shutil.rmtree(SITE)
shutil.copytree(P,SITE)
old=SITE/'assets/game.35b8da95e623.js';s=old.read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,a[:80]
 s=s.replace(a,b)
rep('function hauntedDress(){',js+'function hauntedDress(){')
rep("const m=mesh('haunted tapered branch tree',P,I,wood,node);newFaces+=m.getTotalIndices()/3;","const m=j===0?hauntedPhotoMesh('tree','photo traced ancient tree',node):mesh('haunted tapered branch tree',P,I,wood,node);if(j===0)rest=HAUNTED_STATIC.perch.slice();newFaces+=m.getTotalIndices()/3;")
rep("const o=mesh('perched crow body',","const o=j===0?hauntedPhotoMesh('crow','photo reconstructed perched crow',p):mesh('perched crow body',")
rep("const m=mesh('haunted weathered stele',P,I,stone,node);m.rotation.z=(j%3-1)*.075;newFaces+=m.getTotalIndices()/3;","""const m=mesh('haunted weathered stele',P,I,stone,node);m.rotation.z=(j%3-1)*.075;newFaces+=m.getTotalIndices()/3;
  const xyz=m.getVerticesData(B.VertexBuffer.PositionKind),uv=[];for(let k=0;k<xyz.length;k+=3)uv.push((xyz[k]+.4)/.8,1-xyz[k+1]/1.6);m.setVerticesData(B.VertexBuffer.UVKind,uv);
  if(!stone.diffuseTexture){stone.diffuseTexture=new B.Texture(HAUNTED_STATIC.stone,scene,false,false);stone.diffuseColor=C('#c2c6c8');}
""")
a='const voicePack=';i=s.index(a)+len(a);pack,j=json.JSONDecoder().raw_decode(s[i:]);before=pack.copy();assert pack['narration1']['text']=='月落荒山，一缕残魂，悄然醒来。'
pack['narration1']={'text':'荒山无主，孤坟无名。月冷风寒，棺中却有一声轻响。','duration':duration,'sha256':sha_b(voice),'original_sha256':sha(A/'raw-1.wav'),'peak':peak,'rms':rms,'voice_id':'VOICE-006','wav':b64(voice)}
assert all(pack[k]==v for k,v in before.items() if k!='narration1')
s=s[:i]+json.dumps(pack,ensure_ascii=False,separators=(',',':'))+s[i+j:]
new='game.'+sha_b(s.encode())[:12]+'.js';(SITE/'assets'/new).write_text(s,encoding='utf-8');old.unlink()
h=SITE/'index.html';h.write_text(h.read_text(encoding='utf-8').replace(old.name,new).replace('中文合成语音来源：Chaowen / Piper；Hi-Fi TTS reader 92（Cori Samuel，CC BY 4.0）；本作调音。','中文合成语音：原旁白与角色按原来源；第一章旁白 VOICE-006（Qwen3-TTS VoiceDesign，Apache-2.0 模型）；本作调音。'),encoding='utf-8')
w=SITE/'sw.js';sw=w.read_text().replace(old.name,new);sw,n=re.subn(r'CACHE=PREFIX\+"[^"]+"','CACHE=PREFIX+"'+new.split('.')[1]+'-haunted-voice006-v1"',sw);assert n==1;w.write_text(sw)
actual={p.relative_to(SITE).as_posix():sha(p) for p in SITE.rglob('*') if p.is_file()}
dump('asset-lock.json',{k:v for k,v in actual.items() if k.startswith('assets/')})
out,_=json.JSONDecoder().raw_decode(s[s.index(a)+len(a):]);assert base64.b64decode(out['narration1']['wav'])==voice and all(out[k]==v for k,v in before.items() if k!='narration1')
dump(E/'receipt.json',{'base_files':BASE,'files':actual,'assets':receipts,'perch_local':perch,'projected_triangles':49984,'voice_id':'VOICE-006','voice_sha256':sha_b(voice),'raw_sha256':sha(A/'raw-1.wav'),'duration':duration,'peak':peak,'rms':rms,'unchanged_voice_entries':sorted(k for k in before if k!='narration1'),'note':'Exact build derivative; full browser and visual evidence separate. All old source pack bytes unchanged. Static models do not imply animated crow/rooster readiness.'})
shutil.copyfile(A/'sample-2.wav',E/'VOICE-006-selected.wav')
print('exact input and output asset receipts complete',new,flush=True)
