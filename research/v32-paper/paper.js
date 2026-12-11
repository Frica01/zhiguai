
// V0.32: one complete paper effigy set in existing roadside negative space.
// Original folded paper geometry, no imported photograph or extra collision.
const paperSet=(()=>{
 const ps=haunt.inspect().props,old=ps.filter(p=>p.kind==='paper effigy');
 const palette={ivory:mat('paper set faded ivory','#a49b83'),rose:mat('paper set faded crimson','#a75c55'),ink:mat('paper set soot ink','#2c2830'),jade:mat('paper set faded green','#647c6b'),gold:mat('paper set ochre trim','#b29a5f')};
 for(const m of Object.values(palette)){m.backFaceCulling=false;m.emissiveColor=m.diffuseColor.scale(m===palette.ivory?.04:.12);}
 const groups=new Map(),records=[];
 function floor(x,z){let u=x/1.7+62,v=(z+25)/1.5,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,X=(i-62)*1.7,Z=-25+j*1.5;let h00=height(X,Z),h10=height(X+1.7,Z),h01=height(X,Z+1.5),h11=height(X+1.7,Z+1.5);return a+b<=1?h00+a*(h10-h00)+b*(h01-h00):h11+(1-a)*(h01-h11)+(1-b)*(h10-h11)}
 function free(x,z,r){return Math.abs(x-path(z))>=r+2.35&&solids.every(a=>Math.hypot(x-a.x,z-a.z)>a.r+r+.12)&&boxes.every(a=>Math.abs(x-a.x)>a.w/2+r||Math.abs(z-a.z)>a.d/2+r)&&ps.every(a=>Math.hypot(x-a.x,z-a.z)>a.radius+r+.08);}
 let plan=null;
 for(const boy of [...old].sort((a,b)=>Math.abs(a.z-29)-Math.abs(b.z-29))){
  const side=Math.sign(boy.x-path(boy.z));
  for(const sign of [-1,1])for(const off of [0,.25,.5,.75,1]){
   const gz=boy.z+sign*1.13,gx=path(gz)+side*(Math.abs(boy.x-path(boy.z))+off);
   const hz=boy.z-sign*1.55,hx=path(hz)+side*(Math.abs(boy.x-path(boy.z))+.25+off);
   if(free(gx,gz,.43)&&free(hx,hz,.74)&&Math.hypot(gx-hx,gz-hz)>1.25){plan={boy,gx,gz,hx,hz,side};break;}
  }
  if(plan)break;
 }
 if(!plan)throw Error('paper set placement unavailable; preserve existing scene');
 function artist(x,z,ang,scale,kind){
  const y=floor(x,z),c=Math.cos(ang),s=Math.sin(ang);
  const pt=(a,b,d)=>[x+scale*(a*c+d*s),y+scale*b,z+scale*(-a*s+d*c)];
  function poly(m,pts){let p=pts.flatMap(q=>pt(...q)),ix=[];for(let i=1;i<pts.length-1;i++)ix.push(0,i,i+1);let q=mesh('paper set '+kind,p,ix,null,null,palette[m]);q.isPickable=false;if(!groups.has(m))groups.set(m,[]);groups.get(m).push(q);}
  function prism(m,outline,d){poly(m,outline.map(([a,b])=>[a,b,-d]));poly(m,outline.map(([a,b])=>[a,b,d]));for(let i=0;i<outline.length;i++){const a=outline[i],b=outline[(i+1)%outline.length];poly(m,[[...a,-d],[...b,-d],[...b,d],[...a,d]]);}}
  if(kind==='girl'){
   prism('ink',[[-.17,0],[.17,0],[.16,.09],[-.16,.09]],.075);
   // Folded skirt facets, contrasting paper bodice and side seams.
   for(let i=0;i<6;i++){const a=-.3+i*.1,b=a+.1,t=-.14+i*.0467;for(const side of [-1,1])poly(i%3===0?'gold':'rose',[[a,.09,side*.10],[b,.09,side*.10],[t+.0467,.69,side*.075],[t,.69,side*.075]]);}
   prism('jade',[[-.17,.69],[.17,.69],[.18,1],[-.18,1]],.077);
   for(const sign of [-1,1])prism('rose',[[sign*.16,.99],[sign*.32,.83],[sign*.29,.57],[sign*.15,.66]],.06);
   prism('ivory',[[-.13,1.02],[-.18,1.19],[-.13,1.36],[.13,1.36],[.18,1.19],[.13,1.02]],.08);
   prism('ink',[[-.18,1.29],[-.16,1.40],[.16,1.40],[.18,1.29]],.087);
   for(const sign of [-1,1]){
    prism('ink',[[sign*.13,1.36],[sign*.24,1.46],[sign*.28,1.37],[sign*.18,1.30]],.07);
    poly('ink',[[sign*.09-.027,1.23,-.083],[sign*.09+.027,1.23,-.083],[sign*.09,1.207,-.083]]);
    poly('rose',[[sign*.11-.03,1.16,-.083],[sign*.11+.03,1.16,-.083],[sign*.11,1.13,-.083]]);
   }
   poly('rose',[[-.037,1.09,-.083],[.037,1.09,-.083],[0,1.07,-.083]]);
  }else{
   // Horse is a hollow-looking faceted paper sculpture, not a living animal.
   // Side profile extruded with angular head, four separate tapered legs and flat paper saddle.
   prism('ivory',[[-.48,.46],[-.50,.74],[-.23,.85],[.30,.81],[.43,.60],[.35,.46]],.18);
   prism('ivory',[[.18,.65],[.31,1.18],[.50,1.31],[.64,1.16],[.57,1.03],[.45,.98],[.39,.60]],.10);
   for(const side of [-1,1])for(const a of [-.33,.27]){
    const d=side*.125;poly('ivory',[[a-.07,.50,d-.05],[a+.07,.50,d-.05],[a+.045,.06,d-.05],[a-.045,.06,d-.05]]);
    poly('ivory',[[a-.07,.50,d+.05],[a+.07,.50,d+.05],[a+.045,.06,d+.05],[a-.045,.06,d+.05]]);
    poly('ink',[[a-.055,.06,d-.055],[a+.055,.06,d-.055],[a+.055,0,d+.055],[a-.055,0,d+.055]]);
   }
   prism('ink',[[.34,1.16],[.32,1.42],[.41,1.38],[.44,1.19]],.07);
   prism('ink',[[-.48,.76],[-.66,.73],[-.74,.36],[-.63,.39]],.05);
   for(const side of [-1,1]){
    poly('rose',[[-.26,.81,side*.19],[.13,.81,side*.19],[.20,.52,side*.19],[-.22,.52,side*.19]]);
    poly('gold',[[-.24,.57,side*.191],[.18,.57,side*.191],[.17,.53,side*.191],[-.23,.53,side*.191]]);
    poly('ink',[[.47,1.20,side*.101],[.52,1.20,side*.101],[.49,1.17,side*.101]]);
    poly('rose',[[.51,1.10,side*.101],[.56,1.10,side*.101],[.49,.99,side*.101],[.45,1.01,side*.101]]);
   }
   poly('rose',[[-.26,.81,-.19],[.13,.81,-.19],[.13,.81,.19],[-.26,.81,.19]]);
  }
  records.push({kind,x,z,y,ang,scale});
 }
 artist(plan.gx,plan.gz,plan.side*.24,.91,'girl');
 // Long side faces the path; orient horse in the same ceremonial grouping.
 artist(plan.hx,plan.hz,plan.side*Math.PI/2,.90,'horse');
 let triangles=0,meshes=0;
 for(const [m,list] of groups){const q=B.Mesh.MergeMeshes(list,true,true,undefined,false,false);if(!q)throw Error('paper set merge');q.name='paper set '+m;q.isPickable=false;q.freezeWorldMatrix();triangles+=q.getTotalIndices()/3;meshes++;}
 return {inspect:()=>({boy:plan.boy,side:plan.side,records:records.map(q=>({...q})),triangles,meshes})};
})();
