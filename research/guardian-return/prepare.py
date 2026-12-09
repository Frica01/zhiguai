"""Rebuild the approved hybrid GLB exactly from the locked previous CI inputs.
No inference, photo download, optimization search or paid service."""
from pathlib import Path
import base64,zlib,struct,hashlib,json,io,os
import numpy as np,cv2,trimesh
from PIL import Image
from scipy.ndimage import distance_transform_edt
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
D=Path(__file__).resolve().parent; E=Path('guardian-return-evidence');E.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda b:hashlib.sha256(b).hexdigest()
M=Path('_ai/guardian-ai-light.glb')
assert sha(M)=='d7abd67e913f7f28e2784c8d223950da764709e1768370ac5061f6abccf99746'
assert sha('_ai/guardian-ai-raw.glb')=='47237a27906af82013aa9d34822ee6c60fec5098cf7b29463cd5f7cdbd1e5087'
P=Path('_source');orig=[P/f'met-1979.438-{i}.jpg' for i in range(2)]
assert [sha(p) for p in orig]==['b24116040f404f7a7d92ef01c63f36d36970702091156530eeead410294785d1','49d27425a8db199621e017cad00afaa7ea6e6b49b3c5989185b72ab5752c261f']
meta=json.loads((P/'museum-object.json').read_text());assert meta['objectID']==44797 and meta['accessionNumber']=='1979.438' and meta['isPublicDomain'] is True
m=trimesh.load(M,force='mesh',process=False);v=m.vertices.copy();f=m.faces.copy();normals=m.vertex_normals.copy();colors=m.visual.vertex_colors[:,:3].astype(float);assert len(f)==1000 and m.is_watertight
encoded=[
'eNq9VttxBSEIxXeKSg3JTGZSWmq7HaSOKIeX7t6f+xFUFgVxBQULfaX39JtyrWPWBXUwibKga5kwuPHgkmTBWufsWlV8CBcIg31jLNxNtTMD22S6VC2Geisb0A11Abrvx7mTJqI0y8Lc57FVhOaV26aGZM4sC4CdJKvQvJQrFKACZIT1UKaSXPOExBU0unVV7lfr1EhXcdEj9fRJ6Fe2Ifu0u2Nh1NZWa7qxgv/ETnhxrMVKf9I3fbw1hoKm1VE7acEd8zpa57JQd9SBwjfC2JCeUl5L6tqEe4ZCdS+Zt3L85q1NvIwtKMH01mN2UCBqCVttVwO4HSIRDLLZBNZgC8hHrdGe2MQc2sUm4u7h4/HPCrwtroaxKBqJDkvtO73ADdc04AYUcTB8Li1s+m73boJj++3cfDSCnPMRbeDhhEMNn3wxunzD322lb5zunjmqOSq4qz09x8ffGzmOUWiWqylHXANR8yVVVm8BjNvDpdLIPWpAcezKPXp3TMEbXIbyE8GXYLzGH/+z+rnrV6XyyUKsOeIYeWijcOtIOJQku2hAtzvOCahYqrM4oAcrpDsqJsNSIaGdpLVEllD19ru4xRrvWfTxH9xCS2ZTZH10yEPF6vDXC+Qyiw493rVqIkXcDsGKKFz8hntWCm2AVB+CHCtfoWRqDb+5Bnkl9ZBuImu2kCxDR4hkQxWyB4A45ni4qLsL/FjgQbhOp8V5VPQNQ/YiwXtm6kCI0LDHCTQ4fvWI0vVpE7KkJknNjva5tBRtnyW1OswV/wAvUihG',
'eNqFVkuSECEMTUIDK63yOO5duXE1B/AQHma2Vnkjt95FyD/dzEygQ/g0JA9I6PADf+MvoGvRXHmstGmVi5htPlXuva20aPQtPwgAceVNFJzks7zZoj/4Ez8h6aJDVhVJsrCh3BpHHjYe/4j6c6YJfRptGlbbNiUjQCzYRoAQiogiKEMx0is6Cr2z/gDxVyRFCSxL8R2/4VdGZKZNyOSWrSG8YRfxxk37ZQZsGQGD5dCUMBx3RDdjiGBnTgCGVEWOu6p1tXArU3KgjVrN+pkENj1vgRPxcaJ/+AU/A58n0RnxFV/g7+Tj2uXcbt5KUeWugzcbcsw9GduZvzdpltJqfHfkjIHtez0CCbNkXbpC5SoJI5YoJO/SX43Wmi2M1ItsACgfNwgchoSBmR8o9I+RcBcyq2iwWOaDlA4RnCB5Er1fhyICrkW672cx8MbCYjW4Wtw/Mvpu95SqXa2AOAmxPmfFuccJHKp21iypd1OzH3S665nOaXL2ZZPW1vRkrq5rXqDzJ9yVNX91iau5tGK+it2WODFhyq04Nh6HnAobcc0kW+XRWUYcy/Oa8y1VDv/f1j31P6pMdB2JJO1eZteOHNIYhQ/zBu31PmE8BfF0lBwGpKBoPhk8KMo95ZDAA0GDAMeIGiLAooR6P5spkQdTXyBihMXPXJZwq85CXQeEWzU/S+Vg0B1V8taNASX/qYtua8wpxjvHl6bseOQqdHkPJaVQXjt6/W2vbTd2RKeDZyPRx7ekgOCvFY+UopxoZ1jK9jSPsC1yg+IcV0W2vEm08rCoxgT4EH3yFrTDUqeMsKWCxieOVxG2NBOmhvRoTA59ee/W/gO3nSrU']
dirs=np.array([[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1]],dtype=np.int32)
masks=[]
for i,s in enumerate(encoded):
 b=zlib.decompress(base64.b64decode(s));n=struct.unpack_from('<H',b)[0];off=2;cs=[]
 for k in range(n):
  x,y,c=struct.unpack_from('<HHH',b,off);off+=6;d=np.frombuffer(b[off:off+c-1],np.uint8);off+=c-1
  cs.append(np.vstack([[x,y],np.array([x,y])+np.cumsum(dirs[d],axis=0)]).astype(np.int32).reshape(-1,1,2))
 assert off==len(b);mask=np.zeros((600,800),np.uint8);cv2.drawContours(mask,cs,-1,1,cv2.FILLED);masks.append(mask>0)
