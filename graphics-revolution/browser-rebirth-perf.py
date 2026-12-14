from pathlib import Path
import os,json,threading,http.server,functools,math
from playwright.sync_api import sync_playwright
E=Path('rebirth-perf-evidence')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(E.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
errors=[];external=[];res={}
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME_PATH'],args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 def page(name):
  ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1)
  p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('THREE.WebGLProgram' in m.text or 'Shader Error' in m.text) else None);p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith(base) else None)
  p.goto(base+name);p.wait_for_function("window.hallEvidence?.report()?.rebirth?.hero?.triangles===16000 && !document.querySelector('#gameplay').hidden",timeout=90000);return ctx,p
 def sample(p,name):
  # baseline existing quality control: 100% ->75%. B uses explicit identical quality.
  if name=='A':p.evaluate("document.querySelector('#quality').click()")
  else:p.evaluate("hallEvidence.quality(.75,false)")
  p.evaluate('hallEvidence.view(1)');p.wait_for_timeout(1200)
  p.screenshot(path=str(E/(name+'-fixed.png')))
  # browser-native RAF observations, with a bounded wall time and no screenshot during sampling
  v=p.evaluate("""()=>new Promise(resolve=>{const a=[],t=performance.now();let last=t;function f(n){a.push(n-last);last=n;if(n-t>=4000)resolve(a.slice(1));else requestAnimationFrame(f)}requestAnimationFrame(f)})""")
  st=p.evaluate('hallEvidence.report()');assert st['pixels']==[633,292],st['pixels']
  st['rawRAF']=v;return st
 ctx,p=page('baseline.html');res['A']=sample(p,'A');ctx.close()
 ctx,p=page('index.html');res['B']=sample(p,'B');assert res['B']['rebirth']['hero']['deformation']=='gpu'
 assert res['A']['sceneTriangles']==res['B']['sceneTriangles']==29488 and res['A']['meshBatches']==res['B']['meshBatches']==22
 assert res['A']['render']['drawCalls']==res['B']['render']['drawCalls']
 # Real input to destination (old test used only wall-clock sleeps, which failed when simulation was truncated).
 p.evaluate('hallEvidence.quality(.85,true)');p.locator('#restart').click()
 p.keyboard.down('w');p.wait_for_function("hallEvidence.report().rebirth.target?.kind==='altar'",timeout=45000);p.keyboard.up('w')
 p.wait_for_timeout(500);wall=p.evaluate('hallEvidence.report()');assert wall['rebirth']['collisionFree'] and wall['rebirth']['gait']['landings']>=2
 p.locator('#interact').click();assert p.evaluate("hallEvidence.report().rebirth.interactions.at(-1).kind")== 'altar'
 p.screenshot(path=str(E/'altar-third.png'))
 p.locator('#perspective').click();p.wait_for_timeout(300);assert not p.evaluate("hallEvidence.report().rebirth.hero.visible");p.screenshot(path=str(E/'altar-first.png'))
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='running' && !hallEvidence.report().rebirth.music.paused",timeout=15000);p.wait_for_timeout(400);sound=p.evaluate('hallEvidence.report().rebirth.music');assert sound['time']>0 and not sound['error']
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='suspended' && hallEvidence.report().rebirth.music.paused")
 p.locator('#restart').click();stick=p.locator('#stick').bounding_box();p.mouse.move(stick['x']+stick['width']/2,stick['y']+stick['height']/2);p.mouse.down();p.mouse.move(stick['x']+stick['width']/2,stick['y']+5);p.wait_for_function("hallEvidence.report().rebirth.position[2]>-6.9",timeout=15000);p.mouse.up();p.wait_for_timeout(300)
 mobile=p.evaluate('hallEvidence.report()');assert mobile['rebirth']['stick']==[0,0] and mobile['rebirth']['collisionFree']
 p.locator('#full').click();p.wait_for_timeout(350);full=p.evaluate('hallEvidence.report().rebirth.fullResult');assert full in ('entered','css-fallback')
 p.screenshot(path=str(E/'mobile.png'));ctx.close()
 ctx,p=page('baseline.html');res['A2']=sample(p,'A');ctx.close()
 assert not errors and not external,(errors,external)
 (E/'performance-report.json').write_text(json.dumps({'samples':res,'wall':wall,'mobile':mobile,'audio':sound,'fullscreen':full,'errors':errors,'external':external,'pass':True,'note':'software WebGL, fixed 75% resolution A/B/A; physical mobile FPS and final visual approval not established'},indent=2));b.close()
server.shutdown()
