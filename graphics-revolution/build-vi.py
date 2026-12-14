from pathlib import Path
import sys,hashlib
src=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(src).hexdigest()=='9e9f711413cb82b92ff44829ce87bec50f640b1ac829eb66b9071125c050f0e3'
s=src.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
rep('华夏志怪 · 烛影有灵 · Three.js R180','华夏志怪 · 万物有质 · Three.js R180')
rep('<h1>华夏志怪 · 烛影有灵</h1>','<h1>华夏志怪 · 万物有质</h1>')
rep('GRAPHICS REVOLUTION V<br>烛影 · 漆光 · 月色','GRAPHICS REVOLUTION VI<br>旧木 · 黑漆 · 白纸 · 青砖')
rep('<button id="tone">ACES</button>','<button id="materialVI" aria-pressed="true">VI · 材质 开</button><button id="tone">ACES</button>')
rep('V living candle lighting; IV control retained','VI material study; III/IV/V controls retained')
rep(" let currentScale=1,advanced=true,detail=true,tone='ACES',shadowOn=true,living=true,lightTime=0;", ''' const VI={lacquer:{color:'#303034',rough:.42,normal:.36,coat:.52},wood:{color:'#806044',rough:.89,normal:.78},darkwood:{color:'#49392f',rough:.84,normal:.71},brick:{color:'#93938d',rough:.95,normal:.85},paper:{color:'#e4dfd0',rough:.96,normal:.19},lantern:{color:'#f3efdf',rough:.98,normal:.16}};
 const viCache=new Map();
 function fineMaps(id,base){if(viCache.has(id))return viCache.get(id);const d=texData.get(base.k),N=d.N, rgb=new Uint8Array(d.rgb),normal=new Uint8Array(d.normal),rough=new Uint8Array(N*N*4);const clamp=x=>Math.max(0,Math.min(1,x)),tau=2*Math.PI;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const q=4*(y*N+x),u=x/N,v=y/N,noise=((Math.imul(x+113,374761393)^Math.imul(y+271,668265263))>>>0)/4294967295,grain=.5+.5*Math.sin(tau*(u*27+.13*Math.sin(tau*v*3))),cloud=.5+.5*Math.sin(tau*(u*3+v*2)+.8*Math.sin(tau*v*5)),wear=clamp((cloud-.52)*2.2)*clamp((grain-.58)*2.4);let mul=1,rr=.88,nn=1;
 if(id==='lacquer'){mul=.94+.055*grain+.11*wear;rr=.48+.44*wear+.08*noise;nn=.55;}
 else if(id==='wood'||id==='darkwood'){mul=.86+.15*grain+.08*cloud;rr=.76+.20*wear;nn=1;}
 else if(id==='brick'){mul=.91+.11*cloud+.07*(noise-.5);rr=.83+.14*(1-cloud);nn=1;}
 else {const fiber=.5+.5*Math.sin(tau*(u*71+v*2));mul=.97+.045*(fiber-.5)+.035*(cloud-.5)+.018*(noise-.5);rr=.92+.06*cloud;nn=.20;}
 for(let k=0;k<3;k++){rgb[q+k]=Math.round(255*clamp(rgb[q+k]/255*mul));rough[q+k]=Math.round(255*clamp(rr));if(k<2)normal[q+k]=Math.round(128+(normal[q+k]-128)*nn);}rough[q+3]=255;}
 function tex(a,linear){const t=new T.CanvasTexture(image(a,N));t.colorSpace=linear?T.NoColorSpace:T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Math.min(4,r.capabilities.getMaxAnisotropy());return t;}
 const out={map:tex(rgb,false),normalMap:tex(normal,true),roughnessMap:tex(rough,true)};viCache.set(id,out);return out;}
 let currentScale=1,advanced=true,detail=true,tone='ACES',shadowOn=true,living=true,lightTime=0,materialVI=true;''')
rep('const base=H.materials[id],newMap=advanced&&detail&&base.k?maps(base.k).ivRoughness:null;', '''const base=H.materials[id],fine=advanced&&detail&&materialVI?VI[id]:null,original=base.k?maps(base.k):null,variant=fine?fineMaps(id,base):null,newMap=variant?.roughnessMap??(advanced&&detail&&original?original.ivRoughness:null);if(original){m.map=variant?.map??original.map;m.normalMap=variant?.normalMap??original.normalMap;}m.color.set(fine?.color??base.c);''')
rep('m.roughness=advanced?(IV.materialRoughness[id]??base.r):base.r;m.normalScale.setScalar(detail?(advanced?.68:.55):0);','m.roughness=fine?.rough??(advanced?(IV.materialRoughness[id]??base.r):base.r);m.normalScale.setScalar(detail?(fine?.normal??(advanced?.68:.55)):0);')
rep('m.clearcoat=detail?(base.coat||0):0;','m.clearcoat=detail?(fine?.coat??base.coat??0):0;')
rep('living(on){living=on;candle(lightTime);},stat','living(on){living=on;candle(lightTime);},materialVI(on){materialVI=on;apply();},stat')
rep("version:advanced?(living?'V':'IV'):'III',living:","version:advanced?(detail&&materialVI?'VI':living?'V':'IV'):'III',materialVI:advanced&&detail&&materialVI,materialVariants:advanced&&detail&&materialVI?viCache.size:0,living:")
rep('选择 V/IV/III 对照','选择 VI/V/IV/III 对照')
rep("let living=true;$('#living').onclick=", "let living=true,materialVI=true;$('#materialVI').onclick=()=>{if(!R||measure||!lightIV)return;materialVI=!materialVI;R.materialVI(materialVI);$('#materialVI').textContent='VI · 材质 '+(materialVI?'开':'关');$('#materialVI').setAttribute('aria-pressed',String(materialVI));samples=[];freezeUntil=performance.now()+900;};$('#living').onclick=")
rep("$('#living').disabled=!lightIV;", "$('#living').disabled=!lightIV;$('#materialVI').disabled=!lightIV;")
Path(sys.argv[2]).write_bytes(s.encode())
