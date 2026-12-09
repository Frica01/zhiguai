from pathlib import Path
from playwright.sync_api import sync_playwright
import json, math, os, hashlib
root=Path('rebirth-evidence');root.mkdir(exist_ok=True)
checks=[];errors=[];captures={}
def check(name,value):
 checks.append({'name':name,'pass':bool(value)})
 (root/'progress.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
 assert value,name
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 ctx=browser.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True)
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8766/?qa=1',wait_until='load')
 page.wait_for_function('!!window.__rebirth',timeout=15000)
 def snap():return page.evaluate('__rebirth.inspect()')
 def advance(n=1):page.evaluate(f'__rebirth.advance({n})')
 def shoot(name):
  advance();captures[name]=snap();page.screenshot(path=str(root/(name+'.png')))
  (root/'captures.json').write_text(json.dumps(captures,ensure_ascii=False,indent=2))
 def axis(key,n):
  page.keyboard.down(key)
  try:advance(n)
  finally:page.keyboard.up(key)
 def go(x,z):
  cur=snap()['player']
  for k,d in [('x',x-cur[0]),('z',z-cur[2])]:
   if abs(d)>.04:axis(('d' if d>0 else 'a') if k=='x' else ('w' if d>0 else 's'),round(abs(d)/(.025*3.1)))
  advance()
  a=snap()['player'];check('reachable '+str((x,z)),math.hypot(a[0]-x,a[2]-z)<.13)
 def act():
  check('action available '+str(snap()['state']['phase']),page.locator('#act').is_enabled())
  page.locator('#act').tap();advance(2)
 start=snap();check('real Babylon WebGL',start['engine']['renderer'] and start['active']>50)
 check('fresh state no forced story',start['state']['phase']==0 and start['state']['bells']==0 and not start['state']['paused'] and not start['visible'])
 shoot('01-arrival')
 (root/'initial-state.json').write_text(json.dumps(start,ensure_ascii=False,indent=2))
 print('initial geometry',start['mesh'],start['triangles'],flush=True)
 check('one micro courtyard budget',start['mesh']<=500 and start['triangles']<=160000)
 # actual trusted touch joystick; no test teleport
 cdp=ctx.new_cdp_session(page);r=page.locator('#pad').bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2
 page.evaluate("""() => {window.events=[];for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{if(e.target.closest?.('#pad,#act'))window.events.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target.closest('#pad,#act').id})},true)}""")
 cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y-27,'id':1}]});advance(16)
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});advance()
 check('touch joystick actually moves',snap()['player'][2]>start['player'][2]+.4)
 go(2.45,-2.35);check('bell cannot skip clue',snap()['state']['phase']==0 and page.locator('#act').is_disabled())
 go(-1.4,-3.45);act();check('paper clue unlocks bell only',snap()['state']['phase']==1 and snap()['state']['bells']==0)
 shoot('02-paper-clue')
 go(2.45,-2.35);before=snap();act();advance(50);s=snap()
 check('first bell changes paper orientation and reveals light',s['state']['phase']==2 and s['state']['bells']==1 and s['beam']==[True,False,False] and any(abs(a-b)>.2 for a,b in zip(s['paper'],before['paper'])))
 shoot('03-paper-awakens')
 act();check('premature second ring cannot solve',snap()['state']['phase']==2 and snap()['state']['rejected']==1 and snap()['state']['solved']==0 and snap()['door']==[0,0])
 go(-2.45,1.55);act();check('misaligned mirror actual beam',snap()['state']['phase']==2 and snap()['beam']==[False,True,False] and snap()['state']['mirror']==1)
 shoot('04-wrong-light')
 act();check('aligned mirror points to gate',snap()['state']['phase']==3 and snap()['beam']==[False,False,True] and snap()['state']['mirror']==2)
 shoot('05-light-on-gate')
 page.locator('#pause').tap();s=snap();advance(60);v=snap()
 check('pause freezes world and puzzle',s['state']==v['state'] and s['player']==v['player'] and s['door']==v['door'] and s['paper']==v['paper'])
 page.locator('#resume').tap();check('resume preserves position',snap()['player']==s['player'] and not snap()['state']['paused'])
 go(2.45,-2.35);act();shoot('06a-guardian-eyes-onset');advance(80);s=snap()
 check('second correct bell awakens door once',s['state']['phase']==4 and s['state']['bells']==2 and s['state']['solved']==1 and s['state']['open']==1 and min(abs(x) for x in s['door'])>1.3)
 shoot('06-guardian-awakens')
 check('cannot ring solved puzzle twice',page.locator('#act').is_disabled())
 go(0,4.1);act();s=snap()
 check('actual conclusion one time',s['state']['phase']==5 and s['state']['ending']==1 and s['state']['finished'] and s['visible'])
 check('conclusion has narrative consequence','阴市' in page.locator('#dialogBody').inner_text())
 shoot('07-ending')
 page.locator('#resume').tap();advance();check('after ending free movement remains available',not snap()['state']['paused'] and snap()['state']['finished'])
 check('no extra geometry created during story',snap()['mesh']==start['mesh'] and snap()['triangles']==start['triangles'])
 for w,h in [(667,375),(844,390),(1280,720)]:
  page.set_viewport_size({'width':w,'height':h});advance(6)
  for sel in ['#act','#pad','#pause']:
   r=page.locator(sel).bounding_box();check(f'{w} {sel} inside viewport',r['x']>=0 and r['y']>=0 and r['x']+r['width']<=w+1 and r['y']+r['height']<=h+1)
  shoot('08-viewport-'+str(w))
 events=page.evaluate('window.events')
 check('trusted real touch events',all(any(e['type']==typ and e['trusted'] and e['pointerType']=='touch' and e['target']==target for e in events) for typ in ['pointerdown','pointerup'] for target in ['pad','act']))
 check('no page errors',not errors)
 end=snap()
 # clean reload; no hidden durable progression
 page.reload(wait_until='load');page.wait_for_function('!!window.__rebirth')
 check('restart new journey',snap()['state']['phase']==0 and snap()['state']['ending']==0 and snap()['door']==[0,0])
 (root/'results.json').write_text(json.dumps({'checks':checks,'start':start,'end':end,'events':events,'errors':errors,'note':'Real browser and real input; deterministic step; software WebGL not mobile GPU'},ensure_ascii=False,indent=2))
 print(json.dumps({'passed':len(checks),'geometry':[start['mesh'],start['triangles']],'engine':start['engine']},ensure_ascii=False))
 # Verify the actual independent single-file build, not only the HTTP split version.
 standalone=browser.new_page(viewport={'width':844,'height':390})
 standalone_errors=[];standalone.on('pageerror',lambda e:standalone_errors.append(str(e)))
 standalone.goto(Path('REBIRTH-I-PLAYABLE.html').resolve().as_uri()+'?qa=1',wait_until='load')
 standalone.wait_for_function('!!window.__rebirth',timeout=15000)
 standalone.evaluate('__rebirth.advance(2)')
 local=standalone.evaluate('__rebirth.inspect()')
 check('standalone offline real WebGL starts same scene',local['mesh']==start['mesh'] and local['triangles']==start['triangles'] and local['engine']['renderer'] and not standalone_errors)
 standalone.screenshot(path=str(root/'09-standalone-offline.png'))
 (root/'standalone.json').write_text(json.dumps({'state':local,'errors':standalone_errors},ensure_ascii=False,indent=2))
 (root/'results.json').write_text(json.dumps({'checks':checks,'start':start,'end':end,'events':events,'errors':errors,'note':'Real browser and real input; deterministic step; software WebGL not mobile GPU'},ensure_ascii=False,indent=2))
 browser.close()
