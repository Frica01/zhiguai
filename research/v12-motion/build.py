from pathlib import Path
import hashlib,struct,json,base64,sys
base,asset,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
a=base.read_bytes();g=asset.read_bytes();assert sha(a)=='00b9653949605d4dcabb617f1ad3ba278397fd25e450399f0dd7095a4446fb5b';assert sha(g)=='9f0e4a16c45353e83c8063b0739ee109ed7fbc6bc92a1bb299b8809544ca2e36'
magic,version,total=struct.unpack_from('<4sII',g);assert (magic,version,total)==(b'glTF',2,len(g));n,t=struct.unpack_from('<II',g,12);assert t==0x4e4f534a;j=json.loads(g[20:20+n]);bn,bt=struct.unpack_from('<II',g,20+n);assert bt==0x004e4942 and 28+n+bn==len(g);buf=g[28+n:]
assert len(j['meshes'])==1 and len(j['meshes'][0]['primitives'])==1 and not j.get('extensionsRequired') and all('uri' not in x for x in j['images']+j['buffers']);prim=j['meshes'][0]['primitives'][0];assert prim['mode']==4
for k,v in j['buffers'][0].items():
 if k=='byteLength':assert v<=len(buf)<=v+3
for v in j['bufferViews']:assert v['buffer']==0 and v.get('byteOffset',0)+v['byteLength']<=len(buf)
def acc(i,typ,ctype,count):
 x=j['accessors'][i];assert (x['type'],x['componentType'],x['count'])==(typ,ctype,count) and not x.get('sparse');v=j['bufferViews'][x['bufferView']];assert 'byteStride' not in v;off=v.get('byteOffset',0)+x.get('byteOffset',0);length=count*{'SCALAR':1,'VEC2':2,'VEC3':3}[typ]*4;assert off+length<=v.get('byteOffset',0)+v['byteLength'];return base64.b64encode(buf[off:off+length]).decode()
