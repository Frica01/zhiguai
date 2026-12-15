from pathlib import Path
from playwright.sync_api import sync_playwright
import json, wave, array, math, hashlib, sys
root=Path('_site/preview/return-xii/index.html').resolve();out=Path('preview-evidence');old=Path('_previous_audio')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(root)=='0e6a7e7fba0c38f483a39a08f3a60087603bb91e4a5260677676235231e5aae9'
r=json.loads((old/'XII-audio.json').read_text())
assert r['candidate_sha256']==sha(root)
assert [k for k,v in r['checks'].items() if not v]==['stereo']
for name in ('mountain','hall','spatial-left','spatial-right','resumed'):
 assert sha(old/(name+'.wav'))==r[name]['sha256']
import shutil
for p in old.glob('*.wav'):shutil.copy2(p,out/p.name)
(out/'previous-XII-audio.json').write_text(json.dumps(r,indent=2))
errors=[]; external=[]; stereo={}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport={'width':844,'height':390});p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda x:external.append(x.url) if x.url.startswith(('http:','https:')) else None)
 p.goto(root.as_uri()+'?genesisTest',wait_until='domcontentloaded',timeout=60000);p.wait_for_function('window.startupMs>0 && !!window.hallEvidence',timeout=120000)
 p.locator('#audioToggle').evaluate('(e)=>e.click()');p.wait_for_function("document.querySelector('#audioToggle').getAttribute('aria-pressed')==='true'")
 rate=p.evaluate('hallEvidence.xiiTap()')
 # Same source at (0,2,-3.15), listener 1.5m away horizontally. Pause score only for isolation.
 # Existing source, listener and HRTF are unmodified; opposite yaw changes source from one ear to the other.
 def capture(name,yaw):
  v=p.evaluate('''async yaw=>{const old=HTMLMediaElement.prototype.play;const score=[...document.querySelectorAll('audio')];score.forEach(a=>a.pause());const end=performance.now()+1700;while(performance.now()<end){hallEvidence.xiiMix([0,2,-4.65],yaw);await new Promise(r=>setTimeout(r,25));}window.xiiPCM=[];const until=performance.now()+3200;let v;while(performance.now()<until){v=hallEvidence.xiiMix([0,2,-4.65],yaw);await new Promise(r=>setTimeout(r,25));}return v;}''',yaw)
  samples=array.array('h',p.evaluate('window.xiiPCM.splice(0).flat()'))
  assert len(samples)>rate*4
  f=out/(name+'.wav')
  with wave.open(str(f),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes(samples.tobytes())
  L=samples[::2];R=samples[1::2];rms=lambda a:math.sqrt(sum(x*x for x in a)/len(a))/32768
  l,rr=rms(L),rms(R);side=math.sqrt(sum((x-y)**2 for x,y in zip(L,R))/len(L))/32768
  v.update(left_rms=l,right_rms=rr,side_rms=side,balance_db=20*math.log10(max(l,1e-12)/max(rr,1e-12)),frames=len(L),sha256=sha(f),peak=max(abs(i) for i in samples)/32768);stereo[name]=v;print(name,v,flush=True)
 capture('stereo-positive',math.pi/2);capture('stereo-negative',-math.pi/2)
 b.close()
a,b=stereo.values()
# Preserve original minimum absolute separation, require reversal and substantial non-common signal.
ok=all(abs(v['left_rms']-v['right_rms'])>.0001 and v['side_rms']>.001 and v['peak']<.99 for v in stereo.values()) and a['balance_db']*b['balance_db']<0 and not errors and not external
r['checks']['stereo']=ok;r['stereo_supplement']=stereo;r['previous_evidence_artifact']=16859326417;r['pass']=all(r['checks'].values())
(out/'XII-audio.json').write_text(json.dumps(r,indent=2));print(json.dumps(r['checks']));assert r['pass']
