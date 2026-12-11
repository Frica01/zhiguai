// Audio-only experimental module: no game dependency or selected score yet.
class NightSoundscape {
 constructor(ctx,master,windGain){
  this.ctx=ctx;this.master=master;this.wind=windGain;this.bus=ctx.createGain();this.bus.gain.value=0;this.bus.connect(master);
  this.source=null;this.buffer=null;this.starts=0;this.zone='road';this.level=1;this.target=0;this.windTarget=.72;this.closed=false;
 }
 async prepare(bytes){if(this.closed)throw Error('disposed');const b=await this.ctx.decodeAudioData(bytes.slice(0));if(this.closed)throw Error('disposed');this.buffer=b;return b.duration;}
 start(){if(this.closed||!this.buffer||this.source)return false;const s=this.ctx.createBufferSource();s.buffer=this.buffer;s.loop=true;s.connect(this.bus);s.start();this.source=s;this.starts++;return true;}
 scene(zone,phase=0){if(this.closed)return;const values={road:[.9,1],paper:[.42,1.04],hall:[.62,.46],rest:[.35,.25]};if(!(zone in values))throw Error('zone');this.zone=zone;const [music,wind]=values[zone];this.target=music*this.level;this.windTarget=(.53+.22*(1+Math.sin(phase*.31)))*wind;const t=this.ctx.currentTime;this.bus.gain.cancelScheduledValues(t);this.bus.gain.setTargetAtTime(this.target,t,.32);this.wind.gain.cancelScheduledValues(t);this.wind.gain.setTargetAtTime(this.windTarget,t,.32);}
 musicLevel(v,phase=0){this.level=Math.max(0,Math.min(1,Number(v)||0));this.scene(this.zone,phase);}
 stop(){if(!this.source)return false;const s=this.source;this.source=null;try{s.stop()}catch{}s.disconnect();return true;}
 dispose(){if(this.closed)return;this.stop();this.bus.disconnect();this.closed=true;}
 info(){return {starts:this.starts,playing:!!this.source,zone:this.zone,target:this.target,windTarget:this.windTarget,closed:this.closed,master:this.master.gain.value};}
}
globalThis.NightSoundscape=NightSoundscape;
