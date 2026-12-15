from pathlib import Path
from playwright.sync_api import sync_playwright
import json, wave, array, math, hashlib, time, sys
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).parent/'_site/preview/return-xii/index.html'
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent/'preview-evidence';out.mkdir(parents=True,exist_ok=True)
report={}; errors=[]; external=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None,headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport={'width':844,'height':390});p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
 p.goto(root.as_uri()+'?genesisTest',wait_until='domcontentloaded',timeout=60000);p.wait_for_function('window.startupMs>0 && !!window.hallEvidence',timeout=120000)
 print('boot',flush=True)
 p.locator('#audioToggle').evaluate('(e)=>e.click()');p.wait_for_function("document.querySelector('#audioToggle').getAttribute('aria-pressed')==='true'",timeout=15000)
 rate=p.evaluate('hallEvidence.xiiTap()');print('rate',rate,flush=True)
 def mix(z,yaw=0,seconds=3):
  return p.evaluate('''async ({z,yaw,seconds})=>{const end=performance.now()+seconds*1000;let v;while(performance.now()<end){v=hallEvidence.xiiMix([0,1.7,z],yaw);await new Promise(r=>setTimeout(r,50));}return v;}''',dict(z=z,yaw=yaw,seconds=seconds))
 def capture(name,z,yaw=0,seconds=4):
  mix(z,yaw,2.3);p.evaluate('window.xiiPCM=[]');v=mix(z,yaw,seconds)
  samples=p.evaluate('window.xiiPCM.splice(0).flat()'); assert len(samples)>rate*2, (name,len(samples))
  a=array.array('h',samples); data=a.tobytes(); f=out/(name+'.wav')
  with wave.open(str(f),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes(data)
  rms=lambda seq:math.sqrt(sum(x*x for x in seq)/len(seq))/32768
  v.update(frames=len(a)//2,duration=len(a)/2/rate,rms=rms(a),left_rms=rms(a[::2]),right_rms=rms(a[1::2]),peak=max(abs(i) for i in a)/32768,sha256=hashlib.sha256(f.read_bytes()).hexdigest());report[name]=v;print(name,v,flush=True);return v
 outside=capture('mountain',-39);inside=capture('hall',2);left=capture('spatial-left',-3.15,math.pi/2,2);right=capture('spatial-right',-3.15,-math.pi/2,2)
 p.locator('#audioToggle').evaluate('(e)=>e.click()');p.wait_for_function("document.querySelector('#audioToggle').getAttribute('aria-pressed')==='false'")
 p.evaluate('window.xiiPCM=[]');p.wait_for_timeout(1100);report['mute']={'state':p.evaluate('hallEvidence.xiiMix([0,1.7,2])'),'pcm_blocks':p.evaluate('window.xiiPCM.length'),'music':p.evaluate('hallEvidence.report().rebirth.music')};print('mute',report['mute'],flush=True)
 p.locator('#audioToggle').evaluate('(e)=>e.click()');p.wait_for_function("document.querySelector('#audioToggle').getAttribute('aria-pressed')==='true'")
 p.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))");p.wait_for_timeout(1000)
 report['hidden']={'state':p.evaluate('hallEvidence.xiiMix([0,1.7,2])'),'music':p.evaluate('hallEvidence.report().rebirth.music')}
 p.evaluate("delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))");p.wait_for_timeout(1000)
 report['resumed']=capture('resumed',2,0,2); report['errors']=errors;report['external']=external
 report['checks']={'outdoor_rustle':outside['rustleGain']>inside['rustleGain']+.05,'music_crossfade':outside['musicGain']>inside['musicGain']+.05,'indoor_mix':inside['interiorGain']>outside['interiorGain']+.03,'nonzero_pcm':all(v['rms']>.0005 and v['peak']<.99 for v in [outside,inside,left,right,report['resumed']]),'stereo':abs(left['left_rms']-left['right_rms'])>0.0001 and abs(right['left_rms']-right['right_rms'])>0.0001,'mute':report['mute']['state']['state']=='suspended' and report['mute']['pcm_blocks']==0 and report['mute']['music']['paused'],'background':report['hidden']['state']['state']=='suspended' and report['hidden']['music']['paused'],'resume':report['resumed']['state']=='running','no_errors':not errors,'offline':not external}
 report['pass']=all(report['checks'].values());report['background_method']='synthetic visibilitychange with document.hidden override; not physical OS background test';report['candidate_sha256']=hashlib.sha256(root.read_bytes()).hexdigest();(out/'XII-audio.json').write_text(json.dumps(report,indent=2));print(json.dumps(report['checks']),flush=True);b.close()
 assert report['pass'],report['checks']
