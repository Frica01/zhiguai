import pathlib,hashlib,json,shutil
out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
source=pathlib.Path('_accepted/M.html')
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
s=source.read_text();assert sha(s)=='b4e7a6462e2c97beea4d588279259fde42e9b3a3b513b87a86bdd7bf3c832ef7'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch('let lastAmp=0;',"""const sw=new Float32Array(weights.length),sx=sw.slice(),sy=sw.slice(),sz=sw.slice();
 const ramp=t=>smooth(clamp(t,0,1)),grad=t=>derivative(clamp(t,0,1));
 for(let j=0;j<sw.length;j++){const i=3*j,x=restP[i],y=restP[i+1],z=restP[i+2],a=(Math.abs(x)-.18)/.10,b=(z-.24)/.14,c=(.66-z)/.12,d=(y-1.02)/.08,e=(1.40-y)/.16,A=ramp(a),Bv=ramp(b),C=ramp(c),D=ramp(d),E=ramp(e);
 sw[j]=A*Bv*C*D*E;sx[j]=Math.sign(x)*grad(a)/.10*Bv*C*D*E;sy[j]=A*Bv*C*(grad(d)/.08*E-D*grad(e)/.16);sz[j]=A*(grad(b)/.14*C-Bv*grad(c)/.12)*D*E;
 if(sw[j]>0 && weights[j]>0)throw Error('overlapping garment zones');}
 let lastAmp=0,lastSleeve=0;""")
patch('if(Math.abs(lastAmp-amp)<1e-7)return;lastAmp=amp;',"""const v=clamp((u-.10)/.90,0,1),sl=g.active?.012*Math.pow(Math.sin(Math.PI*v),2):0;
 if(Math.abs(lastAmp-amp)<1e-7 && Math.abs(lastSleeve-sl)<1e-7)return;lastAmp=amp;lastSleeve=sl;""")
patch('l2.updateVerticesData(B.VertexBuffer.PositionKind,motionP,true);',"""for(let j=0;j<sw.length;j++){if(sw[j]===0)continue;const i=j*3;motionP[i+1]=restP[i+1]+sl*sw[j];const ny=restN[i+1]/(1+sl*sy[j]),nx=restN[i]-sl*sx[j]*ny,nz=restN[i+2]-sl*sz[j]*ny,n=Math.hypot(nx,ny,nz)||1;motionN[i]=sl?nx/n:restN[i];motionN[i+1]=sl?ny/n:restN[i+1];motionN[i+2]=sl?nz/n:restN[i+2];}
 l2.updateVerticesData(B.VertexBuffer.PositionKind,motionP,true);""")
patch('max=Math.max(max,d);if(weights[j]===0)anchors=Math.max(anchors,d);if(d>1e-6)moved++;','if(sw[j]===0){max=Math.max(max,d);if(weights[j]===0)anchors=Math.max(anchors,d);if(d>1e-6)moved++;}')
patch('const l2Info=()=>',"""function sleeveInfo(){const p=l2.getVerticesData(B.VertexBuffer.PositionKind);let max=0,moved=0,offAxis=0;for(let j=0;j<sw.length;j++){if(sw[j]===0)continue;const i=j*3,d=Math.abs(p[i+1]-restP[i+1]);max=Math.max(max,d);offAxis=Math.max(offAxis,Math.hypot(p[i]-restP[i],p[i+2]-restP[i+2]));if(d>1e-6)moved++;}return {amp:lastSleeve,max,moved,offAxis};}
 const l2Info=()=>""")
patch('motion:motionInfo(),','motion:motionInfo(),sleeve:sleeveInfo(),')
patch('V0.13 · 尸行有形 · 衣袍动态实验','V0.13 II · 衣辫随形 · 衣袖实验')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(source.read_text())
shutil.copyfile(source,out/'M.html');(out/'S.html').write_text(s)
(out/'sleeve-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'amplitude_m':.012,'scope':'sleeve only, braid not independent','reversible':True}))
