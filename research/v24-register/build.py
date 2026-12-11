import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_base/R.html').read_text();s=R
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(R)=='75adcca0baa34216df1c8a354304befa94530b0458c9d34a1595acb3dc283ef4'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch(' const sensor={x:ax,z:az-1.25},sealSensor=',""" // V0.24: one original worn register resting on the existing table.
 const bx=ax+.38,bz=az-.10,by=ay+1.020;
 const bookMat=mat('register worn binding','#44362b');bookMat.emissiveColor=C('#382e25');
 const book=block('hall register binding',bx,by+.016,bz,.30,.032,.40,bookMat);
 const bookTex=new B.DynamicTexture('hall torn register paper',{width:256,height:320},scene,true),bc=bookTex.getContext();
 bc.fillStyle='#c2ad78';bc.fillRect(0,0,256,320);bc.strokeStyle='#76664b';bc.lineWidth=3;bc.strokeRect(9,9,238,302);
 for(let i=0;i<5;i++){bc.strokeStyle='rgba(91,72,48,.24)';bc.beginPath();bc.moveTo(18,66+i*48);bc.lineTo(238,66+i*48);bc.stroke();}
 bc.fillStyle='#5b4331';bc.font='bold 45px serif';bc.textAlign='center';bc.textBaseline='middle';
 bc.fillText('殘簿',128,42);bc.font='bold 40px serif';bc.fillText('無名客',128,116);bc.fillText('夜半入莊',128,178);
 bc.fillStyle='#9a845d';bc.beginPath();bc.moveTo(256,260);bc.lineTo(222,280);bc.lineTo(235,320);bc.lineTo(256,320);bc.closePath();bc.fill();bookTex.update();
 const pageMat=mat('register page material','#ffffff');pageMat.diffuseTexture=bookTex;pageMat.emissiveTexture=bookTex;pageMat.emissiveColor=C('#81755d');pageMat.disableLighting=true;pageMat.backFaceCulling=false;
 const page=mesh('hall register page',[bx-.14,by+.035,bz-.19,bx+.14,by+.035,bz-.19,bx+.14,by+.035,bz+.19,bx-.14,by+.035,bz+.19],[0,2,1,0,3,2],null,[0,0,1,0,1,1,0,1],pageMat);parts.push(page);
 let registerRead=false;
 const sensor={x:ax,z:az-1.25},sealSensor=""")
patch('observed,sealObserved,linked,focus,target:target(),seal:', 'observed,sealObserved,linked,focus,target:target(),registerRead,register:{center:[bx,by+.035,bz],tableTop:by,ready:bookTex.isReady()},seal:')
patch("if(t==='tablet')observed=true;else sealObserved=true;", """if(t==='tablet'&&linked&&observed){registerRead=true;focus='tablet';clue.textContent='残簿记着：无名客，夜半入庄。难道……记的是我？';return;}
 if(t==='tablet')observed=true;else sealObserved=true;""")
patch("button.textContent=t==='seal'?'查看封条':'查看牌位';", "button.textContent=t==='seal'?'查看封条':linked?(registerRead?'再看残簿':'翻看残簿'):'查看牌位';")
patch("observed=sealObserved=linked=false;focus=null;", "observed=sealObserved=linked=registerRead=false;focus=null;")
patch('V0.23 · 红绸引魂','V0.24 · 残簿无名')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==R
(E/'S.html').write_text(s)
(E/'register-build.json').write_text(json.dumps({'R':sha(R),'S':sha(s),'reversible':True,'scope':'one small closed register on existing offering table, optional clue unlocked by both original observations, no new map or obstacles'},indent=2))
