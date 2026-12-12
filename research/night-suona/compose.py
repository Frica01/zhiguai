import math, wave, array, pathlib, hashlib, json, sys
R=24000; N=6*R; TAU=math.tau
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
notes=[(.32,.72,81,83),(1.1,.8,84,86),(1.96,1.23,86,84),(3.3,.65,83,84),(4.02,1.35,86,79)]
a=[0.0]*N
for start,dur,lo,hi in notes:
 p=0.; n=round(dur*R)
 for j in range(n):
  t=j/R;u=j/n; midi=lo+(hi-lo)*u**1.6-.7*math.exp(-t/.045)+(.17+.22*u)*math.sin(TAU*5.6*t)
  f=440*2**((midi-69)/12);p+=TAU*f/R
  env=min(1,t/.065)**1.2*min(1,(dur-t)/.16)**1.3*(.80+.20*math.sin(math.pi*u))
  v=0.
  for k in range(1, min(13,int(11000/f))+1):
   hz=k*f; form=0.26+1.4*math.exp(-((hz-2200)/850)**2)+.65*math.exp(-((hz-3900)/1250)**2)
   v+=form/(k**.85)*math.sin(k*p+.12*k)
  a[round(start*R)+j]+=env*v
dry=a[:]
for delay,gain in [(.071,.16),(.143,.12),(.229,.08),(.391,.05)]:
 d=round(delay*R)
 for i in range(d,N):a[i]+=gain*dry[i-d]
peak=max(map(abs,a));a=[v*.76/peak for v in a]
for i in range(R//5):a[-1-i]*=i/(R//5)
def save(name,data):
 p=out/(name+'.wav');q=array.array('h',(round(max(-.999,min(.999,x))*32767) for x in data))
 if sys.byteorder!='little':q.byteswap()
 with wave.open(str(p),'wb') as w:w.setparams((1,2,R,0,'NONE','not compressed'));w.writeframes(q.tobytes())
 return {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':len(data),'peak':max(map(abs,data)),'rms':math.sqrt(sum(v*v for v in data)/len(data))}
report={'cue':save('suona-bright',a),'notes':notes,'sample_rate':R}
(out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
