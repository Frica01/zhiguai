import pathlib,hashlib,json,re,base64
E=pathlib.Path('evidence');E.mkdir(exist_ok=True);B=pathlib.Path('_base');raw=(B/'G.html').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='f9b8342badaebba4a01a1acc5418202621fb179f7aa9639ae6036a787111d221'
s=raw.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b,1)
rep('scene.setRenderingAutoClearDepthStencil(1,true,true,true);',r'''scene.setRenderingAutoClearDepthStencil(1,true,true,true);
// Camera-only sleeve extension: same vertices/indices, preserve third-person geometry.
const sleeveFit=arms.map(a=>{const m=a.getChildMeshes().find(m=>m.name==='sleeve'),p=Array.from(m.getVerticesData(B.VertexBuffer.PositionKind)),n=Array.from(m.getVerticesData(B.VertexBuffer.NormalKind)),ix=Array.from(m.getIndices());const rot=B.Matrix.Identity();m.rotationQuaternion.conjugate().toRotationMatrix(rot);const d=B.Vector3.TransformNormal(V(0,-.40,-.16),rot);const fit=p.slice(),nn=[];for(let i=0;i<fit.length/3;i++){const row=Math.floor(i/17),w=Math.max(0,1-row/5)**2;fit[3*i]+=d.x*w;fit[3*i+1]+=d.y*w;fit[3*i+2]+=d.z*w;}B.VertexData.ComputeNormals(fit,ix,nn);return {m,p,n,fit,nn};});
let fitActive=false;
function fitArms(){const first=rig.parent===cam;if(first!==fitActive){fitActive=first;for(const a of sleeveFit){a.m.setVerticesData(B.VertexBuffer.PositionKind,first?a.fit:a.p);a.m.setVerticesData(B.VertexBuffer.NormalKind,first?a.nn:a.n);a.m.refreshBoundingInfo();}}if(first)rig.scaling.x=clamp(engine.getRenderWidth()/Math.max(1,engine.getRenderHeight())/1.20,.58,1);else rig.scaling.x=1;}
scene.onBeforeRenderObservable.add(fitArms);
function armFitInfo(){const view=cam.getViewMatrix(true),tan=Math.tan(cam.fov/2);return {first:rig.parent===cam,enabled:rig.isEnabled(),fit:fitActive,scale:rig.scaling.x,fov:cam.fov,groups:rig.getChildMeshes().map(m=>m.renderingGroupId),rings:sleeveFit.map(a=>{const m=a.m;m.computeWorldMatrix(true);const mat=m.getWorldMatrix().multiply(view),p=m.getVerticesData(B.VertexBuffer.PositionKind),v=[];for(let i=0;i<17;i++){const q=B.Vector3.TransformCoordinates(V(p[3*i],p[3*i+1],p[3*i+2]),mat);v.push({z:q.z,y:q.y/(Math.max(.001,q.z)*tan)});}return {minZ:Math.min(...v.map(q=>q.z)),maxY:Math.max(...v.map(q=>q.y)),vertices:p.length/3};})};}
''')
rep('function restHands(power,alt=0){rig.setEnabled(power>0);','function restHands(power,alt=0){rig.setEnabled(power>.005);for(const m of rig.getChildMeshes())m.renderingGroupId=0;')
rep('a.position.y+=.13*p;a.position.z+=.18*p;','a.position.y+=.075*p-.18*(1-power);a.position.z+=.10*p;')
rep('const slot=V(q.x-.23,q.y+.24,q.z-.55),outside=V(restBefore.x,height(restBefore.x,restBefore.z)+1.66,restBefore.z);','const slot=V(q.x-.20,q.y+.24,q.z-.55),outside=V(restBefore.x,height(restBefore.x,restBefore.z)+1.66,restBefore.z);const high=Math.max(outside.y,q.y+1.18);')
rep('V(outside.x,Math.max(outside.y,q.y+1.05),outside.z),r:V(.52,angle,0)},{p:V(q.x-.23,q.y+.91,q.z-.55),r:V(.72,0,0)}','V(outside.x,high,outside.z),r:V(.52,angle,0)},{p:V(q.x-.20,high,q.z-.55),r:V(.62,0,0)}')
rep('restHands(a.exit?Math.sin(Math.PI*u)*.95:Math.sin(Math.PI*u)*.95,u*8);','const reach=a.exit?(u-1/3)*1.5:u*1.5;const p=clamp(reach,0,1);restHands(Math.sin(Math.PI*p)*.92,u*8);')
rep('const q=mortuary.restBed(),start=restView();restBefore=','const q=mortuary.restBed();restBefore=')
rep('const route=restRoute(q);route[0]=start;','const route=restRoute(q);cam.position.copyFrom(route[0].p);cam.rotation.copyFrom(route[0].r);')
rep('window.qa={loading:','window.qa={armFit:armFitInfo,loading:')
rep('coffinRest:()=>({resting,','coffinRest:()=>({armFit:armFitInfo(),resting,')
data=s.encode();scripts=lambda x:re.findall(rb'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',x,re.I)
assert len(scripts(data))==2 and scripts(data)[0]==scripts(raw)[0]
for var,h in [('scoreBytes','5ec4e4c83e1ce282bb0d208002f45d0233da80fcd2632c8f864038f9b29e3953'),('suonaBytes','3810c48e0526ec5079bcb569840f398194bee3955c464c40ad7cbee0ad79e7e9')]:
 get=lambda x:re.search(rb"const "+var.encode()+rb"='([^']+)'",x)[1];assert get(data)==get(raw) and sha(base64.b64decode(get(data)))==h
(E/'G.html').write_bytes(data);(E/'baseline.html').write_bytes(raw);(E/'syntax.js').write_bytes(scripts(data)[1]);sw=(B/'site/preview/night-road/sw.js').read_bytes();assert sha(sw)=='e67aa0efcd48fca3333977c7795fbcc4c84261317db5e2d4d0b6ab9a634a6aae' and sw.count(sha(raw).encode())==1
new=sw.replace(sha(raw).encode(),sha(data).encode())
for root in ('site','live'):
 d=E/root/'preview/night-road';d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_bytes(data);(d/'sw.js').write_bytes(new)
(E/'build.json').write_text(json.dumps({'base':sha(raw),'G':sha(data),'C':sha(data),'sw':sha(new),'triangles':171970,'audio_unchanged':True,'engine_unchanged':True},indent=2));print((E/'build.json').read_text())
