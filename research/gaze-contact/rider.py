def patch(s,replace):
 s=replace(s,"torso.position=V(-.11,.92,0)","torso.position=V(-.11,1.02,0)")
 s=replace(s,"[[-.23,.94,k*.10],[.09,.94,k*.10]","[[-.23,1.04,k*.10],[.09,1.04,k*.10]")
 s=replace(s,"head.position=V(0,.43,0)","head.position=V(0,.43,0);head.scaling.setAll(1.12)")
 s=replace(s,"for(const k of [-1,1]){facet('rider black eye',head,[[.123,.15,k*.055],[.123,.17,k*.023],[.123,.13,k*.023]],[0,1,2],'ink');}","const riderEyes=[];for(const k of [-1,1]){riderEyes.push(facet('rider black eye',head,[[.123,.15,k*.055],[.123,.17,k*.023],[.123,.13,k*.023]],[0,1,2],'ink'));}")
 s=replace(s,"quad('rider paper whip strip',whip","const strip=quad('rider paper whip strip',whip")
 s=replace(s,"quad('rider whip tip',whip","const tail=quad('rider whip tip',whip")
 s=replace(s,"let whipAngle=0;","""let whipAngle=0,riderHead=0,riderEye=0,contactDistance=null,contactPhase=0,contactCount=0,lastContactBeat=-1,impact=0,tipWorld=null,rumpWorld=null;
 const stripOrig=Array.from(strip.getVerticesData(B.VertexBuffer.PositionKind)),tailOrig=Array.from(tail.getVerticesData(B.VertexBuffer.PositionKind));
 for(const q of [strip,tail]){q.setVerticesData(B.VertexBuffer.PositionKind,q.getVerticesData(B.VertexBuffer.PositionKind),true);q.setVerticesData(B.VertexBuffer.NormalKind,q.getVerticesData(B.VertexBuffer.NormalKind),true);}
 // Pick a real rear flank vertex from the existing horse shell, rather than an imaginary contact marker.
 const shell=horseParts.flatMap(p=>{const a=[];for(let i=0;i<p.local.length;i+=3)a.push(p.local.slice(i,i+3));return a;});
 const rump=shell.filter(v=>v[0]<-.20&&v[1]>.62&&v[1]<.98&&v[2]<-.08).sort((a,b)=>Math.hypot(a[0]+.31,a[1]-.79,a[2]+.19)-Math.hypot(b[0]+.31,b[1]-.79,b[2]+.19))[0];
 if(!rump)throw Error('horse rear flank missing');
 function setStrip(q,p){q.updateVerticesData(B.VertexBuffer.PositionKind,p,true);const n=[];B.VertexData.ComputeNormals(p,q.getIndices(),n);q.updateVerticesData(B.VertexBuffer.NormalKind,n);}
 function riderLook(dt,px,pz){const dx=px-horseRig.x,dz=pz-horseRig.z,d=Math.hypot(dx,dz),delta=Math.atan2(Math.sin(Math.atan2(-dz,dx)-horseRig.ang),Math.cos(Math.atan2(-dz,dx)-horseRig.ang)),limit=reduced()?.28:.78,target=d<6&&d>.2&&Math.abs(delta)<1.7?clamp(delta,-limit,limit):0;
 riderHead+=(target-riderHead)*(1-Math.exp(-dt*3.3));riderEye+=(clamp(target-riderHead,-.33,.33)-riderEye)*(1-Math.exp(-dt*12));head.rotation.y=riderHead;for(const q of riderEyes)q.position.z=-riderEye*.022;}
 function whipContact(){
  const p=horseRig.pt(...deform(...rump));rumpWorld=V(...p);whip.computeWorldMatrix(true);const world=whip.getWorldMatrix(),inv=world.clone().invert(),target=B.Vector3.TransformCoordinates(rumpWorld,inv);
  contactPhase=active?energy*Math.max(0,1-Math.abs(beatPhase-.42)/.15):0;
  const w=contactPhase>.88?1:contactPhase,tip=B.Vector3.Lerp(V(-.55,-.04,-.06),target,w),mid=B.Vector3.Lerp(V(-.29,.1625,-.02),tip.scale(.50).add(V(0,.065,0)),w);
  setStrip(strip,[0,0,0,mid.x+.012,mid.y+.008,mid.z,mid.x-.012,mid.y-.008,mid.z,-.015,-.018,0]);
  setStrip(tail,[mid.x+.012,mid.y+.008,mid.z,tip.x,tip.y,tip.z,tip.x,tip.y-.018,tip.z,mid.x-.012,mid.y-.008,mid.z]);
  const actual=tail.getVerticesData(B.VertexBuffer.PositionKind);tipWorld=B.Vector3.TransformCoordinates(V(actual[3],actual[4],actual[5]),world);
  contactDistance=B.Vector3.Distance(tipWorld,rumpWorld);const beat=Math.floor(clock/2.4);
  if(w===1&&contactDistance<.025&&beat!==lastContactBeat){contactCount++;lastContactBeat=beat;impact=1;}
 }
 function resetRiderDetails(){riderHead=riderEye=contactPhase=contactCount=impact=0;lastContactBeat=-1;contactDistance=null;tipWorld=rumpWorld=null;head.rotation.y=0;for(const q of riderEyes)q.position.z=0;setStrip(strip,stripOrig);setStrip(tail,tailOrig);}
 """)
 s=replace(s,"bob=energy*(.035+.016*Math.max(0,Math.sin(clock*2*Math.PI*3.1)))","impact*=Math.exp(-dt*7);bob=energy*(.035+.016*Math.max(0,Math.sin(clock*2*Math.PI*3.1))+.025*impact)")
 s=replace(s,"whip.rotation.z=-.28*energy*Math.sin(beatPhase*2*Math.PI-.5);","whip.rotation.z=-.28*energy*Math.sin(beatPhase*2*Math.PI-.5);riderLook(dt,px,pz);whipContact();")
 s=replace(s,"whipAngle=0;}\n // Faceted","whipAngle=0;resetRiderDetails();}\n // Faceted")
 s=replace(s,"angle:whipAngle,seat:rr.position.asArray()","angle:whipAngle,seat:rr.position.asArray(),head:riderHead,eye:riderEye,headActual:head.rotation.y,eyes:riderEyes.map(q=>q.position.z),contactDistance,contactPhase,contactCount,impact,tip:tipWorld?.asArray(),rump:rumpWorld?.asArray()")
 return s
