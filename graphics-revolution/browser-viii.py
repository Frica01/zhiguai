from pathlib import Path
import json,os,threading,http.server,functools,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=Path('graphics-viii-evidence');server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(E.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
errors=[];external=[];report={}
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME_PATH'],args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 ctx=b.new_context(viewport={'width':960,'height':540},device_scale_factor=1)
 p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith(base) else None)
 p.goto(base+'VIII.html');p.wait_for_function("window.hallEvidence?.report()?.engine === 'Three.js R180' && !document.querySelector('#quick').hidden",timeout=90000)
 assert p.locator('#panel').is_hidden() and p.locator('#stats').is_hidden()
 r=p.evaluate('hallEvidence.report()');assert r['sceneTriangles']==29488 and r['audio']['state']=='uninitialized'
 def phase(t):return p.evaluate('(t)=>hallEvidence.phase(t)',t)
 def capture(name,t):
  # Lock RAF to a deterministic time using reduced-motion for baseline comparisons;
  # dynamic screenshots use explicit phase immediately before screenshot.
  phase(t);p.screenshot(path=str(E/(name+'.png')))
 p.evaluate('hallEvidence.view(3)');p.locator('#motionToggle').click();a=phase(0);capture('altar-A',0)
 p.locator('#motionToggle').click();frames=[phase(t)['immersion'] for t in (0,.3,.7,1.2,2)]
 assert all(f['enabled'] and f['smoke']==12 and len(f['angles'])==8 and len(f['smokePositions'])==36 for f in frames)
 assert max(abs(x) for f in frames for x in f['angles'])<=.0251 and frames[0]['smokePositions']!=frames[-1]['smokePositions']
 capture('altar-B',1.2);p.locator('#motionToggle').click();a2=phase(0);capture('altar-A2',0)
 assert a['immersion']==a2['immersion'] and not a2['immersion']['enabled']
 p.locator('#motionToggle').click();p.evaluate('hallEvidence.view(0)');capture('lanterns-B',2)
 p.emulate_media(reduced_motion='reduce');red=phase(2)['immersion'];assert not red['enabled'] and red['smoke']==0 and all(x==0 for x in red['angles'])
 p.emulate_media(reduced_motion='no-preference')
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='running'");p.evaluate('hallEvidence.view(1)')
 sound=p.evaluate('hallEvidence.report().audio');assert sound['sources']==2 and not sound['error'] and sound['listener'] is not None
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='suspended'")
 p.locator('#panelToggle').click();assert p.locator('#panel').is_visible();p.locator('#panelToggle').click();assert p.locator('#panel').is_hidden()
 p.set_viewport_size({'width':844,'height':390});p.locator('[data-quick-view="3"]').click();p.wait_for_timeout(300);capture('mobile-altar',1.2)
 mobile=p.evaluate('hallEvidence.report()');assert mobile['viewport']==[844,390] and mobile['sceneTriangles']==29488
 assert p.locator('#panel').is_hidden() and p.locator('#quick').is_visible()
 assert not errors and not external,(errors,external)
 report={'baseline':r,'frames':frames,'reduced_motion':red,'audio_on':sound,'audio_off':p.evaluate('hallEvidence.report().audio'),'mobile':mobile,'errors':errors,'external':external,'pass':True,'note':'software WebGL; visual inspection separately; no physical phone FPS or field recording claim'}
 (E/'browser-report.json').write_text(json.dumps(report,indent=2));b.close()
server.shutdown()
