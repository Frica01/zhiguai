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
patch('if(e){e.started=t;e.played=sound(kind,e.x,e.z);','''if(e){e.started=t;const ax=e.x-x,az=e.z-z,d=Math.hypot(ax,az);e.escape={fromX:x,fromZ:z,dx:d>1e-6?ax/d:e.side,dz:d>1e-6?az/d:0};e.played=sound(kind,e.x,e.z);''')
patch("let a=active,age=t-a.started,dir=-a.side;let px=a.x+dir*(age*5.3+b.i*.56),pz=a.z+age*2.4+b.i*.82;let h=(kind==='crow'?3.0:2.4)+age*.72+b.i*.25; b.root.position.set(px,Math.max(height(px,pz),height(a.x,a.z))+h+.22*Math.sin(age*3+b.i),pz);b.root.rotation.y=Math.atan2(dir*5.3,2.4);let f=Math.sin(age*(kind==='crow'?15:25)+b.i*.7);","""let a=active,age=t-a.started,escape=a.escape;
 const lag=b.i*.075,u=Math.max(0,age-lag),travel=5.8*u-4.5*.55*(1-Math.exp(-u/.55)),spread=(b.i-(kind==='crow'?1:1.5))*.46;
 let px=a.x+escape.dx*travel-escape.dz*spread,pz=a.z+escape.dz*travel+escape.dx*spread;
 let h=(kind==='crow'?1.65:1.8)+1.8*(1-Math.exp(-u/.42))+.60*u+b.i*.16;
 b.root.position.set(px,Math.max(height(px,pz),height(a.x,a.z))+h+.12*Math.sin(u*3+b.i),pz);
 b.root.rotation.y=Math.atan2(escape.dx,escape.dz);
 let f=Math.sin(u*(kind==='crow'?15:25)+b.i*.7);""")
patch('e.started=null;e.played=false;','e.started=null;e.played=false;delete e.escape;')
patch('V0.13 · 尸行有形 · 衣袍动态实验','V0.15 · 万物知邪 · 生灵惊扰实验')
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(source.read_text())
shutil.copyfile(source,out/'M.html');(out/'N.html').write_text(s)
(out/'life-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'scope':'four original bird encounters, escape from actual player origin, staggered launch, no new assets','reversible':True},indent=2))
