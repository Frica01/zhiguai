import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
D=pathlib.Path('_base/D.html').read_text();s=D
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(D)=='60d1fd72f768b594adb5cf53bb6817312440722f54eb0fec7528c23e9e04eedb'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch(" bat.setEnabled(false);let startledAt=null,events=[],activeSound=null,armed=true;", """ bat.setEnabled(false);let startledAt=null,events=[],activeSound=null,armed=true;
 // Isolated trial: choose a distinct animal via query parameter; normal entry still uses bat.
 const requested=new URLSearchParams(location.search).get('scare'),variant=['cat','mouse'].includes(requested)?requested:'bat';
 const fur=mat('animal dark coat','#252329');fur.emissiveColor=C('#232127');fur.specularColor=C('#19191c');
 const innerEar=mat('animal ear shadow','#51434b');innerEar.emissiveColor=C('#302831');
 const eye=mat('animal dim eye','#a8a05f');eye.emissiveColor=C('#817d4e');eye.disableLighting=true;
 function quadruped(kind){
  const cat=kind==='cat',root=new B.TransformNode('coffin '+kind,scene),legs=[],w=cat?1:.36;
  function e(n,x,y,z,a,b,c,m=fur,seg=8,parent=root){const q=ell(kind+' '+n,x*w,y*w,z*w,a*w,b*w,c*w,m,seg);q.parent=parent;return q;}
  e('body',0,.27,.035,.22,.24,.47);e('chest',0,.27,-.14,.23,.27,.24);e('head',0,.35,-.27,.23,.22,.23);e('muzzle',0,.30,-.37,.13,.11,.13,innerEar);
  for(const side of [-1,1]){
   if(cat){const v=[side*.075*w,.42*w,-.24*w,side*.14*w,.43*w,-.25*w,side*.12*w,.59*w,-.27*w,side*.075*w,.42*w,-.20*w];const q=mesh('cat triangular ear',v,[0,1,2,0,2,3,1,3,2,0,3,1],null,null,fur);q.parent=root;}
   else{e('round ear',side*.102,.44,-.26,.12,.13,.055,innerEar);}
   e('eye',side*.068,.375,-.365,.035,.036,.028,eye,5);
   for(const zz of [-.155,.18]){
    const pivot=new B.TransformNode(kind+' leg pivot',scene);pivot.position.set(side*.073*w,.22*w,zz*w);pivot.parent=root;
    e('leg',0,-.086,0,.07,.21,.075,fur,6,pivot);e('paw',0,-.183,-.026,.075,.065,.112,fur,6,pivot);legs.push(pivot);
   }
  }
  const tail=new B.TransformNode(kind+' tail root',scene);tail.position.set(0,.28*w,.24*w);tail.parent=root;
  let last=V(0,0,0);for(let k=1;k<=5;k++){const t=k/5,p=V(.06*w*Math.sin(t*2),w*(cat?.19*Math.sin(t*1.8):-.16*t),w*(cat?.44:.64)*t);const q=pole(kind+' tail segment',last,p,w*(cat?.027:.018)*(1-.55*(k-1)/5),w*(cat?.027:.018)*(1-.55*k/5),fur,5);q.parent=tail;last=p;}
  root.setEnabled(false);return {root,legs,tail,kind};
 }
 const cat=quadruped('cat'),mouse=quadruped('mouse');
 function variantPCM(kind,rate=24000){
  if(kind==='bat')return startlePCM(rate);
  const n=Math.floor(rate*(kind==='cat'?.83:.49)),out=new Float32Array(n);let phase=0,seed=0x28a1c1,prev=0;
  for(let i=0;i<n;i++){
   const t=i/rate,T=n/rate,u=t/T,attack=Math.min(1,t/.012),decay=Math.min(1,(T-t)/.075);
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;const noise=seed/2147483648-1,high=noise-prev;prev=noise;
   const f=kind==='cat'?440+290*Math.sin(Math.PI*u)-135*u+20*Math.sin(2*Math.PI*t*11):2450+780*Math.sin(2*Math.PI*u*2.6);
   phase+=2*Math.PI*f/rate;
   const voice=kind==='cat'?(Math.sin(phase)+.43*Math.sin(2*phase)+.19*Math.sin(3*phase))*.18*Math.pow(Math.sin(Math.PI*u),.6):(.19*Math.sin(phase)+.05*Math.sin(2*phase))*Math.pow(Math.max(0,Math.sin(t*31)),2);
   const scrabble=.055*high*Math.exp(-(t%.085)/.017)*Math.exp(-t/.30);
   out[i]=Math.max(-.75,Math.min(.75,attack*decay*(voice+scrabble)));
  }return out;
 }
 function updateRunner(a,age){
  const isCat=a.kind==='cat',dur=isCat?2.35:1.72,active=age>=0&&age<dur;a.root.setEnabled(active);if(!active)return;
  const u=Math.min(1,age/.72),z=open.z-age*(isCat?2.4:3.05),xx=open.x-.28-(age>.55?Math.min(1.0,(age-.55)*.56):0),y0=open.y+.53;
  const ground=height(xx,z),y=ground+(1-u)*(y0-ground)+(isCat?.22:.08)*Math.sin(Math.PI*u);
  a.root.position.set(xx,y,z);a.root.rotation.y=0;
  for(let k=0;k<a.legs.length;k++)a.legs[k].rotation.x=Math.sin(age*(isCat?23:39)+((k===0||k===3)?0:Math.PI))*(.65*u);
  a.tail.rotation.y=.26*Math.sin(age*(isCat?8:15));
 }""")
patch("const pcm=startlePCM(audio.sampleRate),buf=", "const pcm=variantPCM(variant,audio.sampleRate),buf=")
patch("events.push({at:elapsed,kind:'bat',audio:playStartle()", "events.push({at:elapsed,kind:variant,audio:playStartle()")
patch("bat.setEnabled(age>=0&&age<1.85);\n  if(age>=0&&age<1.85){","bat.setEnabled(variant==='bat'&&age>=0&&age<1.85);\n  if(variant==='cat')updateRunner(cat,age);if(variant==='mouse')updateRunner(mouse,age);\n  if(variant==='bat'&&age>=0&&age<1.85){")
patch("events=[];armed=true;bat.setEnabled(false);}", "events=[];armed=true;bat.setEnabled(false);cat.root.setEnabled(false);mouse.root.setEnabled(false);}")
patch("scare:{events:events.map(e=>({...e})),active:bat.isEnabled()", "scare:{variant,runner:variant==='bat'?null:{active:(variant==='cat'?cat:mouse).root.isEnabled(),position:(variant==='cat'?cat:mouse).root.position.asArray(),legs:(variant==='cat'?cat:mouse).legs.map(q=>q.rotation.x)},events:events.map(e=>({...e})),active:bat.isEnabled()")
patch("return {inspect,interact,sync,reset,step,startlePCM};","return {inspect,interact,sync,reset,step,startlePCM,variantPCM};")
patch("hallPCM:(rate=24000)=>Array.from(mortuary.startlePCM(rate)),","hallPCM:(rate=24000)=>Array.from(mortuary.startlePCM(rate)),animalPCM:(kind,rate=24000)=>Array.from(mortuary.variantPCM(kind,rate)),")
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==D
(E/'A.html').write_text(s)
(E/'animals-build.json').write_text(json.dumps({'D':sha(D),'A':sha(s),'reversible':True,'scope':'independent selectable cat and mouse contrast prototypes; normal bat unchanged; no automatic production randomization'},indent=2))
