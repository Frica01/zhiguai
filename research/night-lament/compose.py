import math, wave, array, pathlib, sys, hashlib, json, random
R=24000; T=36; N=R*T; tau=2*math.pi
out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'evidence');out.mkdir(parents=True,exist_ok=True)
a=[0.0]*N
# Original descending phrases: rests between breaths, no persistent bass pad.
notes=[(1.8,3.2,69,67),(5.2,2.1,65,64),(7.5,3.4,64,62),(12.0,2.6,67,69),(14.9,3.0,69,65),(18.2,3.8,65,62),(25.1,2.8,64,60),(28.2,4.1,62,57)]
rng=random.Random(519)
for start,dur,hi,lo in notes:
 p=0.; hiss=0.; count=int(dur*R)
 for j in range(count):
  t=j/R;u=j/count
  slide=0.20*min(1,u/.18)+.80*max(0,(u-.43)/.57)**1.5
  midi=hi+(lo-hi)*slide-.42*math.exp(-t/.09)+(.17+.13*u)*math.sin(tau*(4.4*t+.1*math.sin(tau*.4*t)))
  f=440*2**((midi-69)/12);p+=tau*f/R
  env=min(1,t/.24)**1.4*min(1,(dur-t)/.55)**1.6*(.76+.24*math.sin(math.pi*u))
  hiss=.88*hiss+.12*rng.uniform(-1,1)
  val=sum(g*math.sin(k*p+.16*k*math.sin(tau*1.1*t)) for k,g in enumerate([0,1,.46,.31,.22,.13,.08],0) if k)
  a[int(start*R)+j]+=env*(val+.15*hiss)*(.85+.15*math.sin(tau*.65*t))
# Low, sparse resonant plucks; never continuous accompaniment.
for start,midi in [(0.7,45),(11.2,50),(23.9,45)]:
 f=440*2**((midi-69)/12)
 for j in range(int(2.4*R)):
  t=j/R;p=tau*f*t;env=min(1,t/.035)*math.exp(-t*2.2)*min(1,(2.4-t)/.4)
  a[int(start*R)+j]+=.30*env*(math.sin(p)+.22*math.sin(2.01*p))
# Short diffuse echoes; periodic convolution, explicit silent seam.
dry=a[:]
for delay,gain in [(0.089,.12),(.173,.10),(.307,.085),(.541,.06),(.823,.035)]:
 d=round(delay*R)
 for i in range(N):a[i]+=gain*dry[(i-d)%N]
for i in range(R//4):
 a[i]*=i/(R//4);a[-1-i]*=i/(R//4)
rms=math.sqrt(sum(v*v for v in a)/N);a=[v*.105/rms for v in a]
peak=max(abs(v) for v in a);assert peak<.95

def save(name,data):
 p=out/(name+'.wav');q=array.array('h',(round(max(-.999,min(.999,x))*32767) for x in data))
 if sys.byteorder!='little':q.byteswap()
 with wave.open(str(p),'wb') as w:w.setparams((1,2,R,0,'NONE','not compressed'));w.writeframes(q.tobytes())
 return {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':N,'seconds':T,'rms':math.sqrt(sum(x*x for x in data)/N),'peak':max(abs(x) for x in data),'seam':abs(data[0]-data[-1])}
# Demonstration only; actual game retains original wind engine.
wind=[];v=0;rng=random.Random(6182)
for i in range(N):
 v=.97*v+.03*rng.uniform(-1,1);wind.append(v)
w=math.sqrt(sum(x*x for x in wind)/N);wind=[x*.018/w for x in wind]
report={'stem':save('lament-stem',a),'preview':save('lament-preview',[x+y for x,y in zip(a,wind)]),'phrases':notes,'rest_seconds':round(T-sum(n[1] for n in notes),1)}
assert report['stem']['seam']==0
(out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
