import pathlib,json,hashlib,base64,re
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
N=pathlib.Path('_base/N.html').read_text();s=N
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(N)=='7ccbf8eb61791df35f303fd2f516a53f1111a8a82c9f97ea6d0c8de25eb67b3e'
im=re.search(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)',scene,false,true,B.Texture.TRILINEAR_SAMPLINGMODE",N)
assert im and hashlib.sha256(base64.b64decode(im.group(1))).hexdigest()=='341197f12be5f5b9c193b135823225a3235513302133ab41d240068e090234b0'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a[:100]
 s=s.replace(a,b,1);patches.append((a,b))
a=s.index('// An old kerosene lamp with opaque base');b=s.index('// A real octagonal',a)
old=s[a:b]
new="""// Two matching old kerosene lamps, symmetrically paired with the two candles.
 const glass=mat('kerosene glass chimney','#9d9381');glass.alpha=.28;glass.emissiveColor=C('#352c1b');glass.specularColor=C('#746753');glass.backFaceCulling=false;
 const lampPositions=[];
 for(const side of [-1,1]){
  const lx=sx0+side*.46,lz=sz0-.27;
  ap('kerosene lamp reservoir',[lx,top,lz],[lx,top+.10,lz],.09,.105,bronze);
  ap('kerosene lamp shoulder',[lx,top+.10,lz],[lx,top+.16,lz],.105,.047,bronze);
  ap('kerosene glass lower',[lx,top+.16,lz],[lx,top+.28,lz],.048,.067,glass);
  ap('kerosene glass upper',[lx,top+.28,lz],[lx,top+.46,lz],.067,.043,glass);
  const lf=keep(ell('kerosene small flame',lx,top+.23,lz,.032,.084,.032,flameMat,8));flames.push(lf);
  lampPositions.push({side,center:[lx,top,lz],candle:[lx,top,sz0+.20]});
 }
 """
patch(old,new)
patch("smoke:smokeInspect(),flames:", "smoke:smokeInspect(),oilLamps:lampPositions.map(q=>({...q,center:q.center.slice(),candle:q.candle.slice()})),flames:")
# Append a restrained one-shot chapter ending, only after the original three clues are read.
patch("register:{speaker:'旁白',text:'此处于他，竟有几分说不出的熟悉。',duration:3.8}","""register:{speaker:'旁白',text:'此处于他，竟有几分说不出的熟悉。',duration:3.8},
  ending:{speaker:'小僵尸',text:'今夜……就在这里歇一歇吧。',duration:4.0},
  chapter:{speaker:'第一章',text:'夜有归处',duration:3.2}""")
patch("let active=null,remaining=0,gap=0;", "let active=null,remaining=0,gap=0,chapterComplete=false;")
patch("if(h.registerRead&&inHall&&!h.target)add('register');", """if(h.registerRead&&inHall&&!h.target)add('register');
  if(h.registerRead&&seen.has('register')&&z>=101.2&&z<105.82&&Math.abs(x-hx)<2.6)add('ending');""")
patch("if(remaining===0){if(tender[active])gap=.65;active=null;}", "if(remaining===0){if(active==='ending')add('chapter');if(active==='chapter')chapterComplete=true;if(tender[active])gap=.65;active=null;}")
patch("queue.length=0;active=null;remaining=0;gap=0;el.hidden=true;", "queue.length=0;active=null;remaining=0;gap=0;chapterComplete=false;el.hidden=true;")
patch("speaker:active&&tender[active]?tender[active].speaker:null,gap};", "speaker:active&&tender[active]?tender[active].speaker:null,gap,chapterComplete};")
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1,b[:100];rev=rev.replace(b,a,1)
assert rev==N
(E/'N.html').write_text(N);(E/'M.html').write_text(s)
(E/'pair-build.json').write_text(json.dumps({'N':sha(N),'M':sha(s),'reversible':True,'portrait_sha256':'341197f12be5f5b9c193b135823225a3235513302133ab41d240068e090234b0','scope':'two symmetrical oil lamps, and optional one-shot chapter ending after register and departure; no new map, clues or collision'},indent=2))
