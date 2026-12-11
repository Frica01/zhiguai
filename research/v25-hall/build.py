import pathlib,json,hashlib
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
S=pathlib.Path('_base/S.html').read_text();s=S
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(S)=='7202097b666b94b8ffdc6758f4fbff119ce8480b43986dfa0d0da0d396247d96'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch("for(const zz of [105.8,112.2]){const xx=hx+side*3.45", "for(const zz of [105.8,112.2]){const xx=hx+side*5.65")
patch("const xx=hx+side*3.45;block('hall side wall'","const xx=hx+side*5.65;block('hall side wall'")
patch("112.2,6.9,2.8,.24,plaster,true)","112.2,11.3,2.8,.24,plaster,true)")
patch("zz,7.25,.36,.34,timber)","zz,11.65,.36,.34,timber)")
patch("hz+side*1.85,7.9,.18,4.15,tile)","hz+side*1.85,12.3,.18,4.15,tile)")
patch("hz,8.1,.19,.22,tile)","hz,12.5,.19,.22,tile)")
patch(" const cx=hx-1.48,cz=109.05,base=height(cx,cz)+.24;", """ const black=mat('aged dark lacquer coffin','#292729');black.diffuseTexture=wood.diffuseTexture;black.emissiveColor=C('#201e21');black.specularColor=C('#171719');
 const inside=mat('coffin unlit inner wood','#15141a');inside.emissiveColor=C('#121116');inside.backFaceCulling=false;
 const inkred=mat('weathered red ink line','#aa292c');inkred.emissiveColor=C('#6f191c');inkred.disableLighting=true;
 const cx=hx-1.48,cz=109.05,base=height(cx,cz)+.24;""")
