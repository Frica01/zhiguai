// Source-study original low-poly reconstruction; not a scan or an exact replica.
// Met 1979.438, Northern Wei/Northern Qi painted earthenware tomb guardian.
// Static intersecting closed loft components, compact allocation; local +Z faces forward.
const GUARDIAN_SOURCE='MET-1979.438';
function guardianBuild(){
 const root=group('real-source tomb guardian',3.15,0,5.75);root.rotation.y=-Math.PI/2;root.scaling.setAll(1.12);
 const clay={p:[],i:[]},ivory={p:[],i:[]},eyes={p:[],i:[]};
 function loft(out,sections,n=7){
  const b=out.p.length/3,centers=sections.map(s=>V(s[0],s[1],s[2]));
  for(let k=0;k<sections.length;k++){
   const s=sections[k],d=centers[Math.min(k+1,sections.length-1)].subtract(centers[Math.max(0,k-1)]).normalize();
   let u=V(1,0,0).subtract(d.scale(d.x));if(u.lengthSquared()<.01)u=V(0,1,0).subtract(d.scale(d.y));u.normalize();const v=B.Vector3.Cross(d,u).normalize();
   for(let j=0;j<n;j++){const a=j*2*Math.PI/n,p=centers[k].add(u.scale(s[3]*Math.cos(a))).add(v.scale(s[4]*Math.sin(a)));out.p.push(p.x,p.y,p.z);}
  }
  for(let k=0;k<sections.length-1;k++)for(let j=0;j<n;j++){const a=b+k*n+j,c=b+k*n+(j+1)%n;out.i.push(a,c,a+n,c,c+n,a+n);}
  for(const k of [0,sections.length-1]){const id=out.p.length/3,c=centers[k];out.p.push(c.x,c.y,c.z);for(let j=0;j<n;j++){const a=b+k*n+j,z=b+k*n+(j+1)%n;out.i.push(...(k===0?[id,z,a]:[id,a,z]));}}
 }
 // Elongated arched back and crouched hindquarters: the open space under belly is a key silhouette.
 loft(clay,[[0,.25,-.44,.12,.17],[0,.43,-.34,.18,.22],[0,.58,-.18,.19,.19],[0,.63,.02,.17,.16],[0,.62,.18,.15,.15],[0,.70,.30,.14,.12]],8);
 for(const s of [-1,1]){
  loft(clay,[[s*.13,.60,.18,.097,.085],[s*.16,.40,.29,.061,.060],[s*.19,.16,.47,.057,.058],[s*.19,.075,.52,.084,.048]],6);
  loft(clay,[[s*.11,.41,-.30,.12,.11],[s*.17,.24,-.42,.10,.105],[s*.18,.17,-.27,.061,.065],[s*.18,.075,-.19,.09,.047]],6);
  // Long forward paws with broad toe mass.
  loft(clay,[[s*.19,.072,.44,.078,.047],[s*.19,.056,.61,.10,.045]],6);
 }
 // Skull, protruding muzzle and separate lower jaw preserve a negative-space mouth.
 loft(clay,[[0,.70,.24,.12,.12],[0,.75,.33,.16,.125],[0,.76,.43,.145,.102],[0,.73,.53,.12,.065]],8);
 loft(clay,[[0,.72,.39,.13,.065],[0,.70,.55,.12,.055],[0,.67,.59,.095,.035]],7);
 loft(clay,[[0,.62,.37,.10,.045],[0,.55,.46,.085,.032],[0,.54,.56,.08,.03],[0,.60,.61,.045,.025]],7);
 for(const s of [-1,1]){
  loft(clay,[[s*.115,.78,.29,.054,.045],[s*.16,.88,.27,.044,.036],[s*.17,.91,.26,.012,.015]],5);
  loft(ivory,[[s*.085,.665,.53,.019,.018],[s*.083,.60,.55,.008,.008],[s*.08,.583,.54,.002,.003]],5);
  loft(eyes,[[s*.112,.775,.453,.030,.025],[s*.121,.775,.48,.024,.021]],5);
 }
 // Three tall curved dorsal blades: silhouettes from front and side reference photos.
 for(const [z,y,h] of [[-.30,.60,.27],[-.14,.72,.34],[.04,.76,.37]]){
  loft(clay,[[0,y,z,.043,.082],[0,y+h*.45,z-.025,.032,.064],[0,y+h*.84,z+.025,.016,.031],[0,y+h,z+.08,.005,.008]],5);
 }
 // Low rectangular ceramic mounting slab, fixed at ground level, original reference proportion.
 const slab=box('guardian ceramic plinth',0,.018,.07,.52,.036,1.20,mat('guardian plinth','#796253'),root);
 function make(name,g,m,weather){
  const o=new B.Mesh(name,scene),d=new B.VertexData();d.positions=g.p;d.indices=g.i;const normals=[];B.VertexData.ComputeNormals(g.p,g.i,normals,{useRightHandedSystem:true});d.normals=normals;d.applyToMesh(o);finish(o,0,0,0,m,root);
  if(weather){const p=o.getVerticesData(B.VertexBuffer.PositionKind),colors=[];for(let k=0;k<p.length;k+=3){const x=p[k],y=p[k+1],z=p[k+2],v=.5+.5*Math.sin(x*43+y*27+Math.sin(z*39)*2.1);const w=.5+.5*Math.sin(z*23-x*31+y*37);colors.push(.75+.22*v,.60+.28*w,.52+.25*w,1);}o.setVerticesData(B.VertexBuffer.ColorKind,colors,false);}
  return o;
 }
 const body=make('guardian arched ceramic',clay,mat('guardian painted clay','#e2b591'),true),fangs=make('guardian fangs',ivory,mat('guardian tooth','#d7c5a6'),false);
 const eyeMat=mat('guardian amber eyes','#78553d');eyeMat.emissiveColor=C('#000000');const pupils=make('guardian eyes',eyes,eyeMat,false);
 return {root,parts:[slab,body,fangs,pupils],eyeMat,glow:0,saved:null};
}
function guardianStep(g,gust){if(!g)return;g.glow=gust<1e-12?0:.7*gust;g.eyeMat.emissiveColor=C('#d66a32').scale(g.glow);}
function guardianInspect(g){
 if(!g)return null;const bounds=[];let triangles=0,finite=true,validIndices=true,nondegenerate=true;
 for(const m of g.parts){m.computeWorldMatrix(true);const v=m.getVerticesData(B.VertexBuffer.PositionKind),ix=m.getIndices();triangles+=ix.length/3;
  finite=finite&&Array.from(v).every(Number.isFinite);validIndices=validIndices&&Array.from(ix).every(i=>Number.isInteger(i)&&i>=0&&i<v.length/3);
  for(let j=0;j<ix.length;j+=3){const a=B.Vector3.FromArray(v,ix[j]*3),b=B.Vector3.FromArray(v,ix[j+1]*3),c=B.Vector3.FromArray(v,ix[j+2]*3);if(B.Vector3.Cross(b.subtract(a),c.subtract(a)).lengthSquared()<1e-15)nondegenerate=false;}
  const b=m.getBoundingInfo().boundingBox;bounds.push({name:m.name,min:b.minimumWorld.asArray(),max:b.maximumWorld.asArray()});}
 return {source:GUARDIAN_SOURCE,triangles,meshes:g.parts.length,finite,validIndices,nondegenerate,bounds,root:g.root.position.asArray(),glow:g.glow,emissive:g.eyeMat.emissiveColor.asArray()};
}
// QA camera only: no new player controls and no simulation advancement.
function guardianDetail(view){const g=moonWild?.guardian;if(!g)return false;
 if(view==='restore'){if(!g.saved)return false;cam.target=g.saved.target;cam.alpha=g.saved.alpha;cam.beta=g.saved.beta;cam.radius=g.saved.radius;g.saved=null;return true;}
 if(!g.saved)g.saved={target:cam.target.clone(),alpha:cam.alpha,beta:cam.beta,radius:cam.radius};
 cam.target=g.root.position.add(V(0,.65,0));cam.alpha=view==='front'?Math.PI:Math.PI/2;cam.beta=1.32;cam.radius=2.1;return true;
}