assert [digest(np.packbits(x).tobytes()) for x in masks]==['6834d59eef3f33002f7d18b9401d8c8d646984de12e8bd3a3d5a6f683e5adde8','184db76871663ff054b5d10958ac5fca157a5d05a23eaad11d7f0e9d40409b42']
photos=[np.array(Image.open(p).convert('RGB')) for p in orig]
def basis(az,el):
 a,e=np.deg2rad([az,el]);d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);r=np.array([-np.sin(a),np.cos(a),0]);u=np.cross(d,r);return r,u,d
def raster(xy,z,faces,w,h):
 dep=np.full((h,w),-1e9);ids=np.full((h,w),-1,np.int32);bary=np.zeros((h,w,3),np.float32)
 for i,t in enumerate(faces):
  p=xy[t];lo=np.maximum(np.floor(p.min(0)).astype(int),0);hi=np.minimum(np.ceil(p.max(0)).astype(int)+1,[w,h])
  if np.any(hi<=lo):continue
  x,y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);a,b=p[1]-p[0],p[2]-p[0];det=a[0]*b[1]-a[1]*b[0]
  if abs(det)<1e-10:continue
  q=x-p[0,0];r=y-p[0,1];b1=(q*b[1]-r*b[0])/det;b2=(a[0]*r-a[1]*q)/det;bb=np.stack([1-b1-b2,b1,b2],-1);zz=bb@z[t];sl=np.s_[lo[1]:hi[1],lo[0]:hi[0]];test=(bb.min(-1)>=-1e-6)&(zz>dep[sl]);dep[sl][test]=zz[test];ids[sl][test]=i;bary[sl][test]=bb[test]
 return dep,ids,bary
CAM=[[338.29909049056386,-4.29075698707085,.9823563062584804,2.865423645478662,1.5695701359896885],[3.666105349782459,-.6216155417530711,.9926435254363029,-2.686673196907482,-.41588349939870595]]
cams=[]
for i,mask in enumerate(masks):
 p=CAM[i];target=cv2.resize(mask.astype('uint8'),(200,150),interpolation=cv2.INTER_NEAREST)>0;yy,xx=np.where(target);mid=np.array([(xx.min()+xx.max())/2,(yy.min()+yy.max())/2]);ext=np.array([np.ptp(xx)+1,np.ptp(yy)+1]);a,e,s,dx,dy=p;r,u,d=basis(a,e);xy=np.c_[v@r,-v@u];lo=xy.min(0);hi=xy.max(0);scale=min(ext/(hi-lo))*s;xy=((xy-(hi+lo)/2)*scale+mid+[dx,dy])*4;z=v@d
 dep,ids,bb=raster(xy,z,f,800,600);mat=np.linalg.lstsq(np.c_[v,np.ones(len(v))],xy,rcond=None)[0];dt=distance_transform_edt(mask);cams.append((mat,d,dep,dt))
