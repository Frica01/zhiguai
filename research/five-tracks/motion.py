def patch(s,replace,rider=False):
 s=replace(s,"const groups=new Map(),records=[];","const groups=new Map(),records=[],horseParts=[];let horseRig=null;")
 s=replace(s,"const q=mesh('rebirth horse '+m,positions,d.i,null,null,palette[key]);q.isPickable=false;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(q);","""const q=mesh('rebirth horse '+m,positions,d.i,null,null,palette[key]);q.isPickable=false;
 q.setVerticesData(B.VertexBuffer.PositionKind,positions,true);q.setVerticesData(B.VertexBuffer.NormalKind,q.getVerticesData(B.VertexBuffer.NormalKind),true);
 horseParts.push({q,local:d.p.slice(),indices:d.i.slice(),pt,positions:positions.slice()});horseRig={x,z,y,ang,scale,pt};""")
 s=replace(s,"return {inspect:()=>({boy:plan.boy,side:plan.side,records:records.map(q=>({...q})),triangles,meshes})};","""let clock=0,energy=0,bursts=0,lastBeat=-1,voice=null,voiceNodes=[],lastCall=-100,peak=0,beatPhase=0,bob=0,active=false;
 const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
 function stopVoice(){if(voice){try{voice.stop()}catch{}voice=null;}for(const n of voiceNodes)try{n.disconnect()}catch{}voiceNodes=[];}
 // Original synthetic paper-horse whinny; no sample licensing or network dependency.
 function whinnyPCM(rate=24000){const a=new Float32Array(Math.floor(rate*1.15));let phase=0,seed=6291;for(let i=0;i<a.length;i++){let t=i/rate;seed=(Math.imul(seed,1664525)+1013904223)>>>0;const f=330+210*Math.sin(Math.PI*Math.min(1,t/.85))+35*Math.sin(2*Math.PI*8*t);phase+=2*Math.PI*f/rate;const env=Math.min(1,t/.06)*Math.pow(Math.max(0,1-t/1.15),.9)*(.67+.33*Math.sin(2*Math.PI*9*t)**2);a[i]=env*(.30*Math.sin(phase)+.17*Math.sin(phase*2)+.09*Math.sin(phase*3)+.055*(seed/2147483648-1));}return a;}
 function call(){if(!audio||!master||audio.state!=='running'||master.gain.value===0||document.hidden)return;stopVoice();const p=whinnyPCM(audio.sampleRate),buf=audio.createBuffer(1,p.length,audio.sampleRate);buf.getChannelData(0).set(p);const src=audio.createBufferSource(),g=audio.createGain();src.buffer=buf;g.gain.value=.42/(1+.16*Math.hypot(x-horseRig.x,z-horseRig.z));src.connect(g);let pan=audio.createStereoPanner?audio.createStereoPanner():null;if(pan){pan.pan.value=clamp(((horseRig.x-x)*Math.cos(yaw)-(horseRig.z-z)*Math.sin(yaw))*.3,-.8,.8);g.connect(pan).connect(master);}else g.connect(master);voice=src;voiceNodes=[src,g,...(pan?[pan]:[])];src.onended=()=>{if(voice===src){voice=null;for(const n of voiceNodes)n.disconnect();voiceNodes=[]}};src.start();bursts++;}
 function deform(a,b,c){let h=b;const leg=clamp((.58-b)/.50,0,1),side=c>=0?1:-1,fore=a>0?1:-1;let p=clock*2*Math.PI*1.55+(side*fore>0?0:Math.PI),stride=Math.sin(p);
 if(b<.58&&Math.abs(a)<.49){a+=energy*.16*leg*stride;h+=energy*.15*leg*Math.max(0,Math.cos(p));}
 h+=bob*clamp(b/.57,0,1);
 const neck=clamp((a-.22)/.36,0,1)*clamp((b-.74)/.48,0,1);h+=energy*.048*neck*Math.sin(clock*5.6);a+=energy*.042*neck*Math.cos(clock*5.6);
 if(a<-.42){c+=energy*.055*clamp((-.42-a)/.25,0,1)*Math.sin(clock*8);}
 return [a,h,c];}
 function motionStep(dt,px,pz){const d=Math.hypot(px-horseRig.x,pz-horseRig.z),target=d<5.1&&!document.hidden?(reduced()?.22:1):0;energy+=(target-energy)*(1-Math.exp(-dt*4));if(dt===0)return;clock+=dt;beatPhase=(clock%2.4)/2.4;active=target>0;bob=energy*(.035+.016*Math.max(0,Math.sin(clock*2*Math.PI*3.1)));const beat=Math.floor(clock/2.4);
 if(active&&energy>.52&&beat!==lastBeat&&beatPhase>.16){lastBeat=beat;if(clock-lastCall>7){lastCall=clock;call();}}
 peak=Math.max(peak,energy);
 for(const p of horseParts){for(let i=0;i<p.local.length;i+=3){const t=p.pt(...deform(p.local[i],p.local[i+1],p.local[i+2]));p.positions[i]=t[0];p.positions[i+1]=t[1];p.positions[i+2]=t[2];}p.q.updateVerticesData(B.VertexBuffer.PositionKind,p.positions,true);let n=[];B.VertexData.ComputeNormals(p.positions,p.indices,n);p.q.updateVerticesData(B.VertexBuffer.NormalKind,n);}
 RIDER_STEP
 }
 function motionReset(){clock=0;energy=0;bob=0;bursts=0;peak=0;lastBeat=-1;lastCall=-100;active=false;stopVoice();for(const p of horseParts){let a=[];for(let i=0;i<p.local.length;i+=3)a.push(...p.pt(...p.local.slice(i,i+3)));p.q.updateVerticesData(B.VertexBuffer.PositionKind,a,true);let n=[];B.VertexData.ComputeNormals(a,p.indices,n);p.q.updateVerticesData(B.VertexBuffer.NormalKind,n);}RIDER_RESET}
 RIDER_INIT
 return {inspect:()=>({boy:plan.boy,side:plan.side,records:records.map(q=>({...q})),triangles:triangles+horseParts.reduce((a,p)=>a+p.indices.length/3,0),meshes:meshes+horseParts.length}),motionStep,motionReset,stopVoice,whinnyPCM,motionInfo:()=>({clock,energy,bob,bursts,beatPhase,active,root:[horseRig.x,horseRig.y,horseRig.z],peak,voice:!!voice,vertices:horseParts.map(p=>Array.from(p.q.getVerticesData(B.VertexBuffer.PositionKind)).slice(0,36)),rider:RIDER_INFO})};""")
 if rider:
  s=replace(s,"RIDER_INIT",'''// Faceted seated paper rider: folded planes rather than a new high-poly character.
 const rr=new B.TransformNode('seated paper rider',scene);rr.position=V(horseRig.x,horseRig.y,horseRig.z);rr.rotation.y=horseRig.ang;rr.scaling.setAll(horseRig.scale);
 const torso=new B.TransformNode('rider torso',scene);torso.parent=rr;torso.position=V(-.11,.92,0);
 const head=new B.TransformNode('rider head',scene);head.parent=torso;head.position=V(0,.43,0);
 const arm=new B.TransformNode('whip shoulder',scene);arm.parent=torso;arm.position=V(.02,.30,-.105);
 const whip=new B.TransformNode('paper whip',scene);whip.parent=arm;whip.position=V(-.15,.10,-.045);
 function facet(n,parent,pts,ix,m){const q=mesh(n,pts.flat(),ix,null,null,palette[m]);q.parent=parent;q.isPickable=false;return q;}
 function quad(n,parent,pts,m){return facet(n,parent,pts,[0,1,2,0,2,3],m);}
 // 38 triangles, side facets form a small open folded paper silhouette.
 for(const k of [-1,1]){
 quad('rider folded leg',rr,[[-.23,.94,k*.10],[.09,.94,k*.10],[.14,.64,k*.24],[-.10,.64,k*.24]],'jade');
 quad('rider tunic side',torso,[[-.15,0,k*.12],[.14,0,k*.12],[.085,.39,k*.10],[-.10,.39,k*.10]],'jade');
 quad('rider cheek profile',head,[[-.105,0,k*.085],[.105,0,k*.085],[.12,.24,k*.08],[-.09,.24,k*.08]],'ivory');
 }
 quad('rider front robe',torso,[[.14,0,-.12],[.14,0,.12],[.085,.39,.1],[.085,.39,-.1]],'rose');
 quad('rider rear robe',torso,[[-.15,0,-.12],[-.15,0,.12],[-.10,.39,.10],[-.10,.39,-.10]],'jade');
 quad('rider pale front',head,[[.105,0,-.085],[.105,0,.085],[.12,.24,.08],[.12,.24,-.08]],'ivory');
 quad('rider cap',head,[[-.13,.22,-.105],[.15,.22,-.105],[.15,.22,.105],[-.13,.22,.105]],'ink');
 for(const k of [-1,1]){facet('rider black eye',head,[[.123,.15,k*.055],[.123,.17,k*.023],[.123,.13,k*.023]],[0,1,2],'ink');}
 quad('rider fixed rein arm',torso,[[.04,.31,.11],[.26,.17,.14],[.25,.10,.14],[.02,.23,.11]],'rose');
 quad('rider swinging sleeve',arm,[[0,0,0],[-.15,.10,-.04],[-.17,.025,-.04],[0,-.075,0]],'rose');
 quad('rider paper whip strip',whip,[[0,0,0],[-.29,.17,-.02],[-.32,.155,-.02],[-.015,-.018,0]],'gold');
 quad('rider whip tip',whip,[[-.29,.17,-.02],[-.55,-.03,-.06],[-.55,-.05,-.06],[-.32,.155,-.02]],'gold');
 let whipAngle=0;
 ''')
  s=replace(s,"RIDER_STEP","rr.position.y=horseRig.y+bob*horseRig.scale;torso.rotation.z=.065*energy*Math.sin(clock*9.74);whipAngle=energy*(.55+1.18*Math.sin(beatPhase*2*Math.PI));arm.rotation.z=whipAngle;whip.rotation.z=-.28*energy*Math.sin(beatPhase*2*Math.PI-.5);")
  s=replace(s,"RIDER_RESET","rr.position.y=horseRig.y;torso.rotation.z=arm.rotation.z=whip.rotation.z=0;whipAngle=0;")
  s=replace(s,"RIDER_INFO","{torso:torso.rotation.z,arm:arm.rotation.z,whip:whip.rotation.z,angle:whipAngle,seat:rr.position.asArray()}")
 else:
  for k in ('RIDER_INIT','RIDER_STEP','RIDER_RESET'):s=replace(s,k,'')
  s=replace(s,'RIDER_INFO','null')
 s=replace(s,"festival.tick(elapsed,x,z);perspective.apply(hop)","festival.tick(elapsed,x,z);paperSet.motionStep(dt,x,z);perspective.apply(hop)")
 s=replace(s,"paused=v;menu.hidden=!v;","paused=v;if(v)paperSet.stopVoice();menu.hidden=!v;")
 s=replace(s,"festival.reset();setPause(false);","festival.reset();paperSet.motionReset();setPause(false);")
 s=replace(s,"window.qa={moundBudget:","window.qa={paperMotionInfo:()=>paperSet.motionInfo(),horsePCM:(rate=24000)=>Array.from(paperSet.whinnyPCM(rate)),moundBudget:")
 return s
