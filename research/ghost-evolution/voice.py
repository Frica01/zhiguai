"""Original nonlexical character voice, no recordings, weights, or external assets."""
import math,random,struct,wave,io,base64,json,hashlib,pathlib,sys
RATE=24000
PARAMS={'A':(145,1.00,.065),'B':(185,1.14,.042),'C':(115,.88,.11)}
SYL=[(.03,.29,340,920,1.06),(.36,.23,440,1650,1.19),(.66,.34,300,820,.92),(1.10,.24,480,1380,1.13),(1.42,.38,290,760,.80)]
def synth(label):
 f0,form,breath=PARAMS[label];rng=random.Random(719);n=RATE*2;out=[0.0]*n
 for k,(start,dur,f1,f2,pitch) in enumerate(SYL):
  phase=0.;low=0.;f1*=form;f2*=form
  for i in range(int(dur*RATE)):
   t=i/RATE;u=t/dur;env=min(1,t/.028,(dur-t)/.065)**1.3
   hz=f0*pitch*(1+.11*math.sin(math.pi*u)-.13*u+.026*math.sin(2*math.pi*6*t));phase+=2*math.pi*hz/RATE
   v=0.
   for h in range(1,21):
    f=h*hz;w=(.28*math.exp(-((f-240)/160)**2)+math.exp(-((f-f1)/155)**2)+.68*math.exp(-((f-f2)/220)**2)+.12*math.exp(-((f-2400)/360)**2))/(h**.68)
    v+=w*math.sin(h*phase+.12*h)
   low=.81*low+.19*(rng.random()*2-1)
   out[int(start*RATE)+i]=env*(v+breath*low)
 rms=math.sqrt(sum(x*x for x in out)/n);scale=min(.62/max(abs(x) for x in out),.105/rms)
 return [int(max(-32767,min(32767,x*scale*32767))) for x in out]
def wav(label):
 a=synth(label);f=io.BytesIO()
 with wave.open(f,'wb') as w:w.setparams((1,2,RATE,0,'NONE','not compressed'));w.writeframes(struct.pack('<%dh'%len(a),*a))
 return f.getvalue()
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.');p.mkdir(parents=True,exist_ok=True)
 for k in PARAMS:
  b=wav(k);(p/(k+'.wav')).write_bytes(b);print(k,len(b),hashlib.sha256(b).hexdigest())
