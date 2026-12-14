from pathlib import Path
import os,json,threading,http.server,functools,math,statistics
from playwright.sync_api import sync_playwright
E=Path('rebirth-perf-evidence')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(E.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
errors=[];external=[];res={}
def save(name,x):
 (E/(name+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=2))
def metrics(v):
 a=sorted(v);return {'frames':len(a),'fps':1000/statistics.mean(a),'p95Ms':a[min(len(a)-1,math.ceil(len(a)*.95)-1)],'maxMs':max(a),'over33ms':sum(x>33.333 for x in a),'over50ms':sum(x>50 for x in a),'over100ms':sum(x>100 for x in a)}
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME_PATH'],args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 def page(name):
  ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1)
  p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('THREE.WebGLProgram' in m.text or 'Shader Error' in m.text) else None);p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith(base) else None)
  p.goto(base+name);p.wait_for_function("window.hallEvidence?.report()?.rebirth?.hero?.triangles===16000 && !document.querySelector('#gameplay').hidden",timeout=90000);return ctx,p
 def raf(p,ms=6000):
  return p.evaluate("""ms=>new Promise(resolve=>{const a=[],t=performance.now();let last=null;function f(n){if(last!==null)a.push(n-last);last=n;if(n-t>=ms&&a.length>=5)resolve(a);else requestAnimationFrame(f)}requestAnimationFrame(f)})""",ms)
 def sample(p,tag):
  if tag!='B':p.evaluate("document.querySelector('#quality').click()")
  else:p.evaluate("hallEvidence.quality(.75,false)")
  p.evaluate('hallEvidence.view(1)');p.wait_for_timeout(1000);p.screenshot(path=str(E/(tag+'-fixed.png')))
  v=raf(p);st=p.evaluate('hallEvidence.report()');assert st['pixels']==[633,292],st['pixels'];st['rawRAF']=v;st['independentMetrics']=metrics(v);save(tag+'-fixed',st)
  # Active movement separately, not represented as matched static camera performance.
  p.locator('#restart').click();p.keyboard.down('w');v=raf(p,4000);p.keyboard.up('w');move=p.evaluate('hallEvidence.report()');move['rawRAF']=v;move['independentMetrics']=metrics(v);save(tag+'-moving',move);p.screenshot(path=str(E/(tag+'-moving.png')))
  return {'fixed':st,'moving':move}
 for tag,name in [('A','baseline.html'),('B','index.html'),('A2','baseline.html')]:
  ctx,p=page(name);res[tag]=sample(p,tag);ctx.close()
 assert res['B']['fixed']['rebirth']['hero']['deformation']=='gpu'
 for tag in ('A','B','A2'):
  a=res[tag]['fixed'];assert a['sceneTriangles']==29488 and a['meshBatches']==22 and a['render']['drawCalls']==res['A']['fixed']['render']['drawCalls']
 save('comparison',{'samples':res,'fixed_metrics':{k:v['fixed']['independentMetrics'] for k,v in res.items()},'moving_metrics':{k:v['moving']['independentMetrics'] for k,v in res.items()},'software_only':True})
 ctx,p=page('index.html')
 p.evaluate('hallEvidence.quality(.85,true)');p.locator('#restart').click()
 p.keyboard.down('w');p.wait_for_function("hallEvidence.report().rebirth.target?.kind==='altar'",timeout=60000);p.keyboard.up('w')
 wall=p.evaluate('hallEvidence.report()');assert wall['rebirth']['collisionFree'] and wall['rebirth']['gait']['landings']>=2
 p.locator('#interact').click();assert p.evaluate("hallEvidence.report().rebirth.interactions.at(-1).kind")== 'altar'
 save('altar',wall);p.screenshot(path=str(E/'altar-third.png'))
 p.locator('#perspective').click();p.wait_for_function("hallEvidence.report().rebirth.mode==='first' && !hallEvidence.report().rebirth.hero.visible",timeout=15000);p.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))");first=p.evaluate('hallEvidence.report()');save('first-person',first);p.screenshot(path=str(E/'altar-first.png'))
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='running' && !hallEvidence.report().rebirth.music.paused",timeout=15000);p.wait_for_function("hallEvidence.report().rebirth.music.time>0",timeout=15000);sound=p.evaluate('hallEvidence.report().rebirth.music');assert not sound['error'];save('audio-on',sound)
 p.locator('#audioToggle').click();p.wait_for_function("hallEvidence.report().audio.state==='suspended' && hallEvidence.report().rebirth.music.paused");save('audio-off',p.evaluate('hallEvidence.report()'))
 p.locator('#restart').click();stick=p.locator('#stick').bounding_box();p.mouse.move(stick['x']+stick['width']/2,stick['y']+stick['height']/2);p.mouse.down();p.mouse.move(stick['x']+stick['width']/2,stick['y']+5);p.wait_for_function("hallEvidence.report().rebirth.position[2]>-6.9",timeout=15000);p.mouse.up();p.wait_for_function("hallEvidence.report().rebirth.stick.every(v=>v===0)")
 mobile=p.evaluate('hallEvidence.report()');assert mobile['rebirth']['collisionFree'];save('mobile',mobile)
 p.locator('#full').click();p.wait_for_function("['entered','css-fallback'].includes(hallEvidence.report().rebirth.fullResult)",timeout=15000);full=p.evaluate('hallEvidence.report().rebirth.fullResult');p.screenshot(path=str(E/'mobile.png'))
 # Adaptive evidence separate from fixed-resolution comparison.
 p.evaluate("hallEvidence.quality(.85,true)");adaptive=[]
 for _ in range(3):
  v=raf(p,3000);st=p.evaluate('hallEvidence.report()');adaptive.append({'scale':st['scale'],'pixels':st['pixels'],'rawRAF':v,'metrics':metrics(v)})
 save('adaptive',adaptive)
 assert not errors and not external,(errors,external)
 save('performance-report',{'samples':res,'wall':wall,'first':first,'mobile':mobile,'audio':sound,'fullscreen':full,'adaptive':adaptive,'errors':errors,'external':external,'pass':True,'note':'software WebGL, fixed 75% resolution A/B/A; moving samples separate; physical mobile FPS and visual approval not established'})
 b.close()
server.shutdown()
