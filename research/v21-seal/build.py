import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
F=pathlib.Path('_base/F.html').read_text();s=F
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
assert sha(F)=='b67fc0799db572c3ed60c6c2770b8a46cbcc52f74a9900c4f9b5fbd6f36b465f'
patches=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);patches.append((a,b))
patch('const sensor={x:ax,z:az-1.25};let observed=false;',"""// V0.21: a paper seal actually attached to the closed coffin lid; original fictional text.
 const sealY=cy+.638,sealZ=cz-.60,sealW=.22,sealD=.43;
 const sealTex=new B.DynamicTexture('coffin seal paper',{width:128,height:256},scene,false),sg=sealTex.getContext();
 sg.fillStyle='#ac9259';sg.fillRect(0,0,128,256);sg.strokeStyle='#785738';sg.lineWidth=3;sg.strokeRect(7,7,114,242);
 sg.fillStyle='#854134';sg.font='bold 56px serif';sg.textAlign='center';sg.textBaseline='middle';
 ['封','存'].forEach((ch,i)=>sg.fillText(ch,64,75+i*102));sealTex.update();
 const sealMat=mat('old coffin seal','#ffffff');sealMat.diffuseTexture=sealTex;sealMat.emissiveColor=C('#645238');sealMat.backFaceCulling=false;
 const seal=mesh('coffin paper seal',[cx-sealW/2,sealY,sealZ-sealD/2,cx+sealW/2,sealY,sealZ-sealD/2,cx+sealW/2,sealY,sealZ+sealD/2,cx-sealW/2,sealY,sealZ+sealD/2],[0,2,1,0,3,2],null,[0,1,1,1,1,0,0,0],sealMat);parts.push(seal);
 const sensor={x:ax,z:az-1.25},sealSensor={x:cx,z:cz-1.58};let observed=false,sealObserved=false,linked=false,focus=null;
 function target(){const a=Math.hypot(x-sensor.x,z-sensor.z),b=Math.hypot(x-sealSensor.x,z-sealSensor.z);return a<1.55&&a<=b?'tablet':b<1.15?'seal':null;}
 const button=document.getElementById('hall-inspect'),clue=document.getElementById('hall-clue');""")
patch('observed,materials:',"observed,sealObserved,linked,focus,target:target(),seal:{center:[cx,sealY,sealZ],width:sealW,depth:sealD,sensor:[sealSensor.x,sealSensor.z],lidY:cy+.63,ready:sealTex.isReady()},materials:")
patch("function interact(){if(!running||paused||Math.hypot(x-sensor.x,z-sensor.z)>=1.55)return;observed=true;document.getElementById('hall-clue').textContent='无名牌位……为何连姓名也没有？';}","""function interact(){if(!running||paused)return;const t=target();if(!t)return;
 if(t==='tablet')observed=true;else sealObserved=true;
 linked=observed&&sealObserved;focus=t;
 clue.textContent=linked?'无名之位，封存之棺……我为何觉得如此熟悉？':t==='tablet'?'无名牌位……为何连姓名也没有？':'棺盖封着黄纸，似乎已很久无人动过。';
 }""")
patch("function sync(){const near=running&&!paused&&Math.hypot(x-sensor.x,z-sensor.z)<1.55;document.getElementById('hall-inspect').hidden=!near;document.getElementById('hall-clue').hidden=!(near&&observed);}","""function sync(){const t=target(),near=running&&!paused&&!!t;button.hidden=!near;button.textContent=t==='seal'?'查看封条':'查看牌位';clue.hidden=!(near&&t===focus&&(t==='tablet'?observed:sealObserved));}""")
patch("function reset(){observed=false;document.getElementById('hall-clue').textContent='';sync();}","function reset(){observed=sealObserved=linked=false;focus=null;clue.textContent='';sync();}")
patch('V0.20 · 灯影纸魂 · 义庄探秘','V0.21 · 棺中旧事')
rev=s
for a,b in reversed(patches):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==F
(E/'S.html').write_text(s);(E/'seal-build.json').write_text(json.dumps({'F':sha(F),'S':sha(s),'reversible':True,'scope':'one two-triangle paper seal, independent tablet and seal observations, no coffin opening or forced quest'},indent=2))
