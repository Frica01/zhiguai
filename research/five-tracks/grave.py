
def patch(s,replace):
 s=replace(s,"// Recessed grave markers; no item collecting or forced gameplay.","""// Original fictional epitaph atlas; no external assets or random sequence changes.
const graveNames=['王氏之墓','李公之墓','陳氏之墓','周氏之墓','趙公之墓','無名之墓','沈氏之墓','徐公之墓','何氏之墓','許氏之墓','林公之墓','孫氏之墓','顧氏之墓','鄭公之墓','吳氏之墓'];
const graveTalk={0:'夜深了，走路輕些。',5:'我連名字都忘了，你倒是有心。',10:'別在碑前久站，山風涼。'};
const graveRecords=[],graveAtlas=new B.DynamicTexture('fictional engraved epitaph atlas',{width:1024,height:2048},scene,true),graveCtx=graveAtlas.getContext();
graveAtlas.hasAlpha=true;graveCtx.clearRect(0,0,1024,2048);graveCtx.textAlign='center';graveCtx.textBaseline='middle';
for(let i=0;i<15;i++){const X=(i%4)*256,Y=Math.floor(i/4)*512,portrait=i in graveTalk;graveCtx.save();graveCtx.translate(X,Y);graveCtx.strokeStyle='#4c4038';graveCtx.lineWidth=4;graveCtx.strokeRect(26,24,204,464);
if(portrait){graveCtx.fillStyle='#292e30';graveCtx.beginPath();graveCtx.ellipse(128,101,47,59,0,0,Math.PI*2);graveCtx.fill();graveCtx.strokeStyle='#888078';graveCtx.lineWidth=3;graveCtx.stroke();graveCtx.fillStyle='#787168';graveCtx.beginPath();graveCtx.ellipse(128,91,22,32,0,0,Math.PI*2);graveCtx.fill();graveCtx.beginPath();graveCtx.ellipse(128,133,36,15,0,0,Math.PI*2);graveCtx.fill();graveCtx.fillStyle='#373536';graveCtx.fillRect(114,85,7,4);graveCtx.fillRect(135,85,7,4);graveCtx.fillRect(121,107,14,3);}
graveCtx.font='bold 64px "Noto Serif CJK SC","Songti SC",serif';
[...graveNames[i]].forEach((ch,j)=>{const y=(portrait?205:104)+j*(portrait?63:76);graveCtx.fillStyle='#281e1e';graveCtx.fillText(ch,130,y+3);graveCtx.fillStyle='#ad5650';graveCtx.fillText(ch,128,y);});
graveCtx.restore();}graveAtlas.update();
const graveInk=mat('weathered cinnabar engraving','#ffffff');graveInk.diffuseTexture=graveAtlas;graveInk.useAlphaFromDiffuseTexture=true;graveInk.transparencyMode=B.Material.MATERIAL_ALPHATEST;graveInk.alphaCutOff=.2;graveInk.backFaceCulling=false;graveInk.emissiveColor=C('#25201e');
function graveLetter(s,i){s.computeWorldMatrix(true);const a=s.getWorldMatrix(),z=-.097;const pts=[[-.32,-.59,z],[.32,-.59,z],[.32,.59,z],[-.32,.59,z]].map(p=>B.Vector3.TransformCoordinates(V(...p),a).asArray());const u=(i%4)/4,v=1-Math.floor(i/4)/4;const m=mesh('engraved stele face',pts.flat(),[0,2,1,0,3,2],null,[u,v-.25,u+.25,v-.25,u+.25,v,u,v],graveInk);m.isPickable=false;staticMeshes.push(m);graveRecords.push({id:i,name:graveNames[i],x:s.position.x,z:s.position.z,y:s.position.y,front:[Math.sin(-s.rotation.y),-Math.cos(s.rotation.y)],portrait:i in graveTalk});}
""")
 s=replace(s,"staticMeshes.push(b,s);solids.push({x,z,r:.5})}","staticMeshes.push(b,s);graveLetter(s,i);solids.push({x,z,r:.5})}")
 s=replace(s,"<button id=\"hall-inspect\" hidden>","<button id=\"grave-talk\" hidden style=\"position:absolute;right:12px;bottom:110px;z-index:3;min-height:44px\">與碑中人搭話</button><button id=\"hall-inspect\" hidden>")
 s=replace(s,"function tick(dt){if(!running||paused)return;","""const graveButton=document.getElementById('grave-talk');let graveActive=null,graveReply=null;
function graveSync(){graveActive=running&&!paused?graveRecords.filter(g=>g.portrait&&Math.hypot(x-g.x,z-g.z)<1.95&&((x-g.x)*g.front[0]+(z-g.z)*g.front[1])>.38).sort((a,b)=>Math.hypot(x-a.x,z-a.z)-Math.hypot(x-b.x,z-b.z))[0]||null:null;graveButton.hidden=!graveActive;}
graveButton.onclick=()=>{graveSync();if(!graveActive)return;graveReply={id:graveActive.id,text:graveTalk[graveActive.id]};notify(graveReply.text)};
function tick(dt){if(!running||paused)return;""")
 s=replace(s,"perspective.apply(hop)}","perspective.apply(hop);graveSync()}")
 s=replace(s,"paused=v;menu.hidden=!v;","paused=v;menu.hidden=!v;graveSync();")
 s=replace(s,"festival.reset();setPause(false);","festival.reset();graveReply=null;setPause(false);")
 s=replace(s,"window.qa={moundBudget:","window.qa={graveDetails:()=>({records:graveRecords,active:graveActive?.id??null,reply:graveReply,ready:graveAtlas.isReady(),allowed:(undefined)}),moundBudget:")
 return s
