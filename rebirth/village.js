/* Original REBIRTH I. Babylon 9.38.1; one courtyard; no external runtime network. */
(async()=>{'use strict';
const historical=await Promise.all(FOLK_ART.map(async a=>{const images={};for(const [k,v] of Object.entries(a.images)){const im=new Image();im.src=v;await im.decode();images[k]=im;}return {id:a.id,sha256:a.sha256,images};}));
const B=BABYLON, V=(x,y,z)=>new B.Vector3(x,y,z), C=h=>B.Color3.FromHexString(h), $=s=>document.getElementById(s), canvas=$('view');
const engine=new B.Engine(canvas,true,{preserveDrawingBuffer:true,stencil:true,antialias:true},true);engine.setHardwareScalingLevel(Math.max(1,Math.min(2,window.devicePixelRatio/1.5)));
const scene=new B.Scene(engine);scene.clearColor=B.Color4.FromHexString('#d9e8d8ff');scene.fogMode=B.Scene.FOGMODE_EXP2;scene.fogDensity=.018;scene.fogColor=C('#d9e8d8');scene.ambientColor=C('#c0c8b8');
const cam=new B.FreeCamera('courtyard camera',V(4.3,7.6,-13.5),scene);cam.setTarget(V(0,1.1,.6));cam.fov=.69;cam.minZ=.1;cam.maxZ=140;
const sky=new B.HemisphericLight('soft reflected sunlight',V(-.3,1,-.2),scene);sky.intensity=.65;sky.diffuse=C('#fff6e7');sky.groundColor=C('#82948a');const sun=new B.DirectionalLight('spring sun',V(.55,-1,.45),scene);sun.position=V(-9,14,-8);sun.intensity=.88;sun.diffuse=C('#fff4dc');const shadows=new B.ShadowGenerator(1024,sun);shadows.usePercentageCloserFiltering=true;shadows.filteringQuality=B.ShadowGenerator.QUALITY_LOW;shadows.bias=.0007;shadows.normalBias=.025;shadows.darkness=.34;
let seed=73;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};const mix=(a,b,t)=>a+(b-a)*t;
const mats={};function mat(name,hex,tex=null){const m=new B.StandardMaterial(name,scene);m.diffuseColor=C(hex);m.specularColor=C('#171c19');m.specularPower=36;if(tex)m.diffuseTexture=tex;return mats[name]=m}
function tex(name,w,h,paint){const t=new B.DynamicTexture(name,{width:w,height:h},scene,true);const c=t.getContext();paint(c,w,h);t.update();t.anisotropicFilteringLevel=4;return t}
function fill(c,co,x,y,w,h){c.fillStyle=co;c.fillRect(x,y,w,h)}
function paper(c,w,h,base='#e8d5a5'){fill(c,base,0,0,w,h);for(let i=0;i<8000;i++){c.fillStyle=i%3?'rgba(94,68,39,.055)':'rgba(255,255,239,.22)';c.fillRect(rand()*w,rand()*h,1+rand()*5,1+rand()*2)}}
function path(c,pts,fillColor,stroke='#4d3b2c',width=4){c.beginPath();c.moveTo(...pts[0]);for(const p of pts.slice(1))c.lineTo(...p);c.closePath();if(fillColor){c.fillStyle=fillColor;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.lineJoin='round';c.stroke()}}
function line(c,pts,co,w){c.beginPath();c.moveTo(...pts[0]);for(const p of pts.slice(1))c.lineTo(...p);c.strokeStyle=co;c.lineWidth=w;c.lineCap='round';c.stroke()}
function oval(c,x,y,rx,ry,co,st=null,w=3){c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fillStyle=co;c.fill();if(st){c.strokeStyle=st;c.lineWidth=w;c.stroke()}}
const plasterT=tex('limewash grain',256,256,(c,w,h)=>{paper(c,w,h,'#eee1c3');for(let i=0;i<20;i++){const y=rand()*h;line(c,[[0,y],[w,y+rand()*4]],'#dfd1b3',.7)}});
const stoneT=tex('weathered paving',512,512,(c,w,h)=>{paper(c,w,h,'#d0c8a9');for(let row=0;row<8;row++)for(let col=-1;col<6;col++){let x=col*100+(row%2)*50,y=row*64;fill(c,['#d2c9ad','#ddd4bb','#c9c4ac'][Math.floor(rand()*3)],x+2,y+2,96,60);line(c,[[x+3,y+3],[x+95,y+3]],'#ede1c5',2);line(c,[[x+98,y+62],[x+2,y+62],[x+2,y+2]],'#aaa88e',2)}});
const roofT=tex('glazed tile painted atlas',512,512,(c,w,h)=>{fill(c,'#365c59',0,0,w,h);for(let i=0;i<16;i++){let x=i*32;const g=c.createLinearGradient(x,0,x+32,0);g.addColorStop(0,'#244846');g.addColorStop(.45,'#77948a');g.addColorStop(.75,'#4e756e');g.addColorStop(1,'#294c4a');fill(c,g,x,0,32,h);for(let y=0;y<h;y+=64){line(c,[[x,y],[x+32,y]],'#264c47',3);line(c,[[x+3,y+4],[x+29,y+4]],'#a2b3a1',1)}}});
const woodT=tex('red lacquer streaks',256,256,(c,w,h)=>{paper(c,w,h,'#a34834');for(let i=0;i<65;i++){let x=rand()*w;line(c,[[x,0],[x+rand()*3,h]],i%2?'#883b2e':'#b35b40',.7)}});
const M={wall:mat('lime walls','#ffffff',plasterT),stone:mat('court stone','#ffffff',stoneT),roof:mat('glazed green tile','#ffffff',roofT),wood:mat('vermillion lacquer','#ffffff',woodT),dark:mat('ink wood','#34463d'),gold:mat('aged brass','#c69a45'),earth:mat('warm earth','#b7aa84'),cream:mat('paper','#efdbac'),red:mat('cinnabar','#bb3d2e'),teal:mat('malachite','#3f7d69'),jade:mat('jade','#6e9b82'),ink:mat('ink','#293b36'),blue:mat('robe indigo','#315b68'),cloth:mat('folded robe trim','#b6a064'),skin:mat('pale clay','#c3c9aa'),flower:mat('peach flower','#cf695e'),flower2:mat('light peach blossom','#e89c8a'),trunk:mat('branch bark','#6d6050')};
M.gold.specularColor=C('#b7a571');M.gold.specularPower=70;
function group(n,x=0,y=0,z=0,p=null){const g=new B.TransformNode(n,scene);g.position.set(x,y,z);if(p)g.parent=p;return g}
function mesh(o,x,y,z,m,p=null,cast=true){o.position.set(x,y,z);o.material=m;if(p)o.parent=p;o.receiveShadows=true;if(cast)shadows.addShadowCaster(o);return o}
function box(n,x,y,z,w,h,d,m,p=null,cast=true){return mesh(B.MeshBuilder.CreateBox(n,{width:w,height:h,depth:d},scene),x,y,z,m,p,cast)}
function cyl(n,x,y,z,top,bot,h,m,p=null,tess=16,cast=true){return mesh(B.MeshBuilder.CreateCylinder(n,{diameterTop:top,diameterBottom:bot,height:h,tessellation:tess},scene),x,y,z,m,p,cast)}
function sph(n,x,y,z,w,h,d,m,p=null,segments=12,cast=true){const o=mesh(B.MeshBuilder.CreateSphere(n,{diameter:1,segments},scene),x,y,z,m,p,cast);o.scaling.set(w,h,d);return o}
function custom(n,positions,indices,uvs,m,p=null,cast=true){const o=new B.Mesh(n,scene),data=new B.VertexData();data.positions=positions;data.indices=indices;data.uvs=uvs;data.normals=[];B.VertexData.ComputeNormals(positions,indices,data.normals);data.applyToMesh(o);return mesh(o,0,0,0,m,p,cast)}
function rod(n,a,b,d,m,p=null,cast=true){const delta=b.subtract(a),o=cyl(n,0,0,0,d,d,delta.length(),m,p,8,cast);o.position=a.add(b).scale(.5);o.rotationQuaternion=B.Quaternion.FromUnitVectorsToRef(B.Axis.Y,delta.normalize(),new B.Quaternion());return o}
// Layered ink-green hills with actual ridged geometry, not primitive cone rows.
function hill(n,x,z,w,h,d,color){let p=[],i=[],uv=[],N=36,L=12;const phase=rand()*6.28;for(let j=0;j<=L;j++){let t=j/L;for(let k=0;k<=N;k++){let a=k/N*Math.PI*2,r=Math.pow(1-t,.66)*(1+.16*Math.sin(a*5+phase)+.09*Math.sin(a*9-phase));p.push(x+Math.cos(a)*w*r+Math.sin(t*2+phase)*w*.14*t,-.7+h*t+Math.sin(a*3+phase)*h*.08*Math.sin(t*Math.PI),z+Math.sin(a)*d*r);uv.push(k/N,t)}}for(let j=0;j<L;j++)for(let k=0;k<N;k++){let a=j*(N+1)+k,b=a+N+1;i.push(a,b,a+1,a+1,b,b+1)}let m=mat(n,color);m.backFaceCulling=false;custom(n,p,i,uv,m,null,false)}
for(let i=0;i<9;i++)hill('far ink ridge '+i,-26+i*6.7,29+(i%3)*5,5+rand()*5,5+rand()*8,4+rand()*5,['#8baaa0','#9cb8ac','#aac4b8'][i%3]);for(let i=0;i<5;i++)hill('middle jade ridge '+i,-16+i*8,17+(i%2)*4,4+rand()*3,3.4+rand()*4,3.5,['#74998a','#86a79a'][i%2]);
box('courtyard plinth',0,-.31,.0,11.5,.62,15.6,M.earth);const court=box('continuous stone courtyard',0,-.06,0,8.3,.12,14.2,M.stone,null,false);stoneT.uScale=4;stoneT.vScale=6;
box('garden left',-5.3,-.02,.3,2.3,.1,14.9,M.jade,null,false);box('garden right',5.3,-.02,.3,2.3,.1,14.9,M.jade,null,false);
// Curved tiled roofs, ridge and eaves share a ruled surface rather than a wedge.
function roof(n,w,d,y,g){let p=[],ind=[],uv=[],nx=20,nz=14;for(let iz=0;iz<=nz;iz++){let z=(iz/nz-.5)*d;for(let ix=0;ix<=nx;ix++){let u=ix/nx*2-1,x=u*w/2;let height=y+(.95*Math.pow(1-Math.abs(z)/(d/2),1.5))+.28*Math.pow(Math.abs(u),5);p.push(x,height,z);uv.push(ix/nx,iz/nz)}}for(let z=0;z<nz;z++)for(let x=0;x<nx;x++){let a=z*(nx+1)+x,b=a+nx+1;ind.push(a,a+1,b,a+1,b+1,b)}M.roof.backFaceCulling=false;custom(n,p,ind,uv,M.roof,g);for(let s of [-1,1]){let a=[];for(let i=0;i<=20;i++){let u=i/10-1;a.push(V(u*w/2,y+.28*Math.pow(Math.abs(u),5),s*d/2))}mesh(B.MeshBuilder.CreateTube('continuous curved eave',{path:a,radius:.0375,tessellation:8,cap:B.Mesh.CAP_ALL},scene),0,0,0,M.dark,g)}rod('roof ridge',V(-w/2,y+1.19,0),V(w/2,y+1.19,0),.16,M.gold,g)}
function lattice(x,y,z,g){box('lattice backing',x,y,z,.88,1.08,.09,M.dark,g);for(let i=-2;i<=2;i++)box('window lattice vertical',x+i*.17,y,z-.06,.033,1,.045,M.gold,g);for(let i=-2;i<=2;i++)box('window lattice cross',x,y+i*.19,z-.07,.82,.033,.04,M.gold,g)}
function house(n,x,z,rot){const g=group(n,x,0,z);g.rotation.y=rot;box('stone footing',0,.16,0,3.55,.32,2.65,M.stone,g);box('lime wall',0,1.44,0,3.3,2.38,2.4,M.wall,g);for(const a of [-1,1])for(const b of [-1,1])box('lacquer post',a*1.64,1.47,b*1.18,.17,2.64,.17,M.wood,g);box('lower lacquer rail',0,.52,-1.24,3.4,.14,.13,M.wood,g);box('upper beam',0,2.58,-1.23,3.5,.2,.18,M.wood,g);lattice(-.88,1.52,-1.24,g);lattice(.88,1.52,-1.24,g);box('shut doorway',0,1.16,-1.26,.65,1.7,.12,M.wood,g);roof('glazed sweeping roof',4.2,3.4,2.66,g);return g}
house('west closed home',-5.1,0,-Math.PI/2);house('east closed home',5.1,2.2,Math.PI/2);
// Peach tree: individual five-petal cups grouped in one mesh per former crown.
function peachCluster(k,sx,sy,sz,m,g,i,j){
 const p=[],idx=[],uv=[];
 // Deterministic local arrangement independent of scene RNG; 19 cups across each branch tip.
 for(let n=0;n<19;n++){
  const y=1-2*(n+.5)/19,r=Math.sqrt(1-y*y),az=n*2.399963+i*.83+j*.57;
  const normal=V(Math.cos(az)*r,y,Math.sin(az)*r);
  const center=V(k.x+normal.x*sx*.39,k.y+normal.y*sy*.43,k.z+normal.z*sz*.39);
  const u=B.Vector3.Cross(Math.abs(normal.y)>.9?B.Axis.X:B.Axis.Y,normal).normalize(),v=B.Vector3.Cross(normal,u).normalize();
  const rad=.105+(n%4)*.018;
  // Closed raised petals, with pinched gaps and a slightly convex center.
  const o=p.length/3;let point=center.add(normal.scale(.024));p.push(point.x,point.y,point.z);uv.push(.5,.5);
  for(let q=0;q<20;q++){
   const a=q/20*2*Math.PI,rr=rad*(.72+.28*Math.cos(5*a));
   point=center.add(u.scale(rr*Math.cos(a))).add(v.scale(rr*Math.sin(a))).add(normal.scale(.014+.018*Math.cos(5*a)));
   p.push(point.x,point.y,point.z);uv.push(.5+.5*Math.cos(a),.5+.5*Math.sin(a));
  }
  for(let q=0;q<20;q++)idx.push(o,o+1+q,o+1+(q+1)%20);
 }
 return custom('peach blossom rosettes',p,idx,uv,m,g);
}
M.flower.backFaceCulling=false;M.flower2.backFaceCulling=false;
function tree(x,z,s){const g=group('peach beside the wall',x,0,z);g.scaling.setAll(s);let root=V(0,0,0),fork=V(.18,1.7,.1);rod('crooked trunk',root,fork,.28,M.trunk,g);for(let i=0;i<6;i++){const a=i*2.4;const tip=V(Math.cos(a)*(1.0+rand()*.7),2.7+rand()*.6,Math.sin(a)*(1+rand()*.5));rod('peach branch',fork,tip,.11,M.trunk,g);for(let j=0;j<5;j++){let k=V(tip.x+(rand()-.5)*.8,tip.y+(rand()-.5)*.45,tip.z+(rand()-.5)*.8);peachCluster(k,.64+rand()*.48,.36+rand()*.25,.65+rand()*.35,j%2?M.flower:M.flower2,g,i,j)}}}tree(-4.6,-4.5,1.05);tree(4.8,-3.8,.92);tree(-4.7,5.3,.85);
// Architecture centerpiece: large gate with painted door panels, genuine hinge movement.
const gate=group('gate of returned names',0,0,5.8);box('gate threshold',0,.13,0,4.8,.26,1.4,M.stone,gate);for(let s of [-1,1]){box('gate plinth',s*2.0,.33,0,.64,.66,.74,M.stone,gate);box('red gate post',s*2,2.05,0,.36,3.65,.41,M.wood,gate);box('gold bracket',s*2,3.51,0,.8,.27,.65,M.gold,gate);box('side wall',s*3.4,1.4,.05,2.4,2.8,.4,M.wall,gate);roof('side wall tile',2.7,.85,2.8,group('wall roof',s*3.4,0,.05,gate))}box('great crossbeam',0,3.64,0,4.65,.39,.7,M.wood,gate);box('gold beam inset',0,3.64,-.37,3.75,.18,.055,M.gold,gate);roof('guardian gateway roof',5.6,2.5,3.92,gate);
const signT=tex('gate plaque',512,128,(c,w,h)=>{fill(c,'#30493f',0,0,w,h);c.strokeStyle='#c5a257';c.lineWidth=8;c.strokeRect(6,6,w-12,h-12);c.fillStyle='#f0d494';c.font='bold 68px serif';c.textAlign='center';c.textBaseline='middle';c.fillText('归 名 门',w/2,h/2)});const signM=mat('painted plaque','#ffffff',signT);box('gate inscription',0,3.25,-.42,1.65,.42,.10,signM,gate);
function guardianBasePaint(c,w,h,awake,mirror){paper(c,w,h,'#aa4935');const s=mirror?-1:1;c.save();if(s<0){c.translate(w,0);c.scale(-1,1)}c.strokeStyle='#e0b46f';c.lineWidth=8;c.strokeRect(14,14,w-28,h-28);oval(c,256,252,175,190,'#c69a4e','#ead69b',8);path(c,[[94,860],[128,485],[181,416],[325,416],[390,486],[424,860]],'#376b60','#273f37',9);path(c,[[75,494],[163,395],[220,470],[165,602],[95,608]],'#ad8c44','#403c2e',9);path(c,[[437,496],[343,395],[290,469],[347,602],[423,610]],'#ad8c44','#403c2e',9);path(c,[[167,426],[256,482],[345,426],[311,681],[256,752],[204,681]],'#c6a355','#344a40',7);for(let k=0;k<7;k++){let y=490+k*33;line(c,[[188,y],[255,y+18],[323,y]],'#edd6a1',5);line(c,[[190,y+10],[254,y+28],[321,y+10]],'#735b34',3)}path(c,[[155,188],[178,113],[217,99],[256,57],[296,99],[338,115],[358,189],[314,179],[256,154],[199,181]],'#31483c','#e1bd78',8);oval(c,256,271,105,113,'#d9ab73','#4d3a29',7);path(c,[[153,303],[179,356],[213,367],[255,406],[299,366],[333,358],[360,303],[318,327],[255,312],[190,327]],'#303a32','#493c29',6);line(c,[[180,231],[208,214],[236,227]],'#43332b',12);line(c,[[276,228],[303,214],[331,232]],'#43332b',12);if(awake){oval(c,207,251,24,11,'#fff0bf','#55392a',4);oval(c,305,251,24,11,'#fff0bf','#55392a',4);oval(c,207,252,8,9,'#8c392a');oval(c,305,252,8,9,'#8c392a')}else{line(c,[[184,253],[206,259],[230,251]],'#47382e',7);line(c,[[282,251],[305,259],[328,251]],'#47382e',7)}path(c,[[255,250],[237,292],[270,292]],'#c89461','#765038',3);line(c,[[233,315],[256,322],[281,315]],'#613628',5);path(c,[[88,850],[120,505],[142,506],[141,850]],'#d6b66b','#513e2a',5);oval(c,130,490,40,48,'#cead65','#423b2c',6);line(c,[[175,769],[335,769]],'#d3a95e',13);for(let j=0;j<3;j++){oval(c,256,810+j*40,47,13,'#b78c46','#503e2d',3)}c.restore()}
// Original historical plate pixels; the previous hand-painted face is not used.
function historicalDraw(c,w,h,kind,mirror){
 const record=historical[mirror?1:0];c.clearRect(0,0,w,h);c.drawImage(record.images[kind],0,0,w,h);
}
function guardianPaint(c,w,h,awake,mirror){
 // Preserve the pre-existing RNG sequence for unrelated original scenery.
 const priorSeed=seed;guardianBasePaint(c,w,h,awake,mirror);historicalDraw(c,w,h,awake?'open':'sleep',mirror);
}
function hashCanvas(c,x=0,y=0,w=c.canvas.width,h=c.canvas.height){let v=2166136261;for(const n of c.getImageData(x,y,w,h).data)v=Math.imul(v^n,16777619);return (v>>>0).toString(16).padStart(8,'0')}
const doors=[];for(let s of [-1,1]){const hinge=group('door hinge '+s,s*1.79,.27,0,gate),panel=box('carved guardian door',-s*.89,1.43,0,1.77,2.85,.15,M.wood,hinge);const t=tex('guardian painting '+s,512,960,(c,w,h)=>guardianPaint(c,w,h,false,s===1));const m=mat('guardian pigment '+s,'#ffffff',t);m.emissiveColor=C('#201810');const face=mesh(B.MeshBuilder.CreatePlane('painted guardian '+s,{width:1.67,height:2.75,sideOrientation:B.Mesh.DOUBLESIDE},scene),-s*.89,1.43,-.082,m,hinge,false);doors.push({hinge,t,s,face})}
const beyond=box('golden inner screen',0,1.6,7.1,3.5,3.2,.2,M.cream,null,false);beyond.setEnabled(false);
function plaque(n,text,x,y,z,w,h,p=null){const t=tex(n,512,256,(c,W,H)=>{paper(c,W,H,'#f0dfb6');c.strokeStyle='#a44a31';c.lineWidth=9;c.strokeRect(7,7,W-14,H-14);c.fillStyle='#523d2d';c.font='bold 54px serif';c.textAlign='center';c.textBaseline='middle';text.split('|').forEach((s,i)=>c.fillText(s,W/2,H/2+(i-(text.split('|').length-1)/2)*65))});const m=mat(n,'#ffffff',t);return mesh(B.MeshBuilder.CreatePlane(n,{width:w,height:h,sideOrientation:B.Mesh.DOUBLESIDE},scene),x,y,z,m,p,false)}
const scroll=plaque('returned name register','归 生 簿|姓名 · 已失',0,1.65,6.98,1.45,.73);scroll.setEnabled(false);
// Paper villagers: folded sheet geometry plus authored ink linework, deliberately non-human silhouette.
function villagerPaint(c,w,h,co){c.clearRect(0,0,w,h);path(c,[[62,467],[76,258],[117,212],[139,198],[115,172],[107,116],[140,66],[188,65],[222,115],[216,174],[192,198],[219,211],[267,257],[288,467]],'#ead8ad','#826e4b',4);path(c,[[76,258],[117,212],[165,258],[217,212],[267,257],[282,450],[62,450]],co,'#76573a',5);path(c,[[117,212],[164,258],[218,212],[191,300],[165,332],[140,300]],'#e7c98b','#5e5140',4);oval(c,165,144,50,66,'#f1deb4','#816949',4);path(c,[[110,110],[126,67],[164,51],[201,67],[221,110],[181,101],[146,107]],'#354b41','#65533c',3);line(c,[[133,143],[151,146]],'#393e31',4);line(c,[[179,146],[198,143]],'#393e31',4);oval(c,139,161,12,6,'#cc7961');oval(c,192,161,12,6,'#cc7961');line(c,[[158,179],[174,179]],'#973e30',4);line(c,[[92,340],[239,340]],'#ebcd83',8);line(c,[[165,332],[165,450]],'#76573a',4);for(let y=362;y<443;y+=26){line(c,[[86,y],[133,y+9]],'#cbb883',2);line(c,[[197,y+9],[249,y]],'#cbb883',2)}line(c,[[165,65],[165,461]],'rgba(93,77,50,.22)',3)}
function stablePaperTexture(name,paint){
 const canvas=document.createElement('canvas');canvas.width=350;canvas.height=512;
 canvas.getContext('2d',{willReadFrequently:true});
 const texture=new B.DynamicTexture(name,canvas,scene,true);
 const c=texture.getContext();paint(c,350,512);texture.update();texture.anisotropicFilteringLevel=4;
 return texture;
}
const villagers=[],paperArts=[];for(let i=0;i<4;i++){const coords=[[-1.4,-2.8],[2.6,.3],[-2.7,1.7],[2.9,3.7]][i],g=group('folded paper villager '+i,coords[0],0,coords[1]);g.rotation.y=Math.PI*.8;g.scaling.setAll(1.12);let t=stablePaperTexture('hand-painted paper figure '+i,(c,w,h)=>villagerPaint(c,w,h,['#b25d43','#477c6b','#ba9952','#6b897e'][i]));let m=mat('paper cut figure '+i,'#ffffff',t);m.useAlphaFromDiffuseTexture=true;t.hasAlpha=true;m.backFaceCulling=false;m.emissiveColor=C('#262519');let ps=[-.62,0,0,0,0,.075,.62,0,0,-.62,1.96,0,0,1.96,.075,.62,1.96,0];custom('folded paper surface',ps,[0,1,3,1,4,3,1,2,4,2,5,4],[0,0,.5,0,1,0,0,1,.5,1,1,1],m,g,false);villagers.push(g);paperArts.push({g,t,color:['#b25d43','#477c6b','#ba9952','#6b897e'][i],key:null,awake:false,gaze:0,eyeHash:null,base:t.getContext().getImageData(0,0,t.getContext().canvas.width,t.getContext().canvas.height),variants:new Map()})}
// Hero: human-scale robe silhouette and hat. Profiled continuous skirt, painted collar, paper talisman.
const hero=group('nameless small jiangshi',.2,0,-5.6),body=group('hero articulated body',0,0,0,hero);body.scaling.setAll(1.12);
function lathe(n,points,m,p){const shape=points.map(([r,y])=>V(r,y,0));return mesh(B.MeshBuilder.CreateLathe(n,{shape,tessellation:24,cap:B.Mesh.CAP_ALL},scene),0,0,0,m,p)}
lathe('pleated long coat',[[.33,.18],[.34,.26],[.27,.67],[.23,.97],[.31,1.20],[.27,1.33],[.13,1.37]],M.blue,body);lathe('coat lower embroidered edge',[[.337,.19],[.337,.25]],M.cloth,body);lathe('waist belt',[[.272,.70],[.272,.77]],M.dark,body);
for(let i=0;i<9;i++){let a=i*2*Math.PI/9;rod('tailored coat seam',V(Math.cos(a)*.33,.25,Math.sin(a)*.33),V(Math.cos(a)*.269,.67,Math.sin(a)*.269),.014,M.teal,body)}
const legs=[];for(let s of [-1,1]){const g=group('boot pivot',s*.13,.26,0,body);box('cloth shoe',0,-.16,-.045,.19,.16,.34,M.ink,g);legs.push(g);const arm=group('long stiff sleeve',s*.29,1.19,-.02,body);rod('upper sleeve',V(0,0,0),V(s*.08,-.16,-.26),.22,M.blue,arm);rod('extended cuff',V(s*.08,-.16,-.26),V(s*.08,-.19,-.48),.20,M.blue,arm);rod('gold cuff',V(s*.08,-.19,-.43),V(s*.08,-.19,-.49),.21,M.cloth,arm);sph('paper pale hand',s*.08,-.19,-.55,.14,.16,.18,M.skin,arm,10)}
sph('pale elongated face',0,1.56,0,.44,.52,.40,M.skin,body,18);sph('hair cap',0,1.69,.045,.46,.37,.43,M.ink,body,16);for(let s of [-1,1])sph('ink eye',s*.086,1.58,-.181,.062,.065,.028,M.ink,body,10);cyl('hat brim',0,1.81,0,.63,.63,.075,M.ink,body,28);cyl('round black cap',0,1.96,0,.41,.49,.25,M.ink,body,24);cyl('red hat cord',0,1.86,0,.49,.50,.055,M.red,body,24);sph('cinnabar hat knot',0,2.11,0,.115,.13,.115,M.red,body,12);
const talT=tex('hero talisman graphic',128,256,(c,w,h)=>{paper(c,w,h,'#e5b85d');line(c,[[64,24],[46,52],[83,52],[63,78],[63,200]],'#a53d2a',9);for(let y=88;y<190;y+=28)line(c,[[30,y],[96,y-5]],'#a53d2a',6);line(c,[[37,214],[89,214]],'#a53d2a',5)}),talM=mat('talisman pigment','#ffffff',talT);const tal=mesh(B.MeshBuilder.CreatePlane('brow paper seal',{width:.16,height:.38,sideOrientation:B.Mesh.DOUBLESIDE},scene),0,1.68,-.225,talM,body,false);tal.rotation.x=.1;
// Three interactable ritual props: bronze bell, mirror, and the doorway.
// Museum-informed reconstruction; actual geometry, not a photograph wrapped onto a primitive.
// The Met, Temple Bell and Stand, ca.1825-89, 89.4.2896a,b; original game-scale interpretation.
const bellG=group('bronze bell pavilion',2.45,0,-1.65);
for(let s of [-1,1]){
 box('bell stand',s*.57,.91,0,.13,1.82,.18,M.wood,bellG);
 box('bell post foot',s*.57,.07,0,.21,.14,.28,M.dark,bellG);
 box('bell post collar',s*.57,1.66,0,.17,.12,.21,M.dark,bellG);
}
box('bell crossbar',0,1.83,0,1.45,.14,.23,M.wood,bellG);
const bronzeT=tex('aged cast bronze atlas',512,512,(c,w,h)=>{
 fill(c,'#4b4d3a',0,0,w,h);
 let n=24681;const r=()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296};
 for(let i=0;i<18000;i++){const x=r()*w,y=r()*h,s=1+r()*5;c.fillStyle=['rgba(30,36,26,.22)','rgba(125,126,82,.18)','rgba(60,99,79,.16)','rgba(190,155,88,.12)'][i%4];c.fillRect(x,y,s,1+r()*3)}
 for(let i=0;i<240;i++){const x=r()*w,y=r()*h,s=3+r()*17;const g=c.createRadialGradient(x,y,0,x,y,s);g.addColorStop(0,'rgba(62,107,88,.27)');g.addColorStop(1,'rgba(62,107,88,0)');fill(c,g,x-s,y-s,s*2,s*2)}
 // Fictional seal inscription; not attributed to the museum artifact.
 c.font='bold 47px serif';c.textAlign='center';c.textBaseline='middle';
 for(let k=0;k<8;k++){let x=(k+.5)*w/8; c.fillStyle='#282c21';c.fillText('归名铃影归名铃影'[k],x+1.5,h*.48+2);c.fillStyle='#99916a';c.fillText('归名铃影归名铃影'[k],x,h*.48)}
 for(const y of [.20,.25,.67,.73,.79,.85]){line(c,[[0,y*h],[w,y*h]],'#302f26',3);line(c,[[0,y*h+3],[w,y*h+3]],'#77704d',2)}
});
const bellM=mat('weathered cast bronze','#ffffff',bronzeT);bellM.specularColor=C('#77765b');bellM.specularPower=45;
const lipM=mat('rubbed bronze casting edges','#827653');lipM.specularColor=C('#ac9b70');lipM.specularPower=72;
const bell=group('bell swing',0,1.66,0,bellG);
// Real mount continues from crossbeam into the pivot; intended joint, not floating clock.
const hanger=rod('fixed iron hanger',V(0,1.66,0),V(0,1.80,0),.065,lipM,bellG);
let loopPath=[];for(let k=0;k<=32;k++){let u=k/32*Math.PI*2;loopPath.push(V(.079*Math.sin(u),-.082+.107*Math.cos(u),0))}
const loop=mesh(B.MeshBuilder.CreateTube('cast suspension loop',{path:loopPath,radius:.022,tessellation:12},scene),0,0,0,lipM,bell);
const bellProfile=[[.075,-.175],[.113,-.175],[.155,-.195],[.218,-.245],[.258,-.305],[.276,-.322],[.273,-.343],[.288,-.363],[.291,-.383],[.284,-.396],[.303,-.52],[.312,-.56],[.329,-.57],[.331,-.59],[.320,-.603],[.341,-.64],[.357,-.65],[.359,-.67],[.349,-.68],[.373,-.722],[.391,-.742],[.402,-.765],[.403,-.795],[.392,-.815],[.351,-.815],[.345,-.778],[.327,-.734],[.303,-.67],[.28,-.60],[.253,-.48],[.231,-.37],[.195,-.30],[.139,-.245],[.075,-.219],[.075,-.175]];
const shell=mesh(B.MeshBuilder.CreateLathe('hollow ribbed bronze shell',{shape:bellProfile.map(([r,y])=>V(r,y,0)),tessellation:48,cap:B.Mesh.NO_CAP},scene),0,0,0,bellM,bell);
// Continuous mouth with a thick inner return, not a solid capped disc.
const lip=mesh(B.MeshBuilder.CreateTorus('worn rolled mouth',{diameter:.778,thickness:.025,tessellation:48},scene),0,-.791,0,lipM,bell);
const clapperRod=rod('inner clapper shaft',V(0,-.24,0),V(0,-.72,0),.043,M.dark,bell,false);
const bellClapper=sph('inner bronze clapper',0,-.748,0,.12,.15,.12,lipM,bell,12,false);
const mirrorG=group('stone mirror',-2.45,0,2.25);cyl('mirror stepped foot',0,.16,0,.78,1.04,.32,M.stone,mirrorG,16);cyl('mirror pedestal',0,.60,0,.43,.55,.65,M.stone,mirrorG,16);const mirror=group('turning bronze mirror',0,1.21,0,mirrorG);let frame=cyl('bronze mirror rim',0,0,0,.91,.91,.105,M.gold,mirror,40);frame.rotation.x=Math.PI/2;let disk=cyl('polished mirror',0,0,-.065,.72,.72,.04,mat('bright mirror','#b8d4c9'),mirror,40);disk.rotation.x=Math.PI/2;disk.material.specularColor=C('#ffffff');disk.material.specularPower=96;for(let i=0;i<8;i++){let a=i*Math.PI/4;sph('mirror rim bosses',Math.cos(a)*.397,Math.sin(a)*.397,-.075,.08,.08,.035,M.dark,mirror,8)}
const clue=plaque('mirror inscription','铃唤纸影|光照归门',-2.45,.57,1.74,.69,.35);clue.setEnabled(false);
const beamM=mat('warm reflection beam','#ffdb75');beamM.emissiveColor=C('#c38922');beamM.alpha=.78;beamM.disableLighting=true;beamM.backFaceCulling=false;const beamEnds=[V(-3.6,1.3,-.9),V(3.55,1.5,2.2),V(0,2.15,5.65)],beams=beamEnds.map((p,i)=>rod('visible reflected sun path '+i,V(-2.45,1.21,2.25),p,.11,beamM,null,false));beams.forEach(b=>b.setEnabled(false));
const markerM=mat('interaction inlay','#d8ae5e');markerM.emissiveColor=C('#59451d');const spots=[[-1.4,-2.8],[2.45,-1.65],[-2.45,2.25],[0,4.55]];const markers=spots.map(([x,z],i)=>{const o=mesh(B.MeshBuilder.CreateTorus('inlaid interaction circle '+i,{diameter:.92,thickness:.035,tessellation:32},scene),x,.017,i===1?z-1.65:z,markerM,null,false);return o});
// Painted petals on the paving, actual geometry, bounded count.
for(let i=0;i<34;i++){let x=(rand()<.5?-1:1)*(2.9+rand()*.75),z=-5.7+rand()*7;let o=mesh(B.MeshBuilder.CreateDisc('fallen peach petal',{radius:.045+rand()*.04,tessellation:5},scene),x,.014,z,i%2?M.flower:M.flower2,null,false);o.rotation.x=Math.PI/2;o.rotation.z=rand()*6.28}
// PAPER SOUL: separate material/geometry layer; original world, puzzle and camera unchanged.
let paperSoul=true;
function eyeHash(c){let h=2166136261;for(const b of c.getImageData(110,128,110,48).data)h=Math.imul(h^b,16777619);return (h>>>0).toString(16).padStart(8,'0')}
function drawSoulPaper(q,awake,gaze){
 const key=[paperSoul,awake,gaze].join(':');if(q.key===key)return;
 const c=q.t.getContext();
 // Every variant is generated once from the original immutable painted pixels.
 // All subsequent visits upload the same pixels, not a fresh anti-aliased redraw.
 let pixels=q.variants.get(key);
 if(!pixels){
  const scratch=document.createElement('canvas');scratch.width=q.base.width;scratch.height=q.base.height;
  const p=scratch.getContext('2d',{willReadFrequently:true});p.putImageData(q.base,0,0);
  const c=p;
 if(paperSoul){
  // Deliberately drawn seams and folds, never volumetric flesh.
  line(c,[[117,217],[128,255],[115,307],[128,352],[108,432]],'rgba(69,49,37,.60)',2.5);
  line(c,[[217,217],[205,257],[217,308],[205,354],[228,432]],'rgba(255,236,176,.62)',3);
  line(c,[[94,274],[139,300],[165,332],[192,300],[244,273]],'#89613e',2);
  line(c,[[165,72],[165,118],[161,134],[166,175],[165,204]],'rgba(121,91,63,.60)',2);
  if(awake){
   for(const x of [142,189]){
    oval(c,x,145,18,10,'#f1deb4');
    oval(c,x,145,13,7,'#f8e3b4','#533d30',2.5);
    oval(c,x+gaze*5,145,4.6,5.2,'#3b2924');
    oval(c,x+gaze*5-1.2,143.5,1.2,1.2,'#f3deb1');
   }
   line(c,[[151,179],[158,182],[168,182],[179,178]],'#963e31',3);
  }
 }
  pixels=c.getImageData(0,0,c.canvas.width,c.canvas.height);q.variants.set(key,pixels);
 }
 c.putImageData(pixels,0,0);q.t.update();q.key=key;q.awake=awake&&paperSoul;q.gaze=paperSoul&&awake?gaze:0;q.eyeHash=eyeHash(c);
}
// Painted guardians detach as paper cutouts, not generic humanoid sculptures.
// Alpha silhouette retains the exact original painted design; a folded 3D sheet gives depth.
const savedSoulSeed=seed;
const guardianReliefs=doors.map(({s,face})=>{
 // Use a CPU-backed canvas for transparent historical pixels: avoid GPU canvas
 // readback migration and premultiplied-alpha rounding on repeated QA reads.
 const backing=document.createElement('canvas');backing.width=512;backing.height=960;
 backing.getContext('2d',{willReadFrequently:true});
 const t=new B.DynamicTexture('detached guardian paper '+s,backing,scene,true);
 const ctx=t.getContext();historicalDraw(ctx,512,960,'relief',s===1);t.update();t.anisotropicFilteringLevel=4;
 const m=mat('living cut paper guardian '+s,'#ffffff',t);m.useAlphaFromDiffuseTexture=true;t.hasAlpha=true;m.backFaceCulling=false;m.emissiveColor=C('#38251b');
 const g=group('detached guardian fold '+s,s*.90,1.70,-.085,gate),p=[],idx=[],uv=[],nx=8,ny=12;
 for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++){
  const u=x/nx,v=y/ny,X=(u-.5)*1.67,Y=(v-.5)*2.75;
  const z=-.15*(1-Math.abs(u*2-1))*(.55+.45*Math.sin(v*Math.PI))+.025*Math.sin(u*Math.PI*4)*Math.sin(v*Math.PI);
  p.push(X,Y,z);uv.push(u,v);
 }
 for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){const k=y*(nx+1)+x,b=k+nx+1;idx.push(k,k+1,b,k+1,b+1,b)}
 const o=custom('folded guardian cutout '+s,p,idx,uv,m,g,false);o.receiveShadows=false;g.setEnabled(false);
 return {s,g,o,face,t};
});
seed=savedSoulSeed;
const state={phase:0,bells:0,mirror:0,turns:0,rejected:0,solved:0,ending:0,clock:0,open:0,near:null,paused:false,finished:false};
// Three reusable light presets: actual engine lighting, not a dark screen overlay.
const moodPresets=[
 {name:'静 · 阴晴',sky:.55,sun:.72,ambient:C('#b6bcb0'),fog:C('#b6c2b4'),diffuse:C('#fff1d8'),ground:C('#89918a'),density:.023,gateLight:.06},
 {name:'诡 · 寒雾',sky:.41,sun:.48,ambient:C('#879e9a'),fog:C('#839d99'),diffuse:C('#b7cfcf'),ground:C('#687f7b'),density:.034,gateLight:.22},
 {name:'威 · 神临',sky:.30,sun:.32,ambient:C('#687d7d'),fog:C('#607775'),diffuse:C('#b8c5ca'),ground:C('#526b6b'),density:.043,gateLight:.75}
];
let moodProgress=0,moodPreview=null;
const ritualLight=new B.PointLight('warm guardian focal light',V(0,3.1,2.7),scene);
ritualLight.diffuse=C('#f4c281');ritualLight.specular=C('#805b39');ritualLight.range=9;ritualLight.intensity=0;
ritualLight.includedOnlyMeshes=[...gate.getChildMeshes(),...guardianReliefs.map(q=>q.o),beyond,scroll];
function moodApply(){
 const p=moodPreview??moodProgress,i=Math.min(1,Math.floor(p)),u=p-i,A=moodPresets[i],D=moodPresets[i+1];
 const color=k=>B.Color3.Lerp(A[k],D[k],u);
 sky.intensity=mix(A.sky,D.sky,u);sun.intensity=mix(A.sun,D.sun,u);
 scene.ambientColor.copyFrom(color('ambient'));scene.fogColor.copyFrom(color('fog'));
 const bg=color('fog');scene.clearColor.set(bg.r,bg.g,bg.b,1);
 sky.diffuse.copyFrom(color('diffuse'));sun.diffuse.copyFrom(color('diffuse'));sky.groundColor.copyFrom(color('ground'));
 scene.fogDensity=mix(A.density,D.density,u);ritualLight.intensity=mix(A.gateLight,D.gateLight,u);
}
function moodStep(dt){
 const target=state.phase>=4?2:state.phase>=2?1:0;
 const next=Math.min(target,moodProgress+dt*.9);
 if(next!==moodProgress){moodProgress=next;moodApply();}
}
function folkInspect(){return doors.map((d,i)=>{const q=guardianReliefs[i],rec=historical[i],c=d.t.getContext(),r=q.t.getContext();return {id:rec.id,source:rec.sha256,doorHash:hashCanvas(c),eyeHash:hashCanvas(c,168,257,90,54),reliefHash:hashCanvas(r),width:c.canvas.width,height:c.canvas.height};})}
function moodInspect(){return {progress:moodProgress,preview:moodPreview,sky:sky.intensity,sun:sun.intensity,ambient:scene.ambientColor.asArray(),fog:scene.fogColor.asArray(),density:scene.fogDensity,gateLight:ritualLight.intensity,clear:scene.clearColor.asArray()}}
function updatePaperSoul(){
 for(const q of paperArts){
  const awake=state.phase>=2;
  const yaw=Math.atan2(hero.position.x-q.g.position.x,hero.position.z-q.g.position.z)+Math.PI;
  const delta=Math.atan2(Math.sin(yaw-q.g.rotation.y),Math.cos(yaw-q.g.rotation.y));
  const gaze=awake&&paperSoul?(delta>.12?1:delta<-.12?-1:0):0;
  drawSoulPaper(q,awake,gaze);
 }
 const active=paperSoul&&state.phase>=4;
 const u=state.open*state.open*(3-2*state.open);
 for(const q of guardianReliefs){
  q.face.setEnabled(!active);q.g.setEnabled(active);
  q.g.position.set(q.s*(.90+1.08*u),1.70+.24*Math.sin(Math.PI*u),-.085-.63*u);
  q.g.rotation.y=q.s*.27*u;q.g.rotation.z=q.s*.035*Math.sin(Math.PI*u);q.g.scaling.setAll(1+.10*u);
 }
}
function soulInspect(){
 return {enabled:paperSoul,paper:paperArts.map(q=>({awake:q.awake,gaze:q.gaze,eyeHash:q.eyeHash})),guardians:guardianReliefs.map(q=>{
  const p=q.o.getVerticesData(B.VertexBuffer.PositionKind),z=p.filter((_,i)=>i%3===2);
  return {enabled:q.g.isEnabled(),painting:q.face.isEnabled(),position:q.g.position.asArray(),rotation:q.g.rotation.asArray(),scale:q.g.scaling.asArray(),depth:Math.max(...z)-Math.min(...z),vertices:q.o.getTotalVertices(),triangles:q.o.getTotalIndices()/3};
 }),camera:{position:cam.position.asArray(),rotation:cam.rotation.asArray(),target:cam.getTarget().asArray(),fov:cam.fov}};
}const objectives=['循铃入村，观察纸人','到铜铃旁，唤醒纸影','转动照影镜，让光落在归名门','回到铜铃旁，再鸣一声','走近归名门，询问自己的名字','此回已终 · 名字在阴市'];let bellAge=10,keys={},joy={x:0,y:0,id:null},near=null,tagAge=0;let sound=null;
function ring(){try{sound??=new (window.AudioContext||window.webkitAudioContext)();sound.resume();let now=sound.currentTime;[220,439,648,1030].forEach((f,i)=>{let o=sound.createOscillator(),g=sound.createGain();o.frequency.value=f;o.type='sine';g.gain.setValueAtTime(.07/(i+1),now);g.gain.exponentialRampToValueAtTime(.0001,now+1.4+i*.14);o.connect(g).connect(sound.destination);o.start(now);o.stop(now+1.6+i*.14)})}catch(_){}} // original synthesized ritual cue, not recorded human voice
function tell(who,line,tag=''){ $('speaker').textContent=who;$('line').textContent=line;$('tag').textContent=tag;$('tag').classList.toggle('show',!!tag);tagAge=tag?2.3:0; }
function distance(x,z){return Math.hypot(hero.position.x-x,hero.position.z-z)}
function interact(){if(state.paused||!near)return; if(near==='paper'&&state.phase===0){state.phase=1;tell('纸人背面','背上有字：一声唤影，二声归人。可是，它们为何没有影子？','纸人无影')}
else if(near==='bell'&&state.phase===1){state.bells++;state.phase=2;bellAge=0;ring();clue.setEnabled(true);beams[0].setEnabled(true);tell('纸人齐语','借来的名字，关在归名门。借日光照醒门神，再鸣铃。','纸影回身')}
else if(near==='mirror'&&(state.phase===2||state.phase===3)){state.turns++;state.mirror=(state.mirror+1)%3;beams.forEach((b,i)=>b.setEnabled(i===state.mirror));if(state.mirror===2){state.phase=3;tell('照影镜','日光已落在归名门上。再鸣一次铜铃，便能叫醒门神。','日光入门')}else{state.phase=2;tell('照影镜','光照向别处，门神仍沉睡。再转一次试试。')}}
else if(near==='bell'&&state.phase===2){state.rejected++;bellAge=0;ring();tell('铜铃','只有铃声还不够。照影镜的光必须落在归名门。')}
else if(near==='bell'&&state.phase===3&&state.mirror===2){state.bells++;state.solved++;state.phase=4;bellAge=0;ring();doors.forEach(({t,s})=>{guardianPaint(t.getContext(),512,960,true,s===1);t.update()});beyond.setEnabled(true);scroll.setEnabled(true);tell('门神','果然是你。诸人借你的名还阳，门中只余一卷空簿。过来，看看。','门神睁眼')}
else if(near==='gate'&&state.phase===4&&state.open>.98){state.phase=5;state.ending++;state.finished=true;tell('门神','你本有名字。它被纸轿送往阴市了。想知道你是谁，就去寻它。','第一回 · 终');showDialog('纸村借名 · 此回终','村民们借走了小僵尸的名字。\n门神睁眼，归生簿上却空无一字。\n下一回：阴市寻名。','留在此处')}
updatePaperSoul();refresh();}
function refresh(){let p=state.phase;near=null;if(!state.paused){if(p===0&&distance(...spots[0])<1.15)near='paper';else if(p>=1&&p<=3&&distance(...spots[1])<1.85)near='bell';else if((p===2||p===3)&&distance(...spots[2])<1.20)near='mirror';else if(p===4&&state.open>.98&&distance(...spots[3])<1.1)near='gate'}state.near=near;$('act').disabled=!near;$('act').textContent=({paper:'观 · 纸人',bell:'鸣 · 铜铃',mirror:'转 · 照影镜',gate:'问 · 门神'})[near]||'观';$('objective').textContent=objectives[p];markers.forEach((m,i)=>m.setEnabled((p===0&&i===0)||((p===1||p===3)&&i===1)||(p===2&&i===2)||(p===4&&i===3)))}
function release(){keys={};joy={x:0,y:0,id:null};$('knob').style.transform=''}
function showDialog(title,content,button='继续'){state.paused=true;release();$('dialogTitle').textContent=title;$('dialogBody').textContent=content;$('dialogBody').style.whiteSpace='pre-line';$('resume').textContent=button;$('dialog').hidden=false;refresh()}
$('act').addEventListener('click',interact);$('pause').onclick=()=>showDialog('暂歇片刻','铃声还在，不必着急。');$('resume').onclick=()=>{state.paused=false;$('dialog').hidden=true;refresh()};$('restart').onclick=()=>location.reload();
window.addEventListener('keydown',e=>{if(['w','a','s','d','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','e'].includes(e.key)){e.preventDefault();if(e.key==='e'&&!e.repeat)interact();else keys[e.key]=true}});window.addEventListener('keyup',e=>keys[e.key]=false);window.addEventListener('blur',release);document.addEventListener('visibilitychange',()=>{if(document.hidden){release();if(!state.paused)showDialog('暂歇片刻','待你归来。')}});
const pad=$('pad');function moveJoy(e){const r=pad.getBoundingClientRect(),dx=e.clientX-r.left-r.width/2,dy=e.clientY-r.top-r.height/2,k=Math.max(r.width*.36,Math.hypot(dx,dy));joy.x=dx/k;joy.y=dy/k;$('knob').style.transform='translate('+joy.x*r.width*.27+'px,'+joy.y*r.width*.27+'px)'}pad.onpointerdown=e=>{if(state.paused||joy.id!==null)return;pad.setPointerCapture(e.pointerId);joy.id=e.pointerId;moveJoy(e)};pad.onpointermove=e=>{if(joy.id===e.pointerId)moveJoy(e)};pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=e=>{if(joy.id===e.pointerId){joy={x:0,y:0,id:null};$('knob').style.transform=''}};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const BELL_CLEAR_RADIUS=1.52;
function bellClear(x,z){return Math.hypot(x-bellG.position.x,z-bellG.position.z)>=BELL_CLEAR_RADIUS;}
function moveHero(dx,dz){
 const x=clamp(hero.position.x+dx,-3.45,3.45),z=clamp(hero.position.z+dz,-6.15,4.96);
 if(bellClear(x,hero.position.z))hero.position.x=x;
 if(bellClear(hero.position.x,z))hero.position.z=z;
}
function xzBounds(meshes){
 let b=[Infinity,Infinity,-Infinity,-Infinity];
 for(const m of meshes){m.computeWorldMatrix(true);const q=m.getBoundingInfo().boundingBox;
 b=[Math.min(b[0],q.minimumWorld.x),Math.min(b[1],q.minimumWorld.z),Math.max(b[2],q.maximumWorld.x),Math.max(b[3],q.maximumWorld.z)];}
 return b;
}
function bellInspect(){
 const bodyBounds=xzBounds(hero.getChildMeshes()),swing=xzBounds(bell.getChildMeshes()),assembly=xzBounds(bellG.getChildMeshes());
 return {shellVertices:shell.getTotalVertices(),shellTriangles:shell.getTotalIndices()/3,mouthWall:bellProfile[23][0]-bellProfile[24][0],suspensionLoop:loop.getTotalVertices(),hanger:hanger.getTotalVertices(),distance:Math.hypot(hero.position.x-bellG.position.x,hero.position.z-bellG.position.z),radius:BELL_CLEAR_RADIUS,angle:bell.rotation.z,bodyBounds,swing,assembly,postClear:Math.min(swing[0]-(bellG.position.x-.505),bellG.position.x+.505-swing[2]),separated:bodyBounds[2]<=assembly[0]||bodyBounds[0]>=assembly[2]||bodyBounds[3]<=assembly[1]||bodyBounds[1]>=assembly[3]};
}
function step(dt){if(state.paused)return;dt=Math.min(.05,dt);state.clock+=dt;let dx=(keys.d||keys.ArrowRight?1:0)-(keys.a||keys.ArrowLeft?1:0)+joy.x,dz=(keys.w||keys.ArrowUp?1:0)-(keys.s||keys.ArrowDown?1:0)-joy.y;let len=Math.hypot(dx,dz);if(len>.05){let k=Math.min(1,len)/len;moveHero(dx*k*3.1*dt,dz*k*3.1*dt);hero.rotation.y=Math.atan2(-dx,-dz);body.position.y=Math.max(0,Math.sin(state.clock*10))*.115;legs.forEach((g,i)=>g.rotation.x=Math.sin(state.clock*10+i*Math.PI)*.14)}else{body.position.y=Math.sin(state.clock*3)*.009;legs.forEach(g=>g.rotation.x=0)}tal.rotation.x=.11+.09*Math.sin(state.clock*6);bellAge+=dt;bell.rotation.z=.085*Math.exp(-bellAge*1.8)*Math.sin(bellAge*12);for(const g of villagers){if(state.phase>=2){let yaw=Math.atan2(hero.position.x-g.position.x,hero.position.z-g.position.z)+Math.PI;let d=Math.atan2(Math.sin(yaw-g.rotation.y),Math.cos(yaw-g.rotation.y));g.rotation.y+=d*Math.min(1,dt*6);g.rotation.z=.025*Math.sin(state.clock*2+g.position.x)}else{g.rotation.y=Math.PI*.8;g.rotation.z=0}}mirror.rotation.y=[-.8,.8,2.5][state.mirror];if(state.phase>=4){state.open=Math.min(1,state.open+dt*.75);let u=state.open*state.open*(3-2*state.open);doors.forEach(({hinge,s})=>hinge.rotation.y=s*u*1.37)}if(tagAge>0){tagAge-=dt;if(tagAge<=0)$('tag').classList.remove('show')}moodStep(dt);updatePaperSoul();refresh();}
const qa=new URLSearchParams(location.search).has('qa');let rendered=0,frames=[];engine.runRenderLoop(()=>{const dt=engine.getDeltaTime()/1000;if(!qa)step(dt);scene.render();if(rendered++>20&&frames.length<600)frames.push(engine.getDeltaTime())});window.addEventListener('resize',()=>{engine.resize();release()});moodApply();updatePaperSoul();refresh();
if(qa)window.__rebirth={guardianStudy:v=>{if(v){cam.position.set(0,2.15,1.05);cam.setTarget(V(0,1.85,5.55));}else{cam.position.set(4.3,7.6,-13.5);cam.setTarget(V(0,1.1,.6));}scene.render()},folkInspect, bellStudy:v=>{if(v){cam.position.set(.0,1.85,-3.95);cam.setTarget(V(2.45,1.0,-1.65));}else{cam.position.set(4.3,7.6,-13.5);cam.setTarget(V(0,1.1,.6));}scene.render()},setMoodPreview:v=>{moodPreview=v===null?null:clamp(v,0,2);moodApply();scene.render()},setPaperSoul:v=>{paperSoul=!!v;updatePaperSoul();scene.render()},advance:(n=1)=>{for(let i=0;i<n;i++)step(.025);scene.render()},inspect:()=>({state:{...state},player:hero.position.asArray(),paper:villagers.map(g=>g.rotation.y),soul:soulInspect(),mood:moodInspect(),bell:bellInspect(),door:doors.map(d=>d.hinge.rotation.y),beam:beams.map(b=>b.isEnabled()),mirror:mirror.rotation.y,mesh:scene.meshes.length,triangles:scene.meshes.reduce((s,m)=>s+m.getTotalIndices()/3,0),active:scene.getActiveMeshes().length,engine:engine.getGlInfo(),viewport:[engine.getRenderWidth(),engine.getRenderHeight()],frames:frames.slice(),visible:!$('dialog').hidden,line:$('line').textContent,objective:$('objective').textContent,act:$('act').textContent})};
})();