S=1024;T=32;atlas=np.zeros((S,S,3),np.uint8);eye=np.zeros((S,S),np.uint8);uv=np.zeros((len(f)*3,2));PTS=np.array([[4.5,4.5],[27.5,4.5],[4.5,27.5]])
yy,xx=np.mgrid[0:T,0:T];b1=(xx+.5-4.5)/23;b2=(yy+.5-4.5)/23;w=np.stack([1-b1-b2,b1,b2],-1);inside=w.min(-1)>=-1e-8;w=np.maximum(w,0);w/=w.sum(-1,keepdims=True);weights=w.reshape(-1,3)
for j,t in enumerate(f):
 pos=weights@v[t];n=weights@normals[t];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);base=weights@colors[t];sums=np.zeros_like(base);total=np.zeros(len(pos));glow=np.zeros(len(pos))
 for i,(mat,d,dep,dt) in enumerate(cams):
  q=np.c_[pos,np.ones(len(pos))]@mat;xi=np.clip(np.floor(q[:,0]).astype(int),0,799);yi=np.clip(np.floor(q[:,1]).astype(int),0,599);depth=pos@d;facing=np.clip(n@d,0,1);vis=(dep[yi,xi]>-1e8)&(np.abs(dep[yi,xi]-depth)<.017);edge=np.clip((dt[yi,xi]-2)/8,0,1);ok=(q[:,0]>=0)&(q[:,0]<800)&(q[:,1]>=0)&(q[:,1]<600);confidence=facing**2*edge*vis*ok
  ph=photos[i];sx=(q[:,0]*ph.shape[1]/800).astype(np.float32);sy=(q[:,1]*ph.shape[0]/600).astype(np.float32);col=cv2.remap(ph,sx.reshape(-1,1),sy.reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3).astype(float);sums+=col*confidence[:,None];total+=confidence
  # Fictional local glow at photographed eye only; never brighten the whole statue.
  ex,ey=[(449,222),(444,225)][i];g=np.exp(-.5*(((q[:,0]-ex)/6)**2+((q[:,1]-ey)/5)**2))*vis*ok*np.clip(facing*3,0,1);glow=np.maximum(glow,g)
 mix=np.clip(total/.65,0,1)*.88;photo=sums/np.maximum(total[:,None],1e-9);rgb=np.clip(base*(1-mix[:,None])+photo*mix[:,None],0,255);x=(j%32)*T;y=(j//32)*T
 atlas[y:y+T,x:x+T]=rgb.reshape(T,T,3).astype(np.uint8);eye[y:y+T,x:x+T]=(255*np.clip(glow.reshape(T,T),0,1)).astype(np.uint8);uv[j*3:j*3+3]=np.c_[(PTS[:,0]+x)/S,1-(PTS[:,1]+y)/S]
# Exact previously approved PNG and JPEG. Strict byte equality before game generation.
tex=Image.fromarray(atlas);tex.save(E/'guardian-albedo.png')
assert digest(atlas.tobytes())=='f35c9a33e8f545a87f43497790c50e8880829fe1494e6cf34c85bb025bef1e35','approved atlas pixel hash mismatch'
material=PBRMaterial(name='MET1979.438 projected ceramic',baseColorTexture=tex,metallicFactor=0.,roughnessFactor=.88)
out=trimesh.Trimesh(vertices=v[f].reshape(-1,3),faces=np.arange(len(f)*3).reshape(-1,3),vertex_normals=normals[f].reshape(-1,3),visual=TextureVisuals(uv=uv,material=material),process=False)
p=E/'guardian-hybrid-1000.glb';p.write_bytes(out.export(file_type='glb'));assert sha(p)=='a7ed453d8605992455a609c66a740101867381e3d3f6656073dcbdaa5f9befa8','approved master GLB hash mismatch'
b=p.read_bytes();n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a;j=json.loads(b[20:20+n]);ln,tag=struct.unpack_from('<II',b,20+n);assert tag==0x004e4942;raw=b[28+n:28+n+ln];idx=j['images'][0]['bufferView'];old=j['bufferViews'][idx];im=Image.open(io.BytesIO(raw[old['byteOffset']:old['byteOffset']+old['byteLength']])).convert('RGB');buf=io.BytesIO();im.save(buf,format='JPEG',quality=92,subsampling=0,optimize=True);jpg=buf.getvalue()
assert digest(jpg)=='f0012e7c9d466e8e47c5599f71d74cef852da863956299c3490758d4342f516a'
new=bytearray()
for i,q in enumerate(j['bufferViews']):
 data=jpg if i==idx else raw[q.get('byteOffset',0):q.get('byteOffset',0)+q['byteLength']];q['byteOffset']=len(new);q['byteLength']=len(data);new.extend(data);new.extend(b'\0'*((-len(new))%4))
j['images'][0]['mimeType']='image/jpeg';j['buffers'][0]['byteLength']=len(new);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);b=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(new))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(new),0x004e4942)+new
mobile=E/'guardian-hybrid-mobile.glb';mobile.write_bytes(b);assert sha(mobile)=='afff30f8aadde2dca207a9cae8288a9db01f64a51266448453884edfc4b294b7'
a=trimesh.load(mobile,force='mesh',process=False);assert len(a.faces)==1000 and np.allclose(a.vertices,v[f].reshape(-1,3))
# Game consumes only the exact GLB's geometry/normal/UV attributes and JPEG, no external loader or request.
b64=lambda b:base64.b64encode(b).decode()
def uri(data,mime):return 'data:'+mime+';base64,'+b64(data)
def png(im):
 o=io.BytesIO();im.save(o,format='PNG');return o.getvalue()
