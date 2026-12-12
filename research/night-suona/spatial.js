// Original spatial cue; no changes to horse/gaze motion or underlying score samples.
class SpatialSuona {
 constructor(ctx,master,onChange=()=>{}){this.ctx=ctx;this.master=master;this.onChange=onChange;this.buffer=null;this.nodes=null;this.lastContact=0;this.next=0;this.starts=0;this.last=null;this.closed=false;this.seed=3917;this.pos=null;this.lastUpdate=-100;}
 async prepare(bytes){const b=await this.ctx.decodeAudioData(bytes.slice(0));if(!this.closed)this.buffer=b;}
 static space(px,pz,yaw,sx,sz){const dx=sx-px,dz=sz-pz,d=Math.hypot(dx,dz);return {distance:d,gain:.85/(1+(d/7)**2),pan:Math.max(-.9,Math.min(.9,(dx*Math.cos(yaw)-dz*Math.sin(yaw))/Math.max(1,d))),cutoff:1100+5800/(1+d/7)};}
 start(space){if(this.closed||this.nodes||!this.buffer)return false;const c=this.ctx,s=c.createBufferSource(),g=c.createGain(),f=c.createBiquadFilter();s.buffer=this.buffer;f.type='lowpass';f.Q.value=.55;f.frequency.value=space.cutoff;g.gain.value=space.gain;s.connect(f).connect(g);const p=c.createStereoPanner?c.createStereoPanner():null;if(p){p.pan.value=space.pan;g.connect(p).connect(this.master);}else g.connect(this.master);const n={s,g,f,p};this.nodes=n;this.pos=space;s.onended=()=>{if(this.nodes===n)this.stop()};s.start();this.starts++;this.onChange();return true;}
 update(now,px,pz,yaw,h,enabled=true){
  if(this.closed)return;const newContact=h.contacts>this.lastContact;this.lastContact=h.contacts;
  const p=SpatialSuona.space(px,pz,yaw,h.x+5,h.z+3);this.pos=p;
  const allowed=enabled&&this.ctx.state==='running'&&this.master.gain.value>0;
  if(!allowed||p.distance>18){this.stop();return;}
  if(this.nodes&&now-this.lastUpdate>=.12){const t=this.ctx.currentTime,n=this.nodes;this.lastUpdate=now;for(const [param,value] of [[n.g.gain,p.gain],[n.f.frequency,p.cutoff],...(n.p?[[n.p.pan,p.pan]]:[])]){param.cancelScheduledValues(t);param.setTargetAtTime(value,t,.10);}}
  if(!this.nodes&&newContact&&now>=this.next&&h.active&&h.energy>.52&&Math.hypot(px-h.x,pz-h.z)<5.1&&this.start(p)){
   this.seed=(Math.imul(this.seed,1664525)+1013904223)>>>0;this.next=now+22+8*this.seed/4294967296;this.last={time:now,contact:h.contacts,energy:h.energy,head:h.head,space:p};this.lastUpdate=now;
  }
 }
 stop(){const n=this.nodes;if(!n)return false;this.nodes=null;n.s.onended=null;try{n.s.stop()}catch{}for(const v of [n.s,n.g,n.f,n.p])if(v)v.disconnect();this.onChange();return true;}
 reset(){this.stop();this.lastContact=0;this.next=0;this.starts=0;this.last=null;this.seed=3917;this.lastUpdate=-100;}
 dispose(){this.stop();this.closed=true;this.buffer=null;}
 info(){return {ready:!!this.buffer,playing:!!this.nodes,starts:this.starts,next:this.next,last:this.last,space:this.pos,closed:this.closed,duration:this.buffer?.duration??null};}
}
globalThis.SpatialSuona=SpatialSuona;
