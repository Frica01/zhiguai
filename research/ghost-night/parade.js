// Original four tall paper-umbrella shades. No colliders, no borrowed film assets.
const ghostParade=(()=>{
 const material=mat('parade ash silk','#ffffff');material.specularColor=C('#090d0e');material.emissiveColor=C('#27393b');material.backFaceCulling=false;material.alpha=0;
 const shoes=mat('shade dark cloth shoes','#172327');shoes.specularColor=C('#07090a');shoes.emissiveColor=C('#080c0d');shoes.alpha=0;
 const figures=[],events=[],nodes=new Set();let age=-1,played=false,lastBeat=-1,starts=0,said=false,pulse=0,buffer=null;
 const lanes=[0,.75,-.75,1.35,-1.35];let route=null;
 for(let z0=52;z0>=28&&!route;z0-=2)for(const lane of lanes){let ok=true;for(let k=0;k<=56;k++){const zz=z0-k*.4,xx=path(zz)+lane;if(!allowed(xx,zz)||!allowed(xx-.30,zz)||!allowed(xx+.30,zz)){ok=false;break;}}if(ok){route={start:z0,end:z0-22.4,lane};break;}}
 if(!route)throw Error('No existing road corridor for parade');
 const colors={robe:[.25,.29,.29],hem:[.12,.17,.19],face:[.48,.53,.49],hat:[.16,.20,.21],paper:[.48,.49,.40],rib:[.39,.42,.35],wood:[.25,.23,.18]};
 function build(i){
  const root=new B.TransformNode('shade '+i,scene),pp=[],ix=[],cc=[];
  const vertex=(p,c)=>{pp.push(...p);cc.push(...colors[c],1);return pp.length/3-1;};
  function tri(a,b,c,col){ix.push(vertex(a,col),vertex(b,col),vertex(c,col));}
  function quad(a,b,c,d,col){tri(a,b,c,col);tri(a,c,d,col);}
  function ring(y,rx,rz,N,ox=0,oz=0){return Array.from({length:N},(_,j)=>{const a=2*Math.PI*j/N;return [ox+rx*Math.cos(a),y,oz+rz*Math.sin(a)]});}
  function join(a,b,col){for(let j=0;j<a.length;j++)quad(a[j],a[(j+1)%a.length],b[(j+1)%a.length],b[j],col);}
  join(ring(.22,.26,.18,8),ring(1.42,.17,.13,8),'hem');join(ring(1.42,.17,.13,8),ring(2.02,.29,.17,8),'robe');join(ring(2.02,.29,.17,8),ring(2.15,.10,.095,8),'robe');
  join(ring(2.16,.105,.085,6),ring(2.37,.115,.10,6),'face');join(ring(2.37,.115,.10,6),ring(2.52,.055,.055,6),'hat');
  // Hanging wide sleeves and a dark front face veil, integrated into the existing robe.
  for(const side of [-1,1]){quad([side*.21,2.01,-.10],[side*.36,1.95,-.10],[side*.33,1.26,-.14],[side*.16,1.40,-.14],'robe');quad([side*.21,2.01,.10],[side*.16,1.40,.14],[side*.33,1.26,.14],[side*.36,1.95,.10],'hem');}
  quad([-.10,2.34,.101],[.10,2.34,.101],[.085,2.17,.09],[-.085,2.17,.09],'hat');
  const rim=ring(2.78,.58,.58,8,.18,0);for(let j=0;j<8;j++)tri([.18,3.06,0],rim[j],rim[(j+1)%8],j%2?'paper':'rib');
  quad([.16,1.22,.04],[.20,1.22,.04],[.20,3.06,.04],[.16,3.06,.04],'wood');
  quad([.18,1.22,.02],[.18,1.22,.06],[.18,3.06,.06],[.18,3.06,.02],'wood');
  // Hand and forearm are a folded strip, with a visible continuous umbrella support.
  quad([.27,1.85,0],[.34,1.83,0],[.20,1.42,.04],[.16,1.42,.04],'robe');
  const body=mesh('shade folded robe and umbrella '+i,pp,ix,cc,null,material);body.parent=root;body.isPickable=false;
  const feet=[];for(const side of [-1,1]){
   const q=box('shade shoe',side*.10,.10,.02,.13,.20,.24,shoes);q.parent=root;q.isPickable=false;feet.push(q);
  }
  root.setEnabled(false);figures.push({root,body,feet});
 }
 for(let i=0;i<4;i++)build(i);
 function stopSound(){for(const n of nodes){try{n.src.stop()}catch{}n.src.disconnect();n.gain.disconnect();n.pan?.disconnect();}nodes.clear();}
 function footAt(xx,zz){if(!audio||!master||audio.state!=='running'||master.gain.value===0||document.hidden)return;const d=Math.hypot(xx-x,zz-z);if(d>15)return;
  if(!buffer||buffer.sampleRate!==audio.sampleRate){buffer=audio.createBuffer(1,Math.floor(audio.sampleRate*.24),audio.sampleRate);const a=buffer.getChannelData(0);let v=0,seed=462;for(let i=0;i<a.length;i++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;v=.91*v+.09*(seed/2147483648-1);const t=i/audio.sampleRate;a[i]=Math.exp(-t*23)*(.66*v+.20*Math.sin(2*Math.PI*64*t));}}
  const src=audio.createBufferSource(),gain=audio.createGain(),pan=audio.createStereoPanner?audio.createStereoPanner():null;src.buffer=buffer;gain.gain.value=.46/(1+d*.23);src.connect(gain);if(pan){pan.pan.value=clamp(((xx-x)*Math.cos(yaw)-(zz-z)*Math.sin(yaw))/Math.max(1,d),-.9,.9);gain.connect(pan).connect(master);}else gain.connect(master);const n={src,gain,pan};nodes.add(n);src.onended=()=>{if(nodes.delete(n)){src.disconnect();gain.disconnect();pan?.disconnect();}};src.start();starts++;events.push({kind:'foot',d,pan:pan?.pan.value??0,gain:gain.gain.value});
 }
 function reset(){stopSound();age=-1;played=false;said=false;lastBeat=-1;starts=0;pulse=0;events.length=0;material.alpha=0;shoes.alpha=0;for(const a of figures)a.root.setEnabled(false);}
 function ground(xx,zz){const u=xx/1.7+62,v=(zz+25)/1.5,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,X=(i-62)*1.7,Z=-25+j*1.5,h00=height(X,Z),h10=height(X+1.7,Z),h01=height(X,Z+1.5),h11=height(X+1.7,Z+1.5);return a+b<=1?h00+a*(h10-h00)+b*(h01-h00):h11+(1-a)*(h01-h11)+(1-b)*(h10-h11);}
 function step(dt){if(dt<=0)return;
  if(!played&&age<0&&Math.abs(z-(route.start-10))<8&&Math.abs(x-path(z))<5&&!roadStory.inspect().chapterComplete){age=0;played=true;events.push({kind:'arrive'});}
  if(age<0)return;age+=dt;
  const fade=clamp(age/3,0,1)*clamp((23-age)/3,0,1);material.alpha=.82*fade;shoes.alpha=material.alpha;
  let nearest=99;for(let i=0;i<figures.length;i++){const a=figures[i],zz=route.start-.68*age-i*2.15,xx=path(zz)+route.lane;const visible=age<23&&zz>=route.end;a.root.setEnabled(visible);if(!visible)continue;const phase=age*5.5+i*.25,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
   a.root.position.set(xx,ground(xx,zz),zz);a.root.rotation.y=Math.atan2(path(zz-.1)-path(zz+.1),-.2);a.body.rotation.z=(reduce?.006:.022)*Math.sin(phase);for(let k=0;k<2;k++){const v=Math.sin(phase+k*Math.PI);a.feet[k].position.y=.10+(reduce?.015:.055)*Math.max(0,v);a.feet[k].position.z=.02+(reduce?.04:.13)*v;}nearest=Math.min(nearest,Math.hypot(xx-x,zz-z));
  }
  pulse=fade*Math.max(0,1-nearest/11);
  const lead=figures[0].root.position,beat=Math.floor(age*1.4);if(beat!==lastBeat){lastBeat=beat;if(age>1&&age<21)footAt(lead.x,lead.z);}
  if(!said&&nearest<4&&age>2){said=true;notify('咦……这么晚了，他们也要回家吗？');events.push({kind:'aside',text:'咦……这么晚了，他们也要回家吗？'});}
  if(age>=23){age=-1;pulse=0;material.alpha=0;shoes.alpha=0;for(const a of figures)a.root.setEnabled(false);stopSound();events.push({kind:'depart'});}
 }
 window.addEventListener('pagehide',stopSound);
 return {step,reset,stopSound,pulse:()=>pulse,inspect:()=>({route,age,played,said,pulse,starts,nodes:nodes.size,events:events.slice(),alpha:material.alpha,figures:figures.map(a=>({enabled:a.root.isEnabled(),position:a.root.position.asArray(),feet:a.feet.map(q=>q.position.asArray()),triangles:a.body.getTotalIndices()/3+a.feet.reduce((s,q)=>s+q.getTotalIndices()/3,0)}))})};
})();