eye_img=Image.fromarray(eye);eye_img.save(E/'guardian-eye-mask.png');assert eye.max()>64 and 0<np.count_nonzero(eye>32)<.02*eye.size
# Convert Z-up source to the game's right-handed Y-up. Photo-facing side toward path and default camera.
c=np.sqrt(.5);rot=np.array([[-c,0,c],[c,0,c],[0,1,0]]);assert np.linalg.det(rot)>0
center=(v.min(0)+v.max(0))/2;center[2]=v[:,2].min();scale=1.28/np.ptp(v[:,2]);pos=(a.vertices-center)@rot*scale;norm=a.vertex_normals@rot
# trimesh UV is bottom-left; Babylon texture loaded invertY=false, use glTF top-left convention.
uv2=a.visual.uv.copy();uv2[:,1]=1-uv2[:,1]
def packed(q):return b64(np.asarray(q,dtype='<f4').tobytes())
thumbs=[]
for i,p in enumerate(orig):
 im=Image.open(p).convert('RGB');im.thumbnail((800,600));buf=io.BytesIO();im.save(buf,format='JPEG',quality=88,subsampling=0,optimize=True);d=buf.getvalue();(E/f'lore-photo-{i}.jpg').write_bytes(d);thumbs.append(uri(d,'image/jpeg'))
payload={'source':'MET-1979.438','glbSha':sha(mobile),'positions':packed(pos),'normals':packed(norm),'uv':packed(uv2),'albedo':uri(jpg,'image/jpeg'),'eye':uri(png(eye_img.convert('RGB')),'image/png'),'photos':thumbs}
(D/'runtime.generated.js').write_text('const GUARDIAN_ASSET='+json.dumps(payload,separators=(',',':'))+';\n',encoding='utf-8')
receipt={'glb_sha256':sha(mobile),'master_sha256':sha(E/'guardian-hybrid-1000.glb'),'atlas_pixels_sha256':digest(atlas.tobytes()),'albedo_sha256':digest(jpg),'original_photo_sha256':[sha(p) for p in orig],'rights':meta['isPublicDomain'],'triangles':1000,'mesh_vertices':len(a.vertices),'game_bounds':[pos.min(0).tolist(),pos.max(0).tolist()],'eye_mask_sha256':sha(E/'guardian-eye-mask.png'),'eye_pixels_gt32':int(np.count_nonzero(eye>32)),'runtime_sha256':sha(D/'runtime.generated.js'),'note':'Real photos resized for offline lore; eye mask fictional. No original photo back view.'}
(E/'asset-receipt.json').write_text(json.dumps(receipt,indent=2));print(receipt,flush=True)
