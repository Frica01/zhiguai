import pathlib,json,hashlib
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
Q=pathlib.Path('_base/Q.html').read_text();s=Q
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(Q)=='6b40b9eacf58bd339d08ed5f3e79091d4ac40cc98e3071c818703d6e5c276ccf'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a[:100]
 s=s.replace(a,b,1);patches.append((a,b))
anchor=" const bound=coffinAt(hx-4.10,108.85,false),open=coffinAt(hx+4.10,108.85,true);"
art=""" 
 // Three additional black coffins in the existing hall: no new scare or clue triggers.
 const denseCoffins=[];
 function denseCoffin(label,xx,zz,turn,red){
  const y=height(xx,zz)+.31,ww=1.06,dd=2.24,cs=Math.cos(turn),sn=Math.sin(turn);
  function at(u,v,h){return [xx+u*cs+v*sn,h,zz-u*sn+v*cs];}
  const bodyRings=[[y,.70,.46,2.00],[y+.45,.84,.58,2.15]];
  const lidRings=[[y+.45,.92,.68,2.24],[y+.60,.70,.53,2.13]];
  function form(n,rs,m){
   const pp=[],ii=[];
   for(const [h,w1,w2,d] of rs)for(const [u,v] of [[-w1/2,-d/2],[w1/2,-d/2],[w2/2,d/2],[-w2/2,d/2]])pp.push(...at(u,v,h));
   for(let k=0;k<4;k++){const j=(k+1)%4;ii.push(k,j,j+4,k,j+4,k+4);}
   ii.push(0,2,1,0,3,2,4,5,6,4,6,7);const q=mesh(label+' '+n,pp,ii,null,null,m);parts.push(q);return q;
  }
  const body=form('tapered black coffin',bodyRings,black),lid=form('black lid',lidRings,black);
  for(const dz of [-.67,.67]){
   const c=at(0,dz,y),gy=height(c[0],c[2]);const q=block(label+' grounded trestle',c[0],(gy+y)/2,c[2],ww,y-gy,.22,timber);q.rotation.y=turn;
  }
  const proxy={x:xx,z:zz,w:Math.abs(cs)*ww+Math.abs(sn)*dd,d:Math.abs(cs)*dd+Math.abs(sn)*ww};
  boxes.push(proxy);obstacles.push(proxy);
  let cords=0;
  if(red)for(const dz of [-.80,-.40,0,.40,.80]){
   const a=at(-.47,dz,y+.61),b=at(.47,dz,y+.61);
   const q=pole(label+' weathered red cord',V(...a),V(...b),.009,.009,inkred,6);parts.push(q);cords++;
   for(const side of [-1,1]){const c=at(side*.47,dz,y+.61),d=at(side*.34,dz,y+.04);parts.push(pole(label+' side red cord',V(...c),V(...d),.009,.009,inkred,6));cords++;}
  }
  denseCoffins.push({label,kind:red?'red-line':'closed',x:xx,z:zz,y,turn,cords,proxy,body,lid});
 }
 denseCoffin('left inner',hx-2.78,109.05,0,false);
 denseCoffin('right front',hx+1.90,107.40,0,true);
 denseCoffin('left rear',hx-3.75,111.30,Math.PI/2,false);
 function denseInspect(){return denseCoffins.map(a=>({kind:a.kind,label:a.label,x:a.x,z:a.z,y:a.y,turn:a.turn,cords:a.cords,proxy:{...a.proxy}}));}
"""
patch(anchor,anchor+art)
patch("cords:a.cords,proxy:{...a.proxy}}))],scare:","cords:a.cords,proxy:{...a.proxy}})),...denseInspect()],scare:")
# Insert an actual animated soft-edge ribbon at the already-present incense tip. No particles spawn each frame.
anchor2=" function altarTick(t){"
smoke=""" 
 const smokeMat=mat('altar restrained incense smoke','#b0aaa0');smokeMat.disableLighting=true;smokeMat.diffuseColor=C('#000000');smokeMat.emissiveColor=C('#b0aaa0');smokeMat.specularColor=C('#000000');smokeMat.backFaceCulling=false;smokeMat.alpha=.44;
 const smokeOrigin=sticks[2].slice();smokeOrigin[1]+=.008;
 const smokePositions=[],smokeColors=[],smokeIndices=[],smokeN=20;
 function smokePoint(u,t){return [smokeOrigin[0]+.085*u*u*Math.sin(t*.83+u*5),smokeOrigin[1]+u*.47,smokeOrigin[2]+.07*u*u*Math.sin(t*.62+u*4+1.2)];}
 function smokeVertices(t){
  let k=0;
  for(let plane=0;plane<2;plane++)for(let i=0;i<=smokeN;i++){
   const u=i/smokeN,c=smokePoint(u,t),w=.009+.052*u;
   for(const side of [-1,0,1]){smokePositions[k++]=c[0]+(plane===0?side*w:0);smokePositions[k++]=c[1];smokePositions[k++]=c[2]+(plane===1?side*w:0);}
  }
 }
 smokeVertices(0);
 for(let plane=0;plane<2;plane++)for(let i=0;i<=smokeN;i++){
  const u=i/smokeN,a=.55*Math.pow(Math.sin(Math.PI*u),.65);
  for(const side of [-1,0,1])smokeColors.push(1,1,1,side===0?a:0);
  if(i<smokeN)for(let j=0;j<2;j++){const k=plane*(smokeN+1)*3+i*3+j;smokeIndices.push(k,k+3,k+1,k+1,k+3,k+4);}
 }
 const smokeMesh=keep(mesh('incense thin drifting smoke',smokePositions,smokeIndices,smokeColors,null,smokeMat));
 smokeMesh.useVertexColors=true;smokeMesh.hasVertexAlpha=true;smokeMesh.setVerticesData(B.VertexBuffer.PositionKind,smokePositions,true);
 function smokeTick(t){smokeVertices(t);smokeMesh.updateVerticesData(B.VertexBuffer.PositionKind,smokePositions,true,false);}
 function smokeInspect(){return {origin:smokeOrigin.slice(),anchor:[smokePositions[3],smokePositions[4],smokePositions[5]],height:.47,alpha:smokeMat.alpha,vertices:smokePositions.length/3,tip:smokePoint(1,elapsed),mid:smokePoint(.5,elapsed),sample:smokePositions.slice(90,102)};}
"""
patch(anchor2,smoke+anchor2+"smokeTick(t);")
patch("incense:{ashY:top+.158,sticks},flames:","incense:{ashY:top+.158,sticks},smoke:smokeInspect(),flames:")
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==Q
(E/'Q.html').write_text(Q);(E/'N.html').write_text(s)
(E/'density-build.json').write_text(json.dumps({'Q':sha(Q),'N':sha(s),'reversible':True,'scope':'three extra closed coffins, one red cord array, and a thin deterministic incense smoke ribbon; preserve all existing game behavior'},indent=2))