patch("shell('hall tapered coffin body',[[cy,.60,.43,2.03],[cy+.48,.76,.55,2.17]],lacquer);","shell('hall tapered coffin body',[[cy,.60,.43,2.03],[cy+.48,.76,.55,2.17]],black);")
patch("shell('hall coffin lid',[[cy+.48,.83,.62,2.24],[cy+.63,.65,.45,2.12]],timber);","shell('hall coffin lid',[[cy+.48,.83,.62,2.24],[cy+.63,.65,.45,2.12]],black);")
patch(" const ax=hx+1.55,az=110.8,ay=height(ax,az);", """ // Two new coffins in the extended side bays. Existing plot coffin and altar stay fixed.
 const extra=[];
 function coffinAt(xx,zz,opened){
  const y=height(xx,zz)+.31,p=[],ix=[],rings=[[y,.72,2.05],[y+.50,.88,2.24],[y+.50,.70,2.06],[y+.08,.60,1.96]];
  for(const [h,w,d] of rings)p.push(xx-w/2,h,zz-d/2,xx+w/2,h,zz-d/2,xx+w/2,h,zz+d/2,xx-w/2,h,zz+d/2);
  for(let j=0;j<3;j++)for(let k=0;k<4;k++){const a=j*4+k,b=j*4+(k+1)%4;ix.push(a,b,b+4,a,b+4,a+4);}
  ix.push(0,2,1,0,3,2,12,13,14,12,14,15);
  const q=mesh(opened?'half-open hollow coffin':'red-line hollow coffin',p,ix,null,null,black);q.material.backFaceCulling=false;parts.push(q);
  // A real dark cavity floor lies below the rim, not a painted opening.
  block('coffin dark interior floor',xx,y+.085,zz,.59,.01,1.95,inside);
  const shift=opened?.43:0,lx=xx+shift;
  const lid=block(opened?'offset half-open black lid':'closed black lid',lx,y+.58,zz,.96,.16,2.32,black);
  for(const dz of [-.68,.68]){const gz=zz+dz,gy=height(xx,gz);block('side coffin trestle',xx,(gy+y)/2,gz,1.12,y-gy,.23,timber);}
  const proxy={x:xx+shift/2,z:zz,w:1.10+shift,d:2.36};boxes.push(proxy);obstacles.push(proxy);
  const ties=[];
  function cord(a,b){const q=pole('red ink cord',V(...a),V(...b),.011,.011,inkred,6);parts.push(q);ties.push(q);}
  if(!opened){
   for(const dz of [-.86,-.43,0,.43,.86]){const zt=zz+dz;
    cord([xx-.49,y+.665,zt],[xx+.49,y+.665,zt]);
    for(const side of [-1,1])cord([xx+side*.49,y+.665,zt],[xx+side*.37,y+.025,zt]);
   }
   for(const dx of [-.25,.25])cord([xx+dx,y+.665,zz-1.17],[xx+dx,y+.665,zz+1.17]);
  }
  const info={x:xx,y,z:zz,opened,shift,opening:opened?shift-.04:0,proxy,cords:ties.length,lid,body:q};extra.push(info);return info;
 }
 const bound=coffinAt(hx-4.10,108.85,false),open=coffinAt(hx+4.10,108.85,true);
 // One small actual bat, folded at emergence, then spreads wings and escapes through the front.
 const batMat=mat('hall bat dark membrane','#34313b');batMat.emissiveColor=C('#25232e');batMat.backFaceCulling=false;
 const batBody=mat('hall bat body','#28262c');batBody.emissiveColor=C('#1a191e');
 const bat=new B.TransformNode('coffin bat',scene);
 const body=ell('coffin bat torso',0,0,0,.12,.11,.24,batBody,6);body.parent=bat;
 const head=ell('coffin bat head',0,.028,-.13,.09,.095,.10,batBody,5);head.parent=bat;
 const wings=[];
 for(const side of [-1,1]){
  const pivot=new B.TransformNode('coffin bat wing hinge',scene);pivot.parent=bat;
  const q=mesh('coffin bat membrane',[0,0,-.10,side*.16,.02,-.20,side*.39,0,-.12,side*.28,0,.02,side*.36,0,.10,side*.14,0,.08,0,0,.12],[0,1,2,0,2,3,0,3,5,3,4,5,0,5,6],null,null,batMat);q.parent=pivot;wings.push(pivot);
 }
 bat.setEnabled(false);let startledAt=null,events=[],activeSound=null,armed=true;
 function startlePCM(rate=24000){
  const squeak=haunt.pcm('bat',rate),n=Math.floor(rate*.78),out=new Float32Array(n);let seed=0x12d3456,low=0;
  for(let i=0;i<n;i++){let t=i/rate;seed=(Math.imul(seed,1664525)+1013904223)>>>0;let white=seed/2147483648-1;low=.81*low+.19*white;let phase=t%.115,envelope=Math.exp(-phase/.028)*Math.exp(-t/.42),attack=Math.min(1,t/.008);
   out[i]=Math.max(-.85,Math.min(.85,attack*((white-low)*envelope*.28+(squeak[i]||0)*.66)));
  }return out;
 }
 function playStartle(){
  if(!audio||!master||audio.state!=='running'||master.gain.value===0)return false;
  const pcm=startlePCM(audio.sampleRate),buf=audio.createBuffer(1,pcm.length,audio.sampleRate);buf.getChannelData(0).set(pcm);
  const src=audio.createBufferSource(),gain=audio.createGain(),pan=audio.createStereoPanner?audio.createStereoPanner():null;
  src.buffer=buf;gain.gain.value=.66/(1+.10*Math.hypot(x-open.x,z-open.z));src.connect(gain);
  if(pan){pan.pan.value=clamp(((open.x-x)*Math.cos(yaw)-(open.z-z)*Math.sin(yaw))*.45,-.85,.85);gain.connect(pan).connect(master);}else gain.connect(master);
  activeSound=src;src.onended=()=>{src.disconnect();gain.disconnect();if(pan)pan.disconnect();if(activeSound===src)activeSound=null;};src.start();return true;
 }
 function step(dt){
  const dist=Math.hypot(x-open.x,z-open.z);
  if(dist>2.5)armed=true;
  if(dt>0&&armed&&startledAt===null&&dist<1.85){
   startledAt=elapsed;armed=false;events.push({at:elapsed,kind:'bat',audio:playStartle(),origin:[open.x-.27,open.y+.52,open.z]});
  }
  const age=startledAt===null?-1:elapsed-startledAt;
  bat.setEnabled(age>=0&&age<1.85);
  if(age>=0&&age<1.85){
   const q=Math.min(1,age/.35),px=open.x-.27+.17*Math.sin(age*2.2),pz=open.z-age*2.25,py=open.y+.52+Math.min(1.42,age*1.75);
   bat.position.set(px,py,pz);bat.rotation.y=0;bat.scaling.setAll(.65+.35*q);
   for(let k=0;k<2;k++)wings[k].rotation.z=(k===0?-1:1)*(1-q)*1.40+Math.sin(age*32)*(k===0?1:-1)*.77*q;
  }
 }
 function resetStartle(){if(activeSound){try{activeSound.stop()}catch(e){}activeSound=null;}startledAt=null;events=[];armed=true;bat.setEnabled(false);}
 function hallExtra(){return {width:11.3,depth:6.4,coffins:[{kind:'plot',x:cx,z:cz,color:black.name},...extra.map(a=>({kind:a.opened?'ajar':'red-line',x:a.x,y:a.y,z:a.z,shift:a.shift,opening:a.opening,cords:a.cords,proxy:{...a.proxy}}))],scare:{events:events.map(e=>({...e})),active:bat.isEnabled(),position:bat.position.asArray(),wings:wings.map(q=>q.rotation.z),audioReady:!!audio&&audio.state==='running',soundActive:!!activeSound}};}
 const ax=hx+1.55,az=110.8,ay=height(ax,az);""")
patch("return {center:[hx,hy,hz],coffin:", "return {extra:hallExtra(),center:[hx,hy,hz],coffin:")
patch("function reset(){observed=sealObserved=linked=registerRead=false;focus=null;clue.textContent='';sync();}","function reset(){resetStartle();observed=sealObserved=linked=registerRead=false;focus=null;clue.textContent='';sync();}")
patch("return {inspect,interact,sync,reset};","return {inspect,interact,sync,reset,step,startlePCM};")
patch("visitors.step(dt,elapsed);mortuary.sync();","visitors.step(dt,elapsed);mortuary.step(dt);mortuary.sync();")
patch("mortuary:()=>mortuary.inspect(),roadStory:","mortuary:()=>mortuary.inspect(),hallPCM:(rate=24000)=>Array.from(mortuary.startlePCM(rate)),roadStory:")
patch('V0.24 · 残簿无名','V0.25 · 黑棺惊羽')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1,b[:100]
 rev=rev.replace(b,a,1)
assert rev==S
(E/'S.html').write_text(S);(E/'D.html').write_text(s)
(E/'hall-build.json').write_text(json.dumps({'S':sha(S),'D':sha(s),'reversible':True,'scope':'widen existing hall, black coffin, one red-line and one hollow ajar coffin, one-shot bat and spatial PCM sound; existing story and exterior unchanged'},indent=2))
