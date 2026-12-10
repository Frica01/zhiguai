"""Actual software-WebGL browser gate for independent V0.8 route."""
import json,pathlib,sys,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('preview-evidence');base='http://127.0.0.1:8769/zhiguai/';rows=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
 page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 try:
  page.goto(base,wait_until='load',timeout=60000)
  page.evaluate('navigator.serviceWorker.ready.then(r=>r.scope)');page.wait_for_function('!!navigator.serviceWorker.controller',timeout=30000)
  page.goto(base+'preview/night-road/',wait_until='load',timeout=60000)
  page.wait_for_function('window.qa && qa.gait',timeout=30000)
  assert 'V0.8' in page.locator('#intro').inner_text()
  page.locator('#start').tap();page.evaluate('qa.start()');page.evaluate('qa.render()')
  start=page.evaluate('qa.inspect()');assert start['webgl']==2 and start['triangles']==127570
  page.screenshot(path=str(E/'night-road-first-idle.png'))
  page.evaluate("qa.key('w',true);qa.step(5)")
  a=page.evaluate('({gait:qa.gait(),player:qa.inspect(),view:qa.perspective()})')
  assert .20<a['gait']['lift']<=.245001 and a['player']['z']>0
  page.screenshot(path=str(E/'night-road-first-air.png'))
  page.locator('#perspective').tap()
  z=page.evaluate('({gait:qa.gait(),player:qa.inspect(),view:qa.perspective()})')
  assert z['view']['mode']=='third' and z['view']['avatar'] and z['gait']==a['gait']
  page.screenshot(path=str(E/'night-road-third-air.png'))
  page.evaluate("qa.key('w',false);qa.step(12)")
  stop=page.evaluate('({gait:qa.gait(),player:qa.inspect(),view:qa.perspective()})')
  assert stop['gait']['lift']==0 and stop['player']['z']==z['player']['z'] and stop['gait']['landings']==1
  page.screenshot(path=str(E/'night-road-third-ground.png'))
  page.locator('#perspective').tap();assert page.evaluate('qa.perspective().mode')=='first'
  page.locator('#pause').tap();page.locator('#restart').tap()
  assert page.evaluate('qa.gait().landings')==0
  page.evaluate("qa.key('w',true);qa.step(120);qa.key('w',false)")
  end=page.evaluate('qa.inspect()')
  assert abs(end['z']-21.6)<.648 and end['steps']==12
  page.screenshot(path=str(E/'night-road-travel.png'))
  page.goto(base+'preview/',wait_until='load',timeout=60000)
  assert page.locator('#moon-preview').count()==1 and page.locator('#paper-preview').count()==1
  page.goto(base,wait_until='load',timeout=60000);assert page.locator('#moon-preview').count()==0
  assert not errors,errors
  rows=[start,a,z,stop,end]
 finally:
  (E/'night-road-browser.json').write_text(json.dumps({'rows':rows,'errors':errors,'softwareWebGL':True,'pass':bool(rows) and not errors},indent=2))
  b.close()
