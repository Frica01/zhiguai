from pathlib import Path
import hashlib,json,os
from playwright.sync_api import sync_playwright
E=Path('guardian-audit');E.mkdir(exist_ok=True)
expected={'assets/game.77c80ea20123.js':'77c80ea2012327692f246de0db8e5b978672894ef298963737b54341c2544083','index.html':'3e2f9acd0b6a2cb5d84f4f082010432d448cbf47c61ab28f887ed83fea0d40b5','sw.js':'350d81c6be5ac59ba9698caef2413832855ea2a3db3fd1ad14b3eaaa6bc71b8e','manifest.json':'3f9e5e3fd516e61e0c57de5fe4cdfbe5aa6965146dc43b190ae8885222d2dc92','assets/babylon-9.38.1.d7d3bb93f01d.js':'d7d3bb93f01d3dbdfca8a0ec8bd3baf3a8f5979ae7585535c12efc28a489686c','assets/boot.6645d9fdde3f.js':'6645d9fdde3f5aff4ae02f7cffa373dc855c75320515c7dc68542ae2f9f9c282','assets/rock.dc7460e71263.js':'dc7460e71263d5d7f4d71e280065551e2186294adf7f5185cf88b3b2a9351ca3'}
root=Path('_site/zhiguai');assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(expected)
assert all(hashlib.sha256((root/k).read_bytes()).hexdigest()==h for k,h in expected.items())
rows=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 pg=b.new_page(viewport={'width':1920,'height':1080},has_touch=True);pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.goto('http://127.0.0.1:8777/zhiguai/?qa=1',wait_until='load');pg.wait_for_function('window.qa');pg.evaluate('qa.stop()')
  pg.locator('#modalGo').click();pg.evaluate('for(let i=0;i<130;i++)qa.step(.05)')
  state=lambda:pg.evaluate('qa.inspect()')
  assert state()['chapter']==1 and state()['mode']=='playing'
  # Move naturally along the original path, away from the camera-to-object line.
  pg.evaluate("qa.keys('w',true);for(let i=0;i<42;i++)qa.step(.05);qa.keys('w',false)")
  initial=state();assert initial['chapter']==1 and initial['player'][2]<2.6
  # Advance to a quiet phase with no glow before taking fixed-camera comparisons.
  for _ in range(500):
   if state()['moonWild']['guardian']['glow']==0:break
   pg.evaluate('qa.step(.05)')
  rest=state()
  assert rest['moonWild']['guardian']['glow']==0
  for view in ['front','side']:
   pg.evaluate('(v)=>qa.guardianDetail(v)',view);pg.evaluate('qa.draw()')
   pg.screenshot(path=str(E/('guardian-rest-'+view+'.png')))
   rows.append({'view':view,'state':state()});pg.evaluate("qa.guardianDetail('restore')")
  for _ in range(500):
   if state()['moonWild']['guardian']['glow']>.4:break
   pg.evaluate('qa.step(.05)')
  assert state()['moonWild']['guardian']['glow']>.4
  pg.evaluate("qa.guardianDetail('front')");pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'guardian-gust-front.png'));rows.append({'view':'gust','state':state()});pg.evaluate("qa.guardianDetail('restore')")
  for _ in range(160):
   if state()['moonWild']['guardian']['glow']==0:break
   pg.evaluate('qa.step(.05)')
  assert state()['moonWild']['guardian']['glow']==0
  pg.evaluate("qa.guardianDetail('front')");pg.evaluate('qa.draw()');pg.screenshot(path=str(E/'guardian-after-front.png'));rows.append({'view':'after','state':state()});pg.evaluate("qa.guardianDetail('restore')")
  final=state();assert final['player']==initial['player'] and final['moonWild']['guardian']['bounds']==rest['moonWild']['guardian']['bounds'];assert not errors
 finally:
  (E/'audit.json').write_text(json.dumps({'exact_files':expected,'rows':rows,'errors':errors},ensure_ascii=False,indent=2))
  b.close()
