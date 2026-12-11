"""Original 24-second looping audition stems. Python stdlib only."""
import math, random, wave, array, json, hashlib, pathlib, sys
R=24000; T=24; N=R*T; TAU=2*math.pi
OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'evidence');OUT.mkdir(parents=True,exist_ok=True)

def tone(dst, start, dur, midi, amp, shape):
    hz=440*2**((midi-69)/12); count=int(dur*R); offset=int(start*R)
    for j in range(count):
        t=j/R; u=j/count; p=TAU*hz*t
        if shape=='breath':
            env=math.sin(math.pi*u)**1.7; val=math.sin(p+.19*math.sin(TAU*4.1*t))+.17*math.sin(2*p)+.08*math.sin(3*p+.6)
        elif shape=='plucked':
            env=min(t/.027,1)*math.exp(-3.7*t/dur)*(1-u)**1.2; val=math.sin(p)+.29*math.sin(2.006*p)+.09*math.sin(3.011*p)
        else:
            env=math.sin(math.pi*u)**1.4; val=math.sin(p+.16*math.sin(TAU*.39*t))+.22*math.sin(2*p+.2)+.1*math.sin(3*p)
        dst[(offset+j)%N]+=amp*env*val

def score(kind):
    a=[0.0]*N
    if kind=='A':
        for st,n in [(0,38),(6,41),(12,36),(18,38)]:tone(a,st,8,n,.25,'bow')
        for st,n in [(2,62),(4.8,65),(9,60),(13,57),(16.7,60),(20.3,62)]:tone(a,st,3.1,n,.12,'breath')
        for st,n in [(1.3,50),(11,48),(21,50)]:tone(a,st,2.6,n,.085,'plucked')
    elif kind=='B':
        for st,n in [(0,38),(8,36),(16,38)]:tone(a,st,10,n,.20,'bow')
        for st,n in [(1,50),(3.3,53),(6,57),(10,55),(12.8,53),(15.5,50),(19,48),(22,50)]:tone(a,st,3.0,n,.19,'plucked')
        for st,n in [(5,62),(14,60),(20,57)]:tone(a,st,3.3,n,.08,'breath')
    elif kind=='C':
        for st,n in [(0,33),(8,34),(16,33)]:tone(a,st,10,n,.26,'bow')
        for st,n in [(3,57),(9.8,58),(15,53),(20,57)]:tone(a,st,4,n,.12,'breath')
        for st,n in [(5.6,45),(17.1,46)]:tone(a,st,2,n,.13,'plucked')
    else:raise ValueError(kind)
    # Periodic sparse echoes, with no discontinuity at the loop boundary.
    dry=a[:];d=int(.32*R);e=int(.61*R)
    a=[v+.16*dry[(i-d)%N]+.08*dry[(i-e)%N] for i,v in enumerate(dry)]
    rms=math.sqrt(sum(v*v for v in a)/N);return [v*.052/rms for v in a]

def wind():
    rng=random.Random(6182);v=0;raw=[]
    for i in range(N):
        v=.97*v+.03*rng.uniform(-1,1);raw.append(v*(.72+.28*math.sin(TAU*i/N)**2))
    # Blend the beginning and ending over 0.25 seconds to make a periodic seam.
    k=R//4
    for i in range(k):raw[i]=raw[-k+i]*(1-i/k)+raw[i]*(i/k)
    rms=math.sqrt(sum(x*x for x in raw)/N);return [x*.018/rms for x in raw]

def wav(name, vals):
    p=OUT/(name+'.wav'); a=array.array('h',(round(max(-.999,min(.999,v))*32767) for v in vals))
    if sys.byteorder!='little':a.byteswap()
    with wave.open(str(p),'wb') as w:w.setparams((1,2,R,0,'NONE','not compressed'));w.writeframes(a.tobytes())
    q=[x/32767 for x in a];rms=math.sqrt(sum(x*x for x in q)/len(q));peak=max(abs(x) for x in q)
    assert peak<.8 and len(q)==N
    return {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':len(q),'seconds':T,'rms_dbfs':20*math.log10(rms),'peak_dbfs':20*math.log10(peak),'seam_delta':abs(q[0]-q[-1])}

w=wind(); report={'baseline-demo':wav('baseline-demo',w)}
for k in 'ABC':
    m=score(k);report[k+'-stem']=wav(k+'-stem',m);report[k]=wav(k,[a+b for a,b in zip(m,w)])
assert max(report[k]['rms_dbfs'] for k in 'ABC')-min(report[k]['rms_dbfs'] for k in 'ABC')<.2
(OUT/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
