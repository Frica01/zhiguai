import pathlib,json,hashlib
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
def get(folder,n,d):
 s=pathlib.Path(folder,n+'.html').read_text();assert sha(s)==d;return s
D=get('_hall','D','60d1fd72f768b594adb5cf53bb6817312440722f54eb0fec7528c23e9e04eedb')
S=get('_silk','S','7202097b666b94b8ffdc6758f4fbff119ce8480b43986dfa0d0da0d396247d96')
C=get('_silk','C','80f3b66dba80bf49e24837fe1fc4900024ffd2cdb16499c74941961bdadff416')
def section(s,a,b):
 assert s.count(a)==s.count(b)==1
 return s[s.index(a):s.index(b,s.index(a))]
end="  const q=add(mesh('knotted red silk panel'"
a=section(S,'  for(const dir of [-1,1]){\n   strip(t=>[center[0]',end)
b=section(C,'  // Irregular layered fabric bunch',end)
assert S.replace(a,b,1)==C and D.count(a)==1
s=D.replace(a,b,1);P=s
anchor=" block('hall roof ridge',hx,hy+4.42,hz,12.5,.19,.22,tile);"
extra=""" 
 // Local hall finish: close the visible gable gaps without altering existing collision proxies.
 const upper=mat('hall upper weathered plaster','#9c9078');upper.diffuseTexture=wall.diffuseTexture;upper.emissiveColor=C('#403a2c');upper.backFaceCulling=false;
 block('hall rear upper infill',hx,hy+2.735,112.2,11.3,.59,.24,upper);
 for(const side of [-1,1]){
  const xx=hx+side*5.65,coords=[[105.8,2.44],[112.2,2.44],[112.2,3.06],[109,4.34],[105.8,3.06]],pp=[],uv=[];
  for(const [zz,y] of coords){pp.push(xx,hy+y,zz);uv.push((zz-105.8)/2,y*.5);}
  const q=mesh('hall plaster gable infill',pp,[0,1,2,0,2,3,0,3,4],null,uv,upper);parts.push(q);
 }
 // Exact clipping of the established terrain triangles, no change to terrain/character height.
 const floorMat=mat('hall weathered gray brick floor','#ffffff');floorMat.disableLighting=true;floorMat.backFaceCulling=false;floorMat.specularColor=C('#000000');
 const texFloor=new B.DynamicTexture('original gray brick surface',{width:256,height:256},scene,true),fc=texFloor.getContext();
 fc.fillStyle='#393936';fc.fillRect(0,0,256,256);
 for(let row=0;row<4;row++)for(let col=-1;col<4;col++){
  const xx=col*86+(row%2)*43,yy=row*64,v=78+((row*17+col*29+1000)%13);
  fc.fillStyle='rgb('+v+','+(v-3)+','+(v-9)+')';fc.fillRect(xx+2,yy+2,82,60);
  fc.strokeStyle='rgba(160,150,130,.16)';fc.strokeRect(xx+3,yy+3,80,58);
 }
 for(let i=0;i<600;i++){const xx=(i*73)%256,yy=(i*149)%256;fc.fillStyle=i%2?'rgba(12,12,12,.10)':'rgba(180,173,155,.08)';fc.fillRect(xx,yy,2,1);}
 texFloor.update();texFloor.wrapU=texFloor.wrapV=B.Texture.WRAP_ADDRESSMODE;floorMat.emissiveTexture=texFloor;floorMat.emissiveColor=C('#b5b3ac');floorMat.diffuseColor=C('#000000');
 const fp=[],fi=[],fu=[],xmin=hx-5.54,xmax=hx+5.54,zmin=105.82,zmax=112.08;
 function clip(poly,axis,val,sign){const out=[];for(let k=0;k<poly.length;k++){
  const a=poly[k],b=poly[(k+1)%poly.length],da=(a[axis]-val)*sign,db=(b[axis]-val)*sign;
  if(da>=0)out.push(a);if((da>=0)!==(db>=0)){const t=da/(da-db);out.push(a.map((v,i)=>v+(b[i]-v)*t));}
 }return out;}
 function tri(a,b,c){let p=[a,b,c];for(const [axis,val,sign] of [[0,xmin,1],[0,xmax,-1],[2,zmin,1],[2,zmax,-1]])p=clip(p,axis,val,sign);if(p.length<3)return;
  const k=fp.length/3;for(const v of p){fp.push(v[0],v[1]+.021,v[2]);fu.push(v[0]/1.30,v[2]/1.06);}for(let i=1;i<p.length-1;i++)fi.push(k,k+i,k+i+1);
 }
 function v(x,z){return [x,height(x,z),z];}
 for(let j=Math.floor((zmin+25)/1.5);j<=Math.floor((zmax+25)/1.5);j++)for(let i=Math.floor(xmin/1.7+62);i<=Math.floor(xmax/1.7+62);i++){
  const x=(i-62)*1.7,z=-25+j*1.5,a=v(x,z),b=v(x+1.7,z),c=v(x,z+1.5),d=v(x+1.7,z+1.5);tri(a,c,b);tri(b,c,d);
 }
 const floorSurface=mesh('hall terrain fitted brick floor',fp,fi,null,fu,floorMat);parts.push(floorSurface);
"""
assert s.count(anchor)==1;s=s.replace(anchor,anchor+extra,1);assert s.replace(anchor+extra,anchor,1)==P
for n,v in [('D',D),('P',P),('F',s)]: (E/(n+'.html')).write_text(v)
(E/'final-build.json').write_text(json.dumps({'D':sha(D),'C':sha(C),'P':sha(P),'F':sha(s),'reversible':True,'scope':'exact accepted silk patch plus four local hall finish meshes; no terrain, collision, coffin or audio changes'},indent=2))
