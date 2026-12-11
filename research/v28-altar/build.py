import pathlib,hashlib,json,base64,urllib.request,io
from PIL import Image
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
H=pathlib.Path('_base/H.html').read_text();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(H.encode())=='033f256bbddfd47ed7632434c090bb85ffe6700275cad37a8f5bc546d0646f58'
url='https://upload.wikimedia.org/wikipedia/commons/b/b0/Taoist_Triad.jpg'
req=urllib.request.Request(url,headers={'User-Agent':'ZhiguaiArtResearch/1.0 (Frica01/zhiguai; historical art attribution)'})
with urllib.request.urlopen(req,timeout=40) as r:
 data=r.read(1000000)
im=Image.open(io.BytesIO(data));assert im.format=='JPEG' and im.size==(358,512);im.verify()
(E/'sanqing-original.jpg').write_bytes(data)
receipt={'title':'The Taoist Triad','published':1922,'author':'unknown Chinese artist, per source','source':'E. T. C. Werner, Myths & Legends of China, p.124','url':url,'source_page':'https://commons.wikimedia.org/wiki/File:Taoist_Triad.jpg','license':'Public domain (PD-anon-expired, PD Gutenberg, per Commons); original image bytes retained','sha256':sha(data),'size':[358,512],'derivative':'unmodified JPEG embedded as texture'}
(E/'sanqing-source.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
s=H
anchor=" // V0.21: a paper seal actually attached to the closed coffin lid; original fictional text."
art=r"""
 // Original fictional mortuary shrine; actual historic Sanqing illustration, not generated.
 const shrineParts=[],sx0=hx,sz0=111.27,sy0=height(sx0,sz0),top=sy0+1.02,wallZ=112.065;
 const redWood=mat('altar aged oxblood lacquer','#55302c');redWood.diffuseTexture=wood.diffuseTexture;redWood.emissiveColor=C('#291514');
 const darkWood=mat('altar black lacquer trim','#252126');darkWood.emissiveColor=C('#161215');
 const bronze=mat('altar old bronze','#8c7953');bronze.emissiveColor=C('#3a2e1b');
 const ash=mat('altar incense ash','#91887f');ash.emissiveColor=C('#47443e');
 const wick=mat('altar charred wick','#221b18');wick.emissiveColor=C('#17100c');
 const wax=mat('altar red candle wax','#92292a');wax.emissiveColor=C('#5a1719');
 const flameMat=glow('altar ember flame','#f7ab50');
 function keep(q){parts.push(q);shrineParts.push(q);return q;}
 function ab(n,x,y,z,w,h,d,m,solid=false){const q=block(n,x,y,z,w,h,d,m,solid);shrineParts.push(q);return q;}
 function ap(n,a,b,r0,r1,m,seg=12){return keep(pole(n,V(...a),V(...b),r0,r1,m,seg));}
 function ring(n,x,y,z,r,t,m){const q=B.MeshBuilder.CreateTorus(n,{diameter:2*r,thickness:t,tessellation:20},scene);q.position.set(x,y,z);q.material=m;return keep(q);}
 // Square eight-immortals table, not a second memorial table. Legs meet real terrain.
 ab('eight immortals table top',sx0,top-.07,sz0,1.30,.14,1.02,darkWood,true);
 for(const dx of [-.54,.54])for(const dz of [-.40,.40]){
  const xx=sx0+dx,zz=sz0+dz,ground=height(xx,zz);
  ab('altar square leg',xx,(ground+top-.14)/2,zz,.14,top-.14-ground,.14,redWood);
  ab('altar foot shoe',xx,ground+.045,zz,.18,.09,.18,darkWood);
 }
 for(const zoff of [-.43,.43]){ab('altar red apron',sx0,top-.25,sz0+zoff,1.14,.22,.10,redWood);ab('altar lower molding',sx0,top-.38,sz0+zoff,1.15,.05,.105,darkWood);}
 for(const side of [-1,1])ab('altar side apron',sx0+side*.55,top-.25,sz0,.09,.22,.80,redWood);
 // Actual unmodified historical image in a dark wood frame, behind the altar.
 const pictY=hy+2.10,pictW=1.08,pictH=pictW*512/358;
 ab('sanqing painted scroll backing',sx0,pictY,wallZ-.045,pictW+.14,pictH+.15,.075,darkWood);
 let portraitReady=false,portraitError=null;
 const portrait=new B.Texture('data:image/jpeg;base64,__IMAGE__',scene,false,false,B.Texture.TRILINEAR_SAMPLINGMODE,()=>{portraitReady=true;},(message,error)=>{portraitError=String(message||error);});
 const pm=mat('historical Sanqing picture','#ffffff');pm.disableLighting=true;pm.diffuseColor=C('#000000');pm.emissiveColor=C('#000000');pm.emissiveTexture=portrait;pm.backFaceCulling=false;
 const picture=B.MeshBuilder.CreatePlane('real Sanqing historical image',{width:pictW,height:pictH},scene);picture.position.set(sx0,pictY,wallZ-.092);picture.material=pm;keep(picture);
 for(const sign of [-1,1]){ab('sanqing frame horizontal',sx0,pictY+sign*(pictH/2+.035),wallZ-.10,pictW+.14,.07,.055,redWood);ab('sanqing frame vertical',sx0+sign*(pictW/2+.035),pictY,wallZ-.10,.07,pictH,.055,redWood);}
 // Hollow incense burner with continuous inner rim, ash surface and five used incense stubs.
 const iz=sz0-.20,ir=.16,ip=[],ii=[],N=24,rings=[[top+.025,.105],[top+.085,.145],[top+.20,.19],[top+.225,.185],[top+.225,.15],[top+.10,.13]];
 for(const [yy,r] of rings)for(let k=0;k<N;k++){const a=k/N*Math.PI*2;ip.push(sx0+r*Math.cos(a),yy,iz+r*Math.sin(a));}
 for(let j=0;j<rings.length-1;j++)for(let k=0;k<N;k++){const a=j*N+k,b=j*N+(k+1)%N;ii.push(a,b,b+N,a,b+N,a+N);}
 const pot=keep(mesh('bronze incense bowl hollow',ip,ii,null,null,bronze));pot.material.backFaceCulling=false;
 for(let k=0;k<3;k++){const a=k*Math.PI*2/3;ap('incense burner foot',[sx0+.10*Math.cos(a),top,iz+.10*Math.sin(a)],[sx0+.12*Math.cos(a),top+.055,iz+.12*Math.sin(a)],.035,.045,bronze,8);}
 ap('incense ash bed',[sx0,top+.145,iz],[sx0,top+.158,iz],.142,.142,ash,24);
 const sticks=[];for(let k=0;k<5;k++){const xx=sx0+(k-2)*.041,zz=iz+.032*Math.sin(k*2.2),len=k===2?.22:.055+.019*(k%3);ap('old incense stick',[xx,top+.157,zz],[xx+.009*(k%2),top+.157+len,zz],.006,.006,redWood,6);ap('incense ash tip',[xx+.009*(k%2),top+.157+len,zz],[xx+.009*(k%2),top+.164+len,zz],.006,.004,k===2?flameMat:ash,6);sticks.push([xx,top+.157+len,zz]);}
 const flames=[];
 for(const side of [-1,1]){const xx=sx0+side*.46,zz=sz0+.20;ap('bronze candlestick foot',[xx,top,zz],[xx,top+.045,zz],.105,.085,bronze);ap('bronze candlestick stem',[xx,top+.045,zz],[xx,top+.16,zz],.025,.032,bronze);ap('bronze candlestick cup',[xx,top+.16,zz],[xx,top+.185,zz],.068,.065,bronze);
  ap('red wax candle',[xx,top+.185,zz],[xx,top+.43,zz],.037,.035,wax);ap('candle charred wick',[xx,top+.43,zz],[xx,top+.46,zz],.006,.003,wick,6);
  const q=keep(ell('altar candle flame',xx,top+.485,zz,.043,.105,.043,flameMat,8));flames.push(q);
 }
 // An old kerosene lamp with opaque base and lightly translucent glass chimney.
 const lx=sx0+.28,lz=sz0-.27;
 ap('kerosene lamp reservoir',[lx,top,lz],[lx,top+.10,lz],.09,.105,bronze);ap('kerosene lamp shoulder',[lx,top+.10,lz],[lx,top+.16,lz],.105,.047,bronze);
 const glass=mat('kerosene glass chimney','#9d9381');glass.alpha=.28;glass.emissiveColor=C('#352c1b');glass.specularColor=C('#746753');glass.backFaceCulling=false;
 ap('kerosene glass lower',[lx,top+.16,lz],[lx,top+.28,lz],.048,.067,glass);ap('kerosene glass upper',[lx,top+.28,lz],[lx,top+.46,lz],.067,.043,glass);
 const lf=keep(ell('kerosene small flame',lx,top+.23,lz,.032,.084,.032,flameMat,8));flames.push(lf);
 // A real octagonal board with hand-drawn trigram face, and a three-dimensional peachwood sword.
 const bx0=hx-2.55,by0=hy+2.08,bz0=wallZ-.10;
 const bag=keep(B.MeshBuilder.CreateCylinder('wooden octagonal bagua',{height:.075,diameter:.64,tessellation:8},scene));bag.position.set(bx0,by0,bz0+.05);bag.rotation.x=Math.PI/2;bag.material=redWood;
 const bt=new B.DynamicTexture('original bagua graphic',{width:256,height:256},scene,true),baguaCtx=bt.getContext();baguaCtx.fillStyle='#a98b54';baguaCtx.fillRect(0,0,256,256);baguaCtx.fillStyle='#201d18';baguaCtx.beginPath();baguaCtx.arc(128,128,35,0,Math.PI*2);baguaCtx.fill();baguaCtx.fillStyle='#dfcf9c';baguaCtx.beginPath();baguaCtx.arc(128,128,35,-Math.PI/2,Math.PI/2);baguaCtx.fill();baguaCtx.beginPath();baguaCtx.arc(128,110,17.5,0,Math.PI*2);baguaCtx.fill();baguaCtx.fillStyle='#201d18';baguaCtx.beginPath();baguaCtx.arc(128,146,17.5,0,Math.PI*2);baguaCtx.fill();baguaCtx.fillStyle='#dfcf9c';baguaCtx.beginPath();baguaCtx.arc(128,146,4,0,Math.PI*2);baguaCtx.fill();baguaCtx.fillStyle='#201d18';baguaCtx.beginPath();baguaCtx.arc(128,110,4,0,Math.PI*2);baguaCtx.fill();
 for(let i=0;i<8;i++){baguaCtx.save();baguaCtx.translate(128,128);baguaCtx.rotate(i*Math.PI/4);for(let j=0;j<3;j++){baguaCtx.fillStyle='#2d261d';let yy=-102+j*12;if((i>>j)&1)baguaCtx.fillRect(-26,yy,52,7);else{baguaCtx.fillRect(-26,yy,21,7);baguaCtx.fillRect(5,yy,21,7);}}baguaCtx.restore();}bt.update();
 const bm=mat('bagua face material','#ffffff');bm.disableLighting=true;bm.emissiveTexture=bt;bm.emissiveColor=C('#000000');bm.diffuseColor=C('#000000');bm.backFaceCulling=false;
 const pp=[],ix=[],uv=[];for(let i=0;i<8;i++){const a=Math.PI/8+i*Math.PI/4;pp.push(bx0+.288*Math.cos(a),by0+.288*Math.sin(a),bz0);uv.push(.5+.46*Math.cos(a),.5+.46*Math.sin(a));}for(let i=1;i<7;i++)ix.push(0,i,i+1);keep(mesh('bagua octagonal inscribed face',pp,ix,null,uv,bm));
 const swordX=hx+2.65,swordY=hy+2.08,swordZ=wallZ-.12;
 const blade=mat('peachwood aged sword','#9b6341');blade.diffuseTexture=wood.diffuseTexture;blade.emissiveColor=C('#5b3424');blade.backFaceCulling=false;
 const sp=[],si=[],outline=[[-.055,-.30],[.055,-.30],[.043,.42],[0,.56],[-.043,.42]];for(const zz of [-.018,.018])for(const [xx,yy] of outline)sp.push(swordX+xx,swordY+yy,swordZ+zz);
 for(let i=1;i<4;i++)si.push(0,i,i+1,5,5+i+1,5+i);for(let i=0;i<5;i++){let j=(i+1)%5;si.push(i,j,j+5,i,j+5,i+5);}keep(mesh('peachwood sword solid blade',sp,si,null,null,blade));
 ab('peachwood sword crossguard',swordX,swordY-.32,swordZ,.26,.055,.075,redWood);ab('peachwood sword handle',swordX,swordY-.44,swordZ,.075,.20,.07,darkWood);ab('peachwood sword pommel',swordX,swordY-.56,swordZ,.105,.055,.08,redWood);
 // One local light, scoped strictly to altar objects. Do not brighten the entire hall.
 const light=new B.PointLight('altar local warm lamp',V(sx0,top+.48,sz0-.12),scene);light.diffuse=C('#ffae60');light.specular=C('#bd8855');light.range=2.1;light.includedOnlyMeshes=shrineParts.filter(q=>q!==picture);light.intensity=.65;
 function altarTick(t){for(let i=0;i<flames.length;i++){const q=flames[i];q.scaling.y=1+.11*Math.sin(t*8+i*2)+.06*Math.sin(t*15+i);q.rotation.z=.08*Math.sin(t*5+i);}light.intensity=.65+.07*Math.sin(t*6);}
 function altarInspect(){return {image:{ready:portraitReady&&portrait.isReady(),error:portraitError,sha256:'__SHA__',credit:'The Taoist Triad, 1922, unknown artist; Wikimedia Commons / public domain'},table:{center:[sx0,top,sz0],width:1.30,depth:1.02},incense:{ashY:top+.158,sticks},flames:flames.map(q=>({y:q.position.y,scale:q.scaling.y,rotation:q.rotation.z})),light:light.intensity,meshes:shrineParts.length,triangles:shrineParts.reduce((n,q)=>n+q.getTotalIndices()/3,0),bounds:shrineParts.map(q=>{q.computeWorldMatrix(true);const b=q.getBoundingInfo().boundingBox;return {name:q.name,min:b.minimumWorld.asArray(),max:b.maximumWorld.asArray()};})};}
"""
art=art.replace('__IMAGE__',base64.b64encode(data).decode()).replace('__SHA__',sha(data))
assert s.count(anchor)==1;s=s.replace(anchor,art+anchor,1)
a='function step(dt){\n  const dist=Math.hypot(x-open.x,z-open.z);';b='function step(dt){\n  altarTick(elapsed);\n  const dist=Math.hypot(x-open.x,z-open.z);'
assert s.count(a)==1;s=s.replace(a,b,1)
c='return {extra:hallExtra(),center:[hx,hy,hz]';d='return {altar:altarInspect(),extra:hallExtra(),center:[hx,hy,hz]'
assert s.count(c)==1;s=s.replace(c,d,1)
assert s.replace(d,c,1).replace(b,a,1).replace(art+anchor,anchor,1)==H
(E/'H.html').write_text(H);(E/'A.html').write_text(s)
(E/'altar-build.json').write_text(json.dumps({'H':sha(H.encode()),'A':sha(s.encode()),'source':receipt,'reversible':True},indent=2))