p=prim['attributes'];im=j['images'][0];v=j['bufferViews'][im['bufferView']];off=v.get('byteOffset',0);texture=buf[off:off+v['byteLength']];assert texture.startswith(b'\x89PNG\r\n\x1a\n');assert texture[12:16]==b'IHDR' and struct.unpack_from('>II',texture,16)==(2048,1024)
q={'p':acc(p['POSITION'],'VEC3',5126,9649),'n':acc(p['NORMAL'],'VEC3',5126,9649),'uv':acc(p['TEXCOORD_0'],'VEC2',5126,9649),'i':acc(prim['indices'],'SCALAR',5125,48000),'texture':base64.b64encode(texture).decode()}
code='''const l2data=DATA;
 const decodeL2=(s,T)=>{const a=atob(s),u=new Uint8Array(a.length);for(let i=0;i<a.length;i++)u[i]=a.charCodeAt(i);return new T(u.buffer)};
 const l2=new B.Mesh('V12 L2 imported GLB',scene),vd=new B.VertexData();vd.positions=decodeL2(l2data.p,Float32Array);vd.normals=decodeL2(l2data.n,Float32Array);vd.uvs=decodeL2(l2data.uv,Float32Array);vd.indices=decodeL2(l2data.i,Uint32Array);
 // Reflect X for RH to LH while preserving the character's +Z forward axis.
 for(let i=0;i<vd.positions.length;i+=3){vd.positions[i]*=-1;vd.normals[i]*=-1;}
 vd.applyToMesh(l2);l2.parent=root;l2.isPickable=false;
 let l2TextureLoaded=false,l2TextureError=null;
 const l2mat=new B.PBRMaterial('L2 projected cloth',scene);l2mat.albedoTexture=new B.Texture('data:image/png;base64,'+l2data.texture,scene,false,false,B.Texture.TRILINEAR_SAMPLINGMODE,()=>{l2TextureLoaded=true},(message,error)=>{l2TextureError=String(message||error||'texture decode failure')});l2mat.albedoTexture.wrapU=l2mat.albedoTexture.wrapV=B.Texture.CLAMP_ADDRESSMODE;l2mat.metallic=0;l2mat.roughness=.95;l2mat.backFaceCulling=false;l2.material=l2mat;
 for(const m of parts)m.setEnabled(false);
 const l2Info=()=>({vertices:l2.getTotalVertices(),triangles:l2.getTotalIndices()/3,ready:l2mat.albedoTexture.isReady(),textureLoaded:l2TextureLoaded,textureError:l2TextureError,textureSize:l2mat.albedoTexture.getSize(),visible:l2.isEnabled(),rigEnabled:rig.isEnabled(),material:l2mat.name,worldMin:l2.getBoundingInfo().boundingBox.minimumWorld.asArray(),worldMax:l2.getBoundingInfo().boundingBox.maximumWorld.asArray()});
'''.replace('DATA',json.dumps(q,separators=(',',':')),1)
s=a.decode();changes=[]
def patch(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new,1);changes.append((old,new))
patch('let third=false,camDistance=0,obstructed=false,viewPitch=0;root.setEnabled(false);',code+'let third=false,camDistance=0,obstructed=false,viewPitch=0;root.setEnabled(false);')
patch('if(camDistance<1.32){root.setEnabled(false);rig.parent=cam;', 'if(camDistance<1.32){root.setEnabled(false);rig.setEnabled(true);rig.parent=cam;')
patch('root.setEnabled(true);sway(hop*','root.setEnabled(true);rig.setEnabled(false);sway(hop*')
patch('function set(v){sway(0);third=!!v;root.setEnabled(third);','function set(v){sway(0);third=!!v;rig.setEnabled(!third);root.setEnabled(third);')
patch('proxyMeshes:parts.length,proxyTriangles:', 'l2:l2Info(),proxyMeshes:parts.length,proxyTriangles:')
patch('V0.11 · 形神再铸','V0.12 · 尸影初动 · 静态导入实验')
restored=s
for old,new in reversed(changes):assert restored.count(new)==1;restored=restored.replace(new,old,1)
assert restored.encode()==a
assert sha(s.encode())=='95abe011acc7ae466eec8fa6290740810edd02537df507f171796ec05d84076c'
# Preserve the passing B byte-for-byte; C is a character-only lighting candidate.
assert s.count('l2mat.metallic=0;')==1
c=s.replace('l2mat.metallic=0;','l2mat.directIntensity=1.6;l2mat.metallic=0;',1)
assert c.count('material:l2mat.name,')==1
c=c.replace('material:l2mat.name,','material:l2mat.name,materialDirectIntensity:l2mat.directIntensity,',1)
assert c.replace('l2mat.directIntensity=1.6;','',1).replace('materialDirectIntensity:l2mat.directIntensity,','',1)==s
assert sha(c.encode())=='1464d67245deca50c89a2b3c9dcda7bfcec009e41362e11874a91f9353ec1886'
# E: reuse the existing texture as a bounded color-proportional fill, no new scene light.
fill='l2mat.emissiveTexture=l2mat.albedoTexture;l2mat.emissiveColor=new B.Color3(.18,.18,.18);'
assert c.count('l2mat.metallic=0;')==1
e=c.replace('l2mat.metallic=0;',fill+'l2mat.metallic=0;',1)
e=e.replace('materialDirectIntensity:l2mat.directIntensity,','materialDirectIntensity:l2mat.directIntensity,fill:l2mat.emissiveColor.asArray(),sharedFill:l2mat.emissiveTexture===l2mat.albedoTexture,',1)
assert e.replace(fill,'',1).replace('fill:l2mat.emissiveColor.asArray(),sharedFill:l2mat.emissiveTexture===l2mat.albedoTexture,','',1)==c
(out/'A.html').write_bytes(a);(out/'B.html').write_text(s);(out/'C.html').write_text(c);(out/'E.html').write_text(e);(out/'build-report.json').write_text(json.dumps({'baseline':sha(a),'asset':sha(g),'candidate':sha(e.encode()),'previous_C':sha(c.encode()),'fill_factor':.18,'previous_B':sha(s.encode()),'material_direct_intensity':1.6,'triangles':16000,'vertices':9649,'texture_bytes':len(texture),'reversible':True,'scope':'bounded texture-proportional character fill; no animation acceptance'},indent=2))
