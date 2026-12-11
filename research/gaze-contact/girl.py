def patch(s, replace):
 s=replace(s,'const groups=new Map(),records=[];','const groups=new Map(),records=[],girlHeadGroups=new Map(),girlEyes=[];let girlRig=null;')
 s=replace(s,"q.isPickable=false;if(!groups.has(m))groups.set(m,[]);groups.get(m).push(q);}","""q.isPickable=false;
   if(kind==='girl'&&pts.every(v=>v[1]>=1.02)){
    if(m==='ink'&&pts.length===3&&pts.every(v=>v[1]>=1.207&&v[1]<=1.23&&v[2]===-.083)){girlEyes.push(q);return;}
    if(!girlHeadGroups.has(m))girlHeadGroups.set(m,[]);girlHeadGroups.get(m).push(q);return;
   }
   if(!groups.has(m))groups.set(m,[]);groups.get(m).push(q);}""")
 s=replace(s,"let triangles=0,meshes=0;\n for(const [m,list] of groups)","""let triangles=0,meshes=0;
 const girl=records.find(q=>q.kind==='girl'),pivot=V(girl.x,girl.y+1.02*girl.scale,girl.z),neck=new B.TransformNode('paper girl gaze neck',scene);neck.position.copyFrom(pivot);
 for(const [m,list] of girlHeadGroups){const q=B.Mesh.MergeMeshes(list,true,true,undefined,false,false);if(!q)throw Error('paper girl gaze head merge');q.parent=neck;q.position.copyFrom(pivot.scale(-1));q.isPickable=false;triangles+=q.getTotalIndices()/3;meshes++;}
 for(const q of girlEyes){q.parent=neck;q.position.copyFrom(pivot.scale(-1));triangles+=q.getTotalIndices()/3;meshes++;}
 girlRig={girl,pivot,neck,head:0,eye:0};
 for(const [m,list] of groups)""")
 s=replace(s,"return {inspect:()=>({boy:plan.boy,side:plan.side,records:records.map(q=>({...q})),triangles,meshes})};","""function girlGaze(dt,px,pz){const g=girlRig,r=g.girl,dx=px-r.x,dz=pz-r.z,d=Math.hypot(dx,dz),delta=Math.atan2(Math.sin(Math.atan2(-dx,-dz)-r.ang),Math.cos(Math.atan2(-dx,-dz)-r.ang)),limit=matchMedia('(prefers-reduced-motion: reduce)').matches?.28:.78,target=d<6&&d>.2&&Math.abs(delta)<1.7?clamp(delta,-limit,limit):0;
  g.head+=(target-g.head)*(1-Math.exp(-dt*3.3));g.eye+=(clamp(target-g.head,-.33,.33)-g.eye)*(1-Math.exp(-dt*12));g.neck.rotation.y=g.head;
  for(const q of girlEyes){let a=-g.eye*.022*r.scale;q.position.set(-g.pivot.x+Math.cos(r.ang)*a,-g.pivot.y,-g.pivot.z-Math.sin(r.ang)*a);}}
 function girlReset(){const g=girlRig;g.head=g.eye=0;g.neck.rotation.y=0;for(const q of girlEyes)q.position.copyFrom(g.pivot.scale(-1));}
 function girlInfo(){const g=girlRig;return {x:g.girl.x,z:g.girl.z,ang:g.girl.ang,head:g.head,eye:g.eye,neck:g.neck.rotation.y,eyes:girlEyes.map(q=>q.position.asArray()),eyeCount:girlEyes.length};}
 return {inspect:()=>({boy:plan.boy,side:plan.side,records:records.map(q=>({...q})),triangles,meshes}),girlGaze,girlReset,girlInfo};""")
 s=replace(s,'festival.tick(elapsed,x,z);perspective.apply(hop)','festival.tick(elapsed,x,z);paperSet.girlGaze(dt,x,z);perspective.apply(hop)')
 s=replace(s,'festival.reset();setPause(false);','festival.reset();paperSet.girlReset();setPause(false);')
 s=replace(s,'window.qa={moundBudget:','window.qa={paperGirlGaze:()=>paperSet.girlInfo(),moundBudget:')
 return s
