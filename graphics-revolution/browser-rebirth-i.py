from pathlib import Path
import os,json,threading,http.server,functools,math
from playwright.sync_api import sync_playwright
E=Path('rebirth-i-evidence')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(E.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
errors=[];external=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME_PATH'],args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=user-gesture-required'])
 ctx=b.new_context(viewport={'width':960,'height':540},device_scale_factor=1)
 p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith(base) else None)
 p.goto(base+'index.html');p.wait_for_function("window.hallEvidence?.report()?.rebirth?.hero?.triangles===16000 && !document.querySelector('#gameplay').hidden",timeout=90000)
 def state():return p.evaluate('hallEvidence.report()')
 initial=state();assert initial['sceneTriangles']==29488 and initial['meshBatches']==22 and initial['rebirth']['hero']['texture']==[2048,1024]
 assert initial['rebirth']['mode']=='third'
 p.screenshot(path=str(E/'third-start.png'))
 p.keyboard.down('w');samples=[]
 for _ in range(24):
  p.wait_for_timeout(100);samples.append(state()['rebirth'])
 p.keyboard.up('w');p.wait_for_timeout(500)
 end=state()['rebirth'];assert end['position'][2]>-5.6 and end['gait']['landings']>=2 and all(s['collisionFree'] for s in samples)
 assert max(s['gait']['lift'] for s in samples)>.06
 p.screenshot(path=str(E/'third-hall.png'))
 p.locator('#perspective').click();first=state()['rebirth'];assert first['mode']=='first'
 p.wait_for_timeout(150);assert not state()['rebirth']['hero']['visible'];p.screenshot(path=str(E/'first-hall.png'))
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='running' && !hallEvidence.report().rebirth.music.paused",timeout=15000)
 p.wait_for_timeout(500);on=state();assert on['rebirth']['music']['time']>0 and not on['rebirth']['music']['error']
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='suspended' && hallEvidence.report().rebirth.music.paused")
 p.keyboard.down('w');p.wait_for_timeout(3800);p.keyboard.up('w');p.wait_for_timeout(400);wall=state()['rebirth'];assert wall['collisionFree'] and wall['position'][2]<=1.54
 assert wall['target'] and wall['target']['kind']=='altar'
 p.locator('#interact').click();assert state()['rebirth']['interactions'][-1]['kind']=='altar';p.screenshot(path=str(E/'altar-interaction.png'))
 p.locator('#restart').click();p.set_viewport_size({'width':844,'height':390});p.wait_for_timeout(200)
 stick=p.locator('#stick').bounding_box();p.mouse.move(stick['x']+stick['width']/2,stick['y']+stick['height']/2);p.mouse.down();p.mouse.move(stick['x']+stick['width']/2,stick['y']+5);p.wait_for_timeout(1500);p.mouse.up();p.wait_for_timeout(400)
 mobile=state();assert mobile['viewport']==[844,390] and mobile['rebirth']['position'][2]>-7 and mobile['rebirth']['stick']==[0,0]
 p.locator('#full').click();p.wait_for_timeout(400);full=state()['rebirth']['fullResult'];assert full in ('entered','css-fallback');p.screenshot(path=str(E/'mobile.png'))
 assert not errors and not external,(errors,external)
 report={'initial':initial,'gait_samples':samples,'after_walk':end,'first':first,'music_on':on['rebirth']['music'],'wall':wall,'mobile':mobile,'fullscreen':full,'errors':errors,'external':external,'pass':True,'note':'software WebGL, mouse pointer joystick simulation; actual touch and physical phone performance not established'}
 (E/'browser-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));b.close()
server.shutdown()
