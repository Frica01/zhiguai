from pathlib import Path
import sys, hashlib, json, subprocess
base,asset,out=map(Path,sys.argv[1:4])
subprocess.run([sys.executable,'research/v12-motion/build.py',str(base),str(asset),str(out)],check=True)
s=(out/'B.html').read_text()
sha=lambda x:hashlib.sha256(x.encode()).hexdigest()
assert sha(s)=='95abe011acc7ae466eec8fa6290740810edd02537df507f171796ec05d84076c'
changes=[]
def patch(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new,1);changes.append((old,new))
patch('vd.applyToMesh(l2);','vd.applyToMesh(l2,true);')
code="""const restP=Float32Array.from(vd.positions),restN=Float32Array.from(vd.normals),motionP=restP.slice(),motionN=restN.slice();
 const weights=new Float32Array(restP.length/3), slopes=weights.slice();
 const smooth=t=>t*t*(3-2*t), derivative=t=>6*t*(1-t);
 for(let j=0;j<weights.length;j++){const y=restP[3*j+1],a=clamp((y-.08)/.24,0,1),b=clamp((.98-y)/.55,0,1);weights[j]=smooth(a)*smooth(b);slopes[j]=derivative(a)/.24*smooth(b)-smooth(a)*derivative(b)/.55;}
 let lastAmp=0;
 function animateL2(g){const u=clamp((g.phase-.16)/.84,0,1),amp=g.active?Math.pow(Math.sin(Math.PI*u),2)*(.6+.4*Math.sin(2*Math.PI*u-.4)):0;
  if(Math.abs(lastAmp-amp)<1e-7)return;lastAmp=amp;
  for(let j=0;j<weights.length;j++){const i=3*j,w=weights[j]*amp,d=slopes[j]*amp,scale=1+.025*w,x=restP[i];motionP[i]=x*scale;motionP[i+1]=restP[i+1];motionP[i+2]=restP[i+2]+.025*w;
   const nx=restN[i]/scale,nz=restN[i+2],ny=restN[i+1]-.025*d*(x*nx+nz),n=Math.hypot(nx,ny,nz)||1;motionN[i]=nx/n;motionN[i+1]=ny/n;motionN[i+2]=nz/n;
   if(amp===0){motionN[i]=restN[i];motionN[i+1]=restN[i+1];motionN[i+2]=restN[i+2];}}
  l2.updateVerticesData(B.VertexBuffer.PositionKind,motionP,true);l2.updateVerticesData(B.VertexBuffer.NormalKind,motionN,false);}
 function motionInfo(){const p=l2.getVerticesData(B.VertexBuffer.PositionKind);let max=0,anchors=0,moved=0;for(let j=0;j<weights.length;j++){const i=3*j,d=Math.hypot(p[i]-restP[i],p[i+1]-restP[i+1],p[i+2]-restP[i+2]);max=Math.max(max,d);if(weights[j]===0)anchors=Math.max(anchors,d);if(d>1e-6)moved++;}return {amp:lastAmp,max,anchors,moved};}
 """
patch('const l2Info=()=>',code+'const l2Info=()=>')
patch('material:l2mat.name,','material:l2mat.name,motion:motionInfo(),')
patch('root.setEnabled(true);rig.setEnabled(false);sway(hop*(1+.35*Math.sin(gait.inspect().phase*2*Math.PI)));','root.setEnabled(true);rig.setEnabled(false);animateL2(gait.inspect());')
patch('function set(v){sway(0);','function set(v){sway(0);animateL2({active:false,phase:0});')
patch('if(camDistance<1.32){root.setEnabled(false);rig.setEnabled(true);','if(camDistance<1.32){animateL2({active:false,phase:0});root.setEnabled(false);rig.setEnabled(true);')
patch('V0.12 · 尸影初动 · 静态导入实验','V0.13 · 尸行有形 · 衣袍动态实验')
rev=s
for old,new in reversed(changes):
 assert rev.count(new)==1
 rev=rev.replace(new,old,1)
assert sha(rev)=='95abe011acc7ae466eec8fa6290740810edd02537df507f171796ec05d84076c'
(out/'M.html').write_text(s)
(out/'motion-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'scope':'bounded lower garment vertex deformation, no separate braid rig','max_scale':.025,'max_z_m':.025,'reversible':True},indent=2))
