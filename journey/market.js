/* WORLD REBIRTH II · original micro-slice, Babylon 9.38.1. */
(async()=>{'use strict';
const realValley=new Image();realValley.src=ATMOS_ART.photo;await realValley.decode();
const B=BABYLON,V=(x,y,z)=>new B.Vector3(x,y,z),C=h=>B.Color3.FromHexString(h),$=s=>document.getElementById(s),canvas=$('view');
const engine=new B.Engine(canvas,true,{preserveDrawingBuffer:true,stencil:true,antialias:true},true);engine.setHardwareScalingLevel(Math.max(1,Math.min(2,devicePixelRatio/1.5)));
const scene=new B.Scene(engine);scene.clearColor=B.Color4.FromHexString('#344b50ff');scene.fogMode=B.Scene.FOGMODE_EXP2;scene.fogColor=C('#344b50');scene.fogDensity=.032;scene.ambientColor=C('#809197');
const cam=new B.FreeCamera('market aisle',V(3.8,7.0,-14.4),scene);cam.setTarget(V(0,1.1,.8));cam.fov=.76;cam.minZ=.1;cam.maxZ=100;
const sky=new B.HemisphericLight('cold evening sky',V(-.3,1,-.2),scene);sky.intensity=.54;sky.diffuse=C('#b8d0d3');sky.groundColor=C('#677c80');
const sun=new B.DirectionalLight('last light',V(.55,-1,.45),scene);sun.position=V(-9,14,-8);sun.intensity=.50;sun.diffuse=C('#c8c4ba');
const shadows=new B.ShadowGenerator(1024,sun);shadows.usePercentageCloserFiltering=true;shadows.filteringQuality=B.ShadowGenerator.QUALITY_LOW;shadows.bias=.0007;shadows.normalBias=.025;shadows.darkness=.36;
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

function roof(n,w,d,y,g){let p=[],ind=[],uv=[],nx=20,nz=14;for(let iz=0;iz<=nz;iz++){let z=(iz/nz-.5)*d;for(let ix=0;ix<=nx;ix++){let u=ix/nx*2-1,x=u*w/2;let height=y+(.95*Math.pow(1-Math.abs(z)/(d/2),1.5))+.28*Math.pow(Math.abs(u),5);p.push(x,height,z);uv.push(ix/nx,iz/nz)}}for(let z=0;z<nz;z++)for(let x=0;x<nx;x++){let a=z*(nx+1)+x,b=a+nx+1;ind.push(a,a+1,b,a+1,b+1,b)}M.roof.backFaceCulling=false;custom(n,p,ind,uv,M.roof,g);for(let s of [-1,1]){let a=[];for(let i=0;i<=20;i++){let u=i/10-1;a.push(V(u*w/2,y+.28*Math.pow(Math.abs(u),5),s*d/2))}mesh(B.MeshBuilder.CreateTube('continuous curved eave',{path:a,radius:.0375,tessellation:8,cap:B.Mesh.CAP_ALL},scene),0,0,0,M.dark,g)}rod('roof ridge',V(-w/2,y+1.19,0),V(w/2,y+1.19,0),.16,M.gold,g)}

function villagerPaint(c,w,h,co){c.clearRect(0,0,w,h);path(c,[[62,467],[76,258],[117,212],[139,198],[115,172],[107,116],[140,66],[188,65],[222,115],[216,174],[192,198],[219,211],[267,257],[288,467]],'#ead8ad','#826e4b',4);path(c,[[76,258],[117,212],[165,258],[217,212],[267,257],[282,450],[62,450]],co,'#76573a',5);path(c,[[117,212],[164,258],[218,212],[191,300],[165,332],[140,300]],'#e7c98b','#5e5140',4);oval(c,165,144,50,66,'#f1deb4','#816949',4);path(c,[[110,110],[126,67],[164,51],[201,67],[221,110],[181,101],[146,107]],'#354b41','#65533c',3);line(c,[[133,143],[151,146]],'#393e31',4);line(c,[[179,146],[198,143]],'#393e31',4);oval(c,139,161,12,6,'#cc7961');oval(c,192,161,12,6,'#cc7961');line(c,[[158,179],[174,179]],'#973e30',4);line(c,[[92,340],[239,340]],'#ebcd83',8);line(c,[[165,332],[165,450]],'#76573a',4);for(let y=362;y<443;y+=26){line(c,[[86,y],[133,y+9]],'#cbb883',2);line(c,[[197,y+9],[249,y]],'#cbb883',2)}line(c,[[165,65],[165,461]],'rgba(93,77,50,.22)',3)}

// Hero: human-scale robe silhouette and hat. Profiled continuous skirt, painted collar, paper talisman.
const hero=group('nameless small jiangshi',.2,0,-5.6),body=group('hero articulated body',0,0,0,hero);body.scaling.setAll(1.12);
function lathe(n,points,m,p){const shape=points.map(([r,y])=>V(r,y,0));return mesh(B.MeshBuilder.CreateLathe(n,{shape,tessellation:24,cap:B.Mesh.CAP_ALL},scene),0,0,0,m,p)}
lathe('pleated long coat',[[.33,.18],[.34,.26],[.27,.67],[.23,.97],[.31,1.20],[.27,1.33],[.13,1.37]],M.blue,body);lathe('coat lower embroidered edge',[[.337,.19],[.337,.25]],M.cloth,body);lathe('waist belt',[[.272,.70],[.272,.77]],M.dark,body);
for(let i=0;i<9;i++){let a=i*2*Math.PI/9;rod('tailored coat seam',V(Math.cos(a)*.33,.25,Math.sin(a)*.33),V(Math.cos(a)*.269,.67,Math.sin(a)*.269),.014,M.teal,body)}
const legs=[];for(let s of [-1,1]){const g=group('boot pivot',s*.13,.26,0,body);box('cloth shoe',0,-.16,-.045,.19,.16,.34,M.ink,g);legs.push(g);const arm=group('long stiff sleeve',s*.29,1.19,-.02,body);rod('upper sleeve',V(0,0,0),V(s*.08,-.16,-.26),.22,M.blue,arm);rod('extended cuff',V(s*.08,-.16,-.26),V(s*.08,-.19,-.48),.20,M.blue,arm);rod('gold cuff',V(s*.08,-.19,-.43),V(s*.08,-.19,-.49),.21,M.cloth,arm);sph('paper pale hand',s*.08,-.19,-.55,.14,.16,.18,M.skin,arm,10)}
sph('pale elongated face',0,1.56,0,.44,.52,.40,M.skin,body,18);sph('hair cap',0,1.69,.045,.46,.37,.43,M.ink,body,16);for(let s of [-1,1])sph('ink eye',s*.086,1.58,-.181,.062,.065,.028,M.ink,body,10);cyl('hat brim',0,1.81,0,.63,.63,.075,M.ink,body,28);cyl('round black cap',0,1.96,0,.41,.49,.25,M.ink,body,24);cyl('red hat cord',0,1.86,0,.49,.50,.055,M.red,body,24);sph('cinnabar hat knot',0,2.11,0,.115,.13,.115,M.red,body,12);
const talT=tex('hero talisman graphic',128,256,(c,w,h)=>{paper(c,w,h,'#e5b85d');line(c,[[64,24],[46,52],[83,52],[63,78],[63,200]],'#a53d2a',9);for(let y=88;y<190;y+=28)line(c,[[30,y],[96,y-5]],'#a53d2a',6);line(c,[[37,214],[89,214]],'#a53d2a',5)}),talM=mat('talisman pigment','#ffffff',talT);const tal=mesh(B.MeshBuilder.CreatePlane('brow paper seal',{width:.16,height:.38,sideOrientation:B.Mesh.DOUBLESIDE},scene),0,1.68,-.225,talM,body,false);tal.rotation.x=.1;

hero.position.set(0,0,-6.5);
const dark=mat('blackened old lacquer','#303d3b'),slate=mat('damp blue stone','#788982',stoneT),pale=mat('old yellow paper','#d7c49a'),cloth=mat('funeral cloth','#726451'),red=mat('faded cinnabar cloth','#8c4c39',woodT),gold=mat('aged bronze','#a18d5e');
const warm=mat('amber lantern paper','#f3c780');warm.emissiveColor=C('#e4a65a');
const cold=mat('blue ghost flame','#a5f4dc');cold.emissiveColor=C('#3ec8c6');
const lanternRed=mat('old crimson lantern paper','#b85d3e');lanternRed.emissiveColor=C('#7f3723');
box('street foundation',0,-.32,0,11,.60,17.8,dark,null,false);
const road=box('wet stone market aisle',0,-.06,0,7.0,.12,17,slate,null,false);stoneT.uScale=4;stoneT.vScale=7;
box('raised west terrace',-4.2,.08,0,2.4,.18,16.8,M.stone,null,false);box('raised east terrace',4.2,.08,0,2.4,.18,16.8,M.stone,null,false);
// Distant enclosing silhouettes; no navigable expansion.
for(let k=0;k<7;k++){const g=group('closed far eaves '+k,-10+k*3.3,0,11+(k%2)*1.1);box('unlit wall',0,1.5,0,3.2,3,2.8,dark,g,false);roof('silhouette roof',3.6,3.2,3,g)}
function sign(n,word,x,y,z,w,h,parent=null,rot=0){
 const t=tex(n,256,256,(c,W,H)=>{paper(c,W,H,'#e1d2af');c.strokeStyle='#704638';c.lineWidth=8;c.strokeRect(8,8,W-16,H-16);c.fillStyle='#372e27';c.font='bold 74px serif';c.textAlign='center';c.textBaseline='middle';[...word].forEach((v,i)=>c.fillText(v,W/2,H/2+(i-(word.length-1)/2)*84));});
 const m=mat(n,'#ffffff',t);m.emissiveColor=C('#29251c');const p=mesh(B.MeshBuilder.CreatePlane(n,{width:w,height:h,sideOrientation:B.Mesh.DOUBLESIDE},scene),x,y,z,m,parent,false);p.rotation.y=rot;return p;
}
const lanterns=[];
function lantern(n,x,y,z,lit,phase=0,p=null){
 const g=group(n,x,y,z,p);
 rod('lantern suspension',V(0,.31,0),V(0,.54,0),.025,dark,g,false);
 const shell=mesh(B.MeshBuilder.CreateLathe(n+' ribbed paper',{shape:[[.15,-.25],[.24,-.17],[.26,0],[.24,.19],[.14,.26]].map(([r,y])=>V(r,y,0)),tessellation:16,cap:B.Mesh.CAP_ALL},scene),0,0,0,lit,g,false);
 for(const y of [-.25,.26])cyl('lantern cap',0,y,0,.32,.32,.045,gold,g,12,false);
 rod('tassel',V(0,-.27,0),V(0,-.42,0),.042,red,g,false);
 lanterns.push({g,phase,base:g.rotation.z});return g;
}
const booths=[];
function stall(s,z,word,main){
 const g=group('old market stall '+word,s*4.2,0,z);g.rotation.y=s*Math.PI/2;
 box('aged stone platform',0,.15,0,3.1,.30,1.85,M.stone,g);
 for(const x of [-1.35,1.35])for(const d of [-.72,.72])box('stall cypress pillar',x,1.52,d,.14,2.75,.15,M.wood,g);
 box('stall rear wall',0,1.57,.78,2.85,2.55,.12,dark,g);
 roof('sweeping stall roof',3.65,2.3,2.86,g);
 box('stall counter',0,.76,-.37,2.55,.17,.77,M.wood,g);
 for(const x of [-1,1])box('counter legs',x,.43,-.37,.13,.65,.15,dark,g);
 for(let k=0;k<3;k++){const x=-.76+k*.7;box('paper-wrapped parcel',x,.91,-.37,.48,.15,.49,pale,g);box('parcel binding',x,.991,-.37,.065,.014,.50,red,g,false)}
 sign('shop banner '+word,word,0,2.3,-1.02,.60,1.12,g);
 lantern('stall outer lantern',-1.14,2.23,-1.04,main?warm:lanternRed,z,g);
 lantern('stall inner lantern',1.14,2.23,-1.04,main?warm:lanternRed,z+2,g);
 booths.push(g);return g;
}
stall(-1,-6.1,'纸扎',false);stall(1,-5.7,'冥衣',false);
const falseStall=stall(-1,2.55,'售名',true),trueStall=stall(1,2.55,'售名',true);
stall(-1,6.5,'寿材',false);stall(1,6.5,'灯铺',false);
// Paper sedan: timber shafts and paper sides, original fictional ritual prop.
const sedan=group('silent paper sedan',-4.0,0,-2.5);
for(const x of [-.67,.67]){box('carrying shaft',x,.65,0,.10,.12,2.4,dark,sedan);box('sedan upright',x,1.43,-.59,.09,1.58,.09,red,sedan);box('sedan upright',x,1.43,.59,.09,1.58,.09,red,sedan)}
box('sedan floor',0,.72,0,1.42,.15,1.43,gold,sedan);
box('paper sedan back',0,1.48,.60,1.32,1.47,.055,pale,sedan);
for(const x of [-.68,.68])box('paper sedan side',x,1.48,0,.055,1.47,1.2,red,sedan);
for(const x of [-.36,.36])box('hanging folded curtain',x,1.52,-.64,.60,1.36,.04,cloth,sedan);
roof('folded paper sedan canopy',1.85,1.86,2.35,sedan);
const sealTex=(name,right,visible)=>tex(name,256,256,(c,w,h)=>{paper(c,w,h,'#e5d6b3');c.strokeStyle='#957b51';c.lineWidth=6;c.strokeRect(12,12,w-24,h-24);if(visible){c.strokeStyle='#a2382b';c.lineWidth=10;c.strokeRect(52,52,152,152);c.beginPath();if(right==='mountain'){c.moveTo(67,170);c.lineTo(101,103);c.lineTo(128,151);c.lineTo(155,80);c.lineTo(190,170)}else{c.arc(128,128,48,0,Math.PI*2)}c.stroke();}else{c.fillStyle='#6f6351';c.font='bold 58px serif';c.textAlign='center';c.textBaseline='middle';c.fillText('名',128,128)}});
const sedanSeal=mat('sedan mountain seal','#ffffff',sealTex('original mountain seal','mountain',true));sedanSeal.emissiveColor=C('#393122');
const sealPlane=mesh(B.MeshBuilder.CreatePlane('half mountain mark',{width:.48,height:.48,sideOrientation:B.Mesh.DOUBLESIDE},scene),.713,1.45,-.2,sedanSeal,sedan,false);sealPlane.rotation.y=Math.PI/2;
// Ghost lamp, actual flame and metal stand, no full-screen overlay.
const lamp=group('shadow revealing lantern',3.9,0,-1.25);
cyl('lamp foot',0,.12,0,.48,.64,.24,gold,lamp,16);rod('lamp stalk',V(0,.20,0),V(0,1.35,0),.11,gold,lamp);
cyl('lamp oil cup',0,1.38,0,.47,.25,.20,gold,lamp,20);
const flame=sph('cold wick flame',0,1.61,0,.20,.50,.16,cold,lamp,14);
const light=new B.PointLight('unmasking light',V(3.5,2,-1.4),scene);light.diffuse=C('#7bded5');light.range=6;light.intensity=.12;
// Two names, same shop facade, different visible seal only after illuminating.
const notes=[];
for(const [i,g,kind] of [[0,falseStall,'circle'],[1,trueStall,'mountain']]){
 const hidden=sealTex('sealed name '+i,kind,false),revealed=sealTex('revealed name '+i,kind,true);
 const m=mat('name slip '+i,'#ffffff',hidden);m.emissiveColor=C('#342a20');
 const note=mesh(B.MeshBuilder.CreatePlane('name slip '+i,{width:.78,height:.78,sideOrientation:B.Mesh.DOUBLESIDE},scene),0,1.19,-.84,m,g,false);
 notes.push({m,hidden,revealed,note,kind});
}
const figures=[];
function person(x,z,i,co){
 const g=group('folded nameless guest '+i,x,0,z);g.rotation.y=Math.PI*.8;g.scaling.setAll(.93);
 const t=tex('paper guest '+i,350,512,(c,w,h)=>{villagerPaint(c,w,h,co);if(i===2){oval(c,165,144,48,63,'#e4d6af','#85744f',3)}});
 t.hasAlpha=true;const m=mat('folded guest '+i,'#ffffff',t);m.useAlphaFromDiffuseTexture=true;m.backFaceCulling=false;m.emissiveColor=C('#30291f');
 custom('paper guest fold '+i,[-.62,0,0,0,0,.08,.62,0,0,-.62,1.96,0,0,1.96,.08,.62,1.96,0],[0,1,3,1,4,3,1,2,4,2,5,4],[0,0,.5,0,1,0,0,1,.5,1,1,1],m,g,false);
 figures.push({g,x,z,phase:i*1.83,i});
}
person(-2.9,-4.7,0,'#875b4c');person(2.95,.3,1,'#527471');person(-2.9,4.6,2,'#8c8771');
const gate=group('exit to river',0,0,8.05);
for(const s of [-1,1])box('exit timber pillar',s*1.8,1.65,0,.25,3.3,.30,dark,gate);
box('exit crossbeam',0,3.18,0,4.05,.30,.5,M.wood,gate);roof('river exit eaves',4.65,1.9,3.33,gate);sign('river sign','渡口',0,2.5,-.30,.65,1.1,gate);
const exitSeal=box('mist gate',0,1.4,.12,3.25,2.65,.08,dark,gate,false);
lantern('exit light left',-1.45,2.3,-.35,warm,1,gate);lantern('exit light right',1.45,2.3,-.35,warm,3,gate);
const spots=[{id:'sedan',x:-2.25,z:-2.5,label:'观 · 纸轿'},{id:'lamp',x:2.35,z:-1.25,label:'照 · 阴灯'},{id:'false',x:-2.35,z:2.55,label:'辨 · 左摊'},{id:'true',x:2.35,z:2.55,label:'辨 · 右摊'},{id:'exit',x:0,z:6.65,label:'行 · 渡口'}];
const markerM=mat('warm inlaid guide','#d7b872');markerM.emissiveColor=C('#89734a');
const markers=spots.map(q=>mesh(B.MeshBuilder.CreateTorus('interaction '+q.id,{diameter:.82,thickness:.035,tessellation:24},scene),q.x,.025,q.z,markerM,null,false));
// ATMOSPHERE I: visual-only landscape outside the original walkable corridor.
// Actual photography is a distant card, not a fake 3D reconstruction or a new traversable region.
const atmosRoot=group('real and unreal landscape');
const farTex=tex('real Jiuhuashan photographic distance',1024,768,(c,w,h)=>c.drawImage(realValley,0,0,w,h));
// Keep the reviewed photograph byte-identical. Fill the complete perspective frustum
// rather than expose the rectangular edge of a distant scenic card.
const farMat=mat('mist-graded photographic backdrop','#000000');farMat.disableLighting=true;farMat.emissiveTexture=farTex;farMat.emissiveColor=C('#ffffff');farMat.specularColor=C('#000000');farMat.fogEnabled=false;
const backdrop={width:104,height:78,y:-4,z:28};
const farCard=mesh(B.MeshBuilder.CreatePlane('continuous real mountain distance',{width:backdrop.width,height:backdrop.height,sideOrientation:B.Mesh.DOUBLESIDE},scene),0,backdrop.y,backdrop.z,farMat,atmosRoot,false);farCard.receiveShadows=false;farCard.applyFog=false;
// A non-traversable earth extension closes the stage edges without changing a single walkable bound.
const outerGround=mat('weathered earth outside market','#53584e',plasterT);
const terrain=box('continuous visual earth beneath old village',0,-.095,12,100,.12,74,outerGround,atmosRoot,false);terrain.receiveShadows=false;
const bark=mat('dry desaturated branch bark','#3b3b32'),ruin=mat('crumbling old plaster','#888276'),weatherWood=mat('old rough dark wood','#4b4439'),ash=mat('dry grass and ash','#777467'),crowMat=mat('black crow plumage','#202a2a');
crowMat.specularColor=C('#353b3b');
function limb(n,a,b,base,tip,p){const delta=b.subtract(a),o=cyl(n,0,0,0,tip,base,delta.length(),bark,p,9,false);o.position=a.add(b).scale(.5);o.rotationQuaternion=B.Quaternion.FromUnitVectorsToRef(B.Axis.Y,delta.normalize(),new B.Quaternion());return o}
function deadTree(x,z,flip,size){
 const g=group('crooked lifeless tree',x,0,z,atmosRoot);g.scaling.setAll(size);g.scaling.x*=flip;
 const paths=[
 [[0,0,0],[-.17,1.15,.10],[.16,2.35,.14],[.03,3.55,.06],[-.46,4.46,.03]],
 [[.16,2.35,.14],[-.82,3.12,-.05],[-1.42,3.83,-.13],[-1.88,4.04,-.21]],
 [[-.82,3.12,-.05],[-1.20,3.78,.27],[-1.01,4.15,.39]],
 [[.03,3.55,.06],[.83,4.03,.14],[1.38,4.2,.23]],
 [[.83,4.03,.14],[.91,4.56,.08],[.69,4.81,.04]],
 [[-.17,1.15,.10],[.70,2.00,-.19],[1.17,2.35,-.20]],
 [[0,0,0],[-.58,.11,-.43],[-.90,.04,-.56]],
 [[0,0,0],[.42,.09,.40],[.73,.025,.53]]
 ];
 paths.forEach((path,i)=>path.slice(1).forEach((q,k)=>{const r=i===0?[.48,.34,.22,.13,.035]:i>=6?[.19,.10,.028]:[.17,.105,.05,.018];limb('tapered dead branch',V(...path[k]),V(...q),r[Math.min(k,r.length-1)],r[Math.min(k+1,r.length-1)],g)}));
 return g;
}
deadTree(-4.5,-3.9,1,1.12);deadTree(4.6,4.8,-1,.88);
// Realistically sparse ruin details are noninteractive. Keep their complete footprint outside x +/- 2.45.
for(const [x,z,s] of [[-5.6,-.4,-1],[5.7,6.6,1]]){
 const g=group('abandoned courtyard trace',x,0,z,atmosRoot);
 box('ragged low plaster wall',0,.65,0,1.55,1.3,1.0,ruin,g,false);
 for(let k=0;k<5;k++){const q=box('fallen bricks',s*(.1+k*.17),1.28-k*.10,0,.23,.19,.49,weatherWood,g,false);q.rotation.z=s*.08*k}
 const door=box('leaning disused door plank',s*.75,1.0,.64,.60,1.8,.11,weatherWood,g,false);door.rotation.z=s*.16;
 box('abandoned stool seat',-s*.32,.48,-.68,.52,.10,.33,weatherWood,g,false);
 for(const a of [-1,1])box('stool legs',-s*.32+a*.2,.25,-.68,.10,.46,.13,weatherWood,g,false);
}
// Distant roof/temple silhouette, clearly fictional geometry behind existing stalls.
const shrine=group('forgotten shrine beyond market',0,0,15,atmosRoot);
box('distant shrine base',0,.42,0,5.4,.84,2.4,dark,shrine,false);
box('distant shrine dark wall',0,2.05,0,4.65,2.8,2.1,weatherWood,shrine,false);
for(const x of [-2.13,2.13])box('distant shrine pillar',x,2.05,-1.15,.20,2.8,.20,dark,shrine,false);
roof('distant old temple roof',5.6,3.2,3.52,shrine);
box('empty shrine doorway',0,1.88,-1.08,1.35,2.4,.12,dark,shrine,false);
const clothRoot=group('overhead faded paper banners',0,0,.2,atmosRoot);
rod('old hanging cord',V(-3.0,4.22,0),V(3.0,4.22,0),.026,weatherWood,clothRoot,false);
const hanging=[];
for(const [i,x] of [-1.85,0,1.65].entries()){
 const g=group('weathered torn hanging paper '+i,x,4.20,0,clothRoot);
 custom('irregular pennant '+i,[-.27,0,0,.27,0,0,.23,-.55,.02,.02,-.72,.04,-.07,-.48,0,-.24,-.65,.01],[0,1,2,0,2,4,0,4,5,2,3,4],[0,1,1,1,1,.2,.5,0,.35,.3,0,.05],i===1?cloth:red,g,false);
 hanging.push(g);
}
// A small articulated crow. Real triangular wings, feathered outline, no billboard for flight.
const bird=group('one crow perched',-3.74,5.10,-3.7,atmosRoot);
sph('crow torso',0,0,0,.27,.29,.54,crowMat,bird,12,false);
sph('crow head',0,.10,-.23,.24,.23,.25,crowMat,bird,12,false);
const beak=mesh(B.MeshBuilder.CreateCylinder('tapered crow beak',{diameterTop:0,diameterBottom:.12,height:.20,tessellation:8},scene),0,.09,-.40,crowMat,bird,false);beak.rotation.x=-Math.PI/2;
custom('crow tail fan',[-.11,-.06,.15,.11,-.06,.15,.18,-.03,.56,0,-.06,.51,-.18,-.03,.56],[0,1,2,0,2,3,0,3,4],[0,0,1,0,1,1,.5,1,0,1],crowMat,bird,false);
const wings=[];
for(const s of [-1,1]){
 const g=group('crow wing pivot '+s,s*.09,.02,-.04,bird);
 const pts=[0,0,-.17,s*.30,.015,-.21,s*.62,0,-.07,s*.71,-.015,.16,s*.56,0,.14,s*.48,0,.23,s*.37,0,.18,s*.28,0,.26,0,0,.20];
 const uv=Array.from({length:9},(_,i)=>[i/8,i===0?0:1]).flat();const ids=[];for(let k=1;k<8;k++)ids.push(0,k,k+1);
 const o=custom('continuous feathered wing '+s,pts,ids,uv,crowMat,g,false);crowMat.backFaceCulling=false;wings.push({g,s,o});
}
const crow={stage:'perched',age:0,triggers:0,played:0,pending:false};
let atmosphereOn=true,crowAudio=null,crowDecode=null,crowAudioError=null,crowSource=null,crowPanner=null,crowGain=null;
function unlockCrow(){
 try{
  sound??=new (window.AudioContext||window.webkitAudioContext)();sound.resume();
  if(!crowDecode){const bytes=Uint8Array.from(atob(ATMOS_ART.crow.split(',')[1]),x=>x.charCodeAt(0));crowDecode=sound.decodeAudioData(bytes.buffer).then(v=>{crowAudio=v;if(crow.pending&&crow.stage==='flight')playCrow()}).catch(e=>{crowAudioError=String(e)})}
 }catch(e){crowAudioError=String(e)}
}
function playCrow(){
 if(crow.played||!crowAudio||!sound){crow.pending=true;return}
 try{
  crowSource=sound.createBufferSource();crowSource.buffer=crowAudio;
  crowPanner=sound.createPanner();crowPanner.panningModel='equalpower';crowPanner.distanceModel='inverse';crowPanner.refDistance=3;crowPanner.maxDistance=30;crowPanner.rolloffFactor=1.25;
  crowGain=sound.createGain();crowGain.gain.value=.55;crowSource.connect(crowPanner).connect(crowGain).connect(sound.destination);
  crowPanner.positionX.value=bird.position.x;crowPanner.positionY.value=bird.position.y;crowPanner.positionZ.value=bird.position.z;
  crowSource.start();crow.played++;crow.pending=false;
 }catch(e){crowAudioError=String(e)}
}
function atmosphere(v,adjustCamera=false){
 atmosphereOn=!!v;atmosRoot.setEnabled(atmosphereOn);
 scene.clearColor.set(.204,.294,.314,1);scene.fogColor.copyFrom(C('#344b50'));scene.fogDensity=atmosphereOn?.042:.032;
 sky.intensity=atmosphereOn?.46:.54;sun.intensity=atmosphereOn?.42:.50;
 if(adjustCamera){cam.position.set(...(atmosphereOn?[2.7,5.9,-15.4]:[3.8,7,-14.4]));cam.setTarget(V(0,1.1,.8));cam.fov=atmosphereOn?.71:.76;}
}
function stepAtmosphere(dt){
 if(!atmosphereOn)return;
 for(const [i,g] of hanging.entries())g.rotation.x=.045*Math.sin(state.clock*1.3+i);
 if(crow.stage==='perched'&&hero.position.z>-5.65&&hero.position.z<-2.0){
  crow.stage='flight';crow.age=0;crow.triggers++;playCrow();
 }
 if(crow.stage==='flight'){
  crow.age=Math.min(4.3,crow.age+dt);const u=crow.age/4.3;
  bird.position.set(-3.74+11.5*u,5.1+.65*Math.sin(u*Math.PI)+1.15*u*u,-3.7+15*u);
  bird.rotation.y=Math.atan2(-11.5,-15);bird.rotation.z=.08*Math.sin(u*6);
  for(const q of wings)q.g.rotation.z=q.s*(.08+.70*Math.sin(crow.age*18));
  if(crowPanner){crowPanner.positionX.value=bird.position.x;crowPanner.positionY.value=bird.position.y;crowPanner.positionZ.value=bird.position.z;}
  if(crow.age>=4.3){crow.stage='gone';crow.pending=false;bird.setEnabled(false);}
 }else if(crow.stage==='perched'){for(const q of wings)q.g.rotation.z=q.s*1.14;}
 if(sound&&sound.listener.positionX){sound.listener.positionX.value=hero.position.x;sound.listener.positionY.value=1.6;sound.listener.positionZ.value=hero.position.z}
}
function atmosphereInspect(){
 const meshes=bird.getChildMeshes(),W=engine.getRenderWidth(),H=engine.getRenderHeight(),vp=cam.viewport.toGlobal(W,H),transform=scene.getTransformMatrix();
 let ymin=Infinity,ymax=-Infinity,projected=[Infinity,Infinity,-Infinity,-Infinity],vertexCount=0;
 for(const m of meshes){
  m.computeWorldMatrix(true);const bb=m.getBoundingInfo().boundingBox;ymin=Math.min(ymin,bb.minimumWorld.y);ymax=Math.max(ymax,bb.maximumWorld.y);
  const pos=m.getVerticesData(B.VertexBuffer.PositionKind);if(!pos)continue;
  for(let i=0;i<pos.length;i+=3){const p=B.Vector3.Project(V(pos[i],pos[i+1],pos[i+2]),m.getWorldMatrix(),transform,vp);
   projected=[Math.min(projected[0],p.x),Math.min(projected[1],p.y),Math.max(projected[2],p.x),Math.max(projected[3],p.y)];vertexCount++;}
 }
 const corners=[];
 for(const [x,y] of [[0,0],[W,0],[0,H],[W,H]]){
  const n=B.Vector3.Unproject(V(x,y,0),W,H,B.Matrix.Identity(),cam.getViewMatrix(),cam.getProjectionMatrix()),f=B.Vector3.Unproject(V(x,y,1),W,H,B.Matrix.Identity(),cam.getViewMatrix(),cam.getProjectionMatrix()),v=f.subtract(n),p=n.add(v.scale((backdrop.z-n.z)/v.z));
  corners.push([p.x,p.y]);
 }
 const edgeClear=Math.min(...corners.map(([x,y])=>Math.min(backdrop.width/2-Math.abs(x),backdrop.height/2-Math.abs(y-backdrop.y))));

 return {enabled:atmosphereOn,photo:{source:ATMOS_ART.photoSha,derived:ATMOS_ART.gradedSha,dimensions:[realValley.naturalWidth,realValley.naturalHeight],enabled:farCard.isEnabled(),texture:farTex.getSize(),corners,edgeClear,terrain:terrain.isEnabled()},camera:{position:cam.position.asArray(),rotation:cam.rotation.asArray(),fov:cam.fov},crow:{stage:crow.stage,age:crow.age,triggers:crow.triggers,position:bird.position.asArray(),wings:wings.map(q=>q.g.rotation.z),bounds:[ymin,ymax],visible:bird.isEnabled(),projected,vertexCount,viewport:[W,H]},audio:{source:ATMOS_ART.crowSha,ready:!!crowAudio,frames:crowAudio?.length??0,duration:crowAudio?.duration??0,played:crow.played,error:crowAudioError,panner:crowPanner?{ref:crowPanner.refDistance,rolloff:crowPanner.rolloffFactor,gain:crowGain.gain.value,position:[crowPanner.positionX.value,crowPanner.positionY.value,crowPanner.positionZ.value]}:null,listener:sound?.listener.positionX?[sound.listener.positionX.value,sound.listener.positionY.value,sound.listener.positionZ.value]:null,context:sound?.state??null},fog:scene.fogDensity,sky:sky.intensity,sun:sun.intensity};
}
const state={phase:0,clock:0,paused:false,clue:false,lit:false,wrong:0,chosen:null,ending:0,finished:false,near:null,pending:null};
atmosphere(true,true);

const objectives=['找那顶送你名字来的纸轿','到阴灯前，照出名帖暗印','辨认两张名帖，找与纸轿相同的山纹','带着残契去渡口','此回终 · 名字仍未归来'];
let keys={},joy={x:0,y:0,id:null},near=null,dialogMode='pause',tagAge=0;
const extra=document.createElement('button');extra.id='choiceConfirm';extra.textContent='认下此名';extra.hidden=true;$('resume').after(extra);
const back=document.createElement('button');back.id='backVillage';back.textContent='返回纸村';back.className='alt';$('restart').after(back);
function tell(who,text,tag=''){$('speaker').textContent=who;$('line').textContent=text;$('tag').textContent=tag;$('tag').classList.toggle('show',!!tag);tagAge=tag?2.3:0}
function release(){keys={};joy={x:0,y:0,id:null};$('knob').style.transform=''}
function show(title,bodyText,mode='pause'){dialogMode=mode;state.paused=true;release();if(sound)sound.suspend().catch(()=>{});$('dialogTitle').textContent=title;$('dialogBody').textContent=bodyText;$('dialogBody').style.whiteSpace='pre-line';$('resume').textContent=mode==='choice'?'暂不认名':mode==='end'?'留在阴市':'继续';extra.hidden=mode!=='choice';$('dialog').hidden=false;refresh()}
function close(){state.pending=null;state.paused=false;if(sound)sound.resume().catch(()=>{});$('dialog').hidden=true;extra.hidden=true;refresh()}
function refresh(){
 near=null;if(!state.paused&&!state.finished){const allowed=state.phase===0?['sedan']:state.phase===1?['lamp']:state.phase===2?['false','true']:['exit'];near=spots.find(q=>allowed.includes(q.id)&&Math.hypot(hero.position.x-q.x,hero.position.z-q.z)<1.04)||null}
 state.near=near?.id??null;$('act').disabled=!near;$('act').textContent=near?.label??'观';$('objective').textContent=objectives[state.phase];
 markers.forEach((m,i)=>m.setEnabled(!state.finished&&((state.phase===0&&i===0)||(state.phase===1&&i===1)||(state.phase===2&&(i===2||i===3))||(state.phase===3&&i===4))));
}
let sound=null;window.addEventListener('pointerdown',unlockCrow,{once:true,capture:true});window.addEventListener('keydown',unlockCrow,{once:true,capture:true});function cue(f){try{sound??=new (window.AudioContext||window.webkitAudioContext)();sound.resume();const n=sound.currentTime;for(const k of [1,1.498]){const o=sound.createOscillator(),g=sound.createGain();o.frequency.value=f*k;g.gain.setValueAtTime(.045,n);g.gain.exponentialRampToValueAtTime(.0001,n+.75);o.connect(g).connect(sound.destination);o.start(n);o.stop(n+.8)}}catch(_){}}
function interact(){
 if(state.paused||!near||state.finished)return;
 if(near.id==='sedan'&&state.phase===0){state.clue=true;state.phase=1;tell('纸轿','轿帘无风自开。轿身留着一枚山纹朱印。两处售名摊，真名的印与它相同。','山纹朱印');cue(174)}
 else if(near.id==='lamp'&&state.phase===1){state.lit=true;state.phase=2;notes.forEach(q=>q.m.diffuseTexture=q.revealed);light.intensity=.80;tell('阴灯','青火骤明，两张名帖露出不同暗印：一圆一山。别听摊主说了什么，要看印。','阴灯照名');cue(293)}
 else if(state.phase===2&&(near.id==='false'||near.id==='true')){state.pending=near.id;show('售名摊',near.id==='true'?'摊主：这个名字是你的。\n名帖朱印：山纹，与你在纸轿所见相同。':'摊主：这个名字是你的。\n名帖朱印：圆纹，与纸轿山纹不同。','choice')}
 else if(near.id==='exit'&&state.phase===3){state.phase=4;state.ending++;state.finished=true;tell('渡口无声','你拿回的并不是名字，而是半张契书。另一半被带往还名渡。','第二回 · 终');show('阴市寻名 · 此回终','阴市只卖名字的影子。\n半张契书上写着：欠一名，渡一魂。\n下一回：还名渡（尚未开放）。','end')}
 refresh();
}
extra.onclick=()=>{if(!state.paused||dialogMode!=='choice'||state.phase!==2||!state.pending)return;const selected=state.pending;close();if(selected==='false'){state.wrong++;tell('假名摊','朱印对不上，纸名化成灰。没有取走你的东西，再仔细辨一辨。','假名');cue(116)}else{state.chosen='mountain';state.phase=3;exitSeal.setEnabled(false);tell('真名摊','山纹相合，名帖却裂为半张契书：欠一名，渡一魂。去渡口吧。','半张残契');cue(349)}refresh()};
$('act').onclick=interact;$('pause').onclick=()=>show('暂歇片刻','阴市不催赶客人。');$('resume').onclick=close;$('restart').textContent='重新入市';$('restart').onclick=()=>parent.postMessage({type:'zhiguai-restart-market'},'*');back.onclick=()=>parent.postMessage({type:'zhiguai-return-village'},'*');
const allowedKeys=['w','a','s','d','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','e'];
window.addEventListener('keydown',e=>{if(allowedKeys.includes(e.key)){e.preventDefault();if(e.key==='e'&&!e.repeat)interact();else if(!state.paused)keys[e.key]=true}});window.addEventListener('keyup',e=>keys[e.key]=false);window.addEventListener('blur',release);
document.addEventListener('visibilitychange',()=>{if(document.hidden){release();if(!state.paused)show('暂歇片刻','待你归来。')}});
const pad=$('pad');function moveJoy(e){const r=pad.getBoundingClientRect(),dx=e.clientX-r.left-r.width/2,dy=e.clientY-r.top-r.height/2,k=Math.max(r.width*.36,Math.hypot(dx,dy));joy.x=dx/k;joy.y=dy/k;$('knob').style.transform='translate('+joy.x*r.width*.27+'px,'+joy.y*r.width*.27+'px)'}
pad.onpointerdown=e=>{if(state.paused||joy.id!==null)return;pad.setPointerCapture(e.pointerId);joy.id=e.pointerId;moveJoy(e)};pad.onpointermove=e=>{if(joy.id===e.pointerId)moveJoy(e)};pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=e=>{if(joy.id===e.pointerId){joy={x:0,y:0,id:null};$('knob').style.transform=''}};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function step(dt){
 if(state.paused)return;dt=Math.min(.05,dt);state.clock+=dt;
 const dx=(keys.d||keys.ArrowRight?1:0)-(keys.a||keys.ArrowLeft?1:0)+joy.x,dz=(keys.w||keys.ArrowUp?1:0)-(keys.s||keys.ArrowDown?1:0)-joy.y,len=Math.hypot(dx,dz);
 if(len>.05){const k=Math.min(1,len)/len;hero.position.x=clamp(hero.position.x+dx*k*3.1*dt,-2.45,2.45);hero.position.z=clamp(hero.position.z+dz*k*3.1*dt,-7.2,7.1);hero.rotation.y=Math.atan2(-dx,-dz);body.position.y=Math.max(0,Math.sin(state.clock*10))*.115;legs.forEach((g,i)=>g.rotation.x=Math.sin(state.clock*10+i*Math.PI)*.14)}else{body.position.y=Math.sin(state.clock*3)*.009;legs.forEach(g=>g.rotation.x=0)}
 tal.rotation.x=.11+.09*Math.sin(state.clock*6);
 for(const q of lanterns)q.g.rotation.z=.035*Math.sin(state.clock*1.8+q.phase);
 flame.scaling.y=.50*(1+.12*Math.sin(state.clock*7));
 for(const q of figures){q.g.position.z=q.z+.34*Math.sin(state.clock*.52+q.phase);q.g.rotation.y=state.lit?Math.atan2(hero.position.x-q.g.position.x,hero.position.z-q.g.position.z)+Math.PI:Math.PI*.8;q.g.rotation.z=.018*Math.sin(state.clock*1.7+q.phase)}
 stepAtmosphere(dt);
 if(tagAge>0){tagAge-=dt;if(tagAge<=0)$('tag').classList.remove('show')}
 refresh();
}
const qa=window.__journeyQA===true||new URLSearchParams(location.search).has('qa');
engine.runRenderLoop(()=>{if(!qa)step(engine.getDeltaTime()/1000);scene.render()});window.addEventListener('resize',()=>{engine.resize();release()});window.addEventListener('pagehide',()=>{scene.dispose();engine.dispose();if(sound)sound.close().catch(()=>{})},{once:true});refresh();
if(qa)window.__market={atmosphereInspect,setAtmosphere:(v,camera=false)=>{atmosphere(v,camera);scene.render()},advance:(n=1)=>{for(let i=0;i<n;i++)step(.025);scene.render()},inspect:()=>({state:{...state},player:hero.position.asArray(),figures:figures.map(q=>[...q.g.position.asArray(),q.g.rotation.y]),lanterns:lanterns.map(q=>q.g.rotation.z),flame:flame.scaling.asArray(),notes:notes.map(q=>({kind:q.kind,revealed:q.m.diffuseTexture===q.revealed})),light:light.intensity,exitOpen:!exitSeal.isEnabled(),mesh:scene.meshes.length,triangles:scene.meshes.reduce((s,m)=>s+m.getTotalIndices()/3,0),engine:engine.getGlInfo(),viewport:[engine.getRenderWidth(),engine.getRenderHeight()],visible:!$('dialog').hidden,objective:$('objective').textContent})};
})();
