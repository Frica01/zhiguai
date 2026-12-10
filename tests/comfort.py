from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence'
checks=[]
def check(name,v):
 checks.append({'test':name,'pass':bool(v)});assert v,name
with sync_playwright() as p:
 b=launch_browser(p);page=b.new_page(viewport={'width':844,'height':390},has_touch=True,device_scale_factor=2)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 load_game(page);check('title fullscreen affordance',page.locator('#modalFull').is_visible())
 page.locator('#modalGo').tap();page.locator('#introSkip').click();page.evaluate('qa.stop()')
 state=lambda:page.evaluate('qa.inspect()')
 check('rounded hero active',state()['heroStyle']=='rounded-q')
 before=state()
 page.mouse.move(430,175);page.mouse.down();page.mouse.move(535,205,steps=8);page.mouse.up()
 after=state();check('drag changes yaw and pitch',abs(after['camera']['alpha']-before['camera']['alpha'])>.5 and abs(after['camera']['beta']-before['camera']['beta'])>.1)
 check('drag does not move hero',after['player']==before['player']);check('drag releases pointer',after['camera']['pointers']==0)
 page.evaluate('qa.draw()');page.screenshot(path=str(out/'comfort-orbit.png'))
 page.mouse.wheel(0,500);page.wait_for_function('qa.inspect().camera.radius>12.5')
 check('wheel zoom bounded',12.5<state()['camera']['radius']<=18)
 # CDP touch input, not a synthetic DOM event.
 cdp=page.context.new_cdp_session(page)
 def touch(kind,points):cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':points})
 radius=state()['camera']['radius']
 touch('touchStart',[{'x':390,'y':170,'id':1},{'x':470,'y':170,'id':2}])
 touch('touchMove',[{'x':340,'y':170,'id':1},{'x':520,'y':170,'id':2}])
 touch('touchEnd',[])
 check('two finger pinch zoom',state()['camera']['radius']<radius)
 check('touch pointers released',state()['camera']['pointers']==0)
 # At rotated yaw, W moves along camera forward, not world-fixed north.
 pos=state()['player'];alpha=state()['camera']['alpha']
 page.keyboard.down('w');page.evaluate('qa.step(.05)');page.keyboard.up('w')
 q=state()['player'];check('camera relative forward',abs((q[0]-pos[0])+.14*math.cos(alpha))<.012 and abs((q[2]-pos[2])+.14*math.sin(alpha))<.012)
 page.locator('#viewReset').tap();q=state()['camera'];check('reset exact default view',abs(q['alpha']-math.pi/2)<1e-8 and abs(q['beta']-1.16)<1e-8 and q['radius']==12.5)
 page.mouse.move(420,165);page.mouse.down();page.set_viewport_size({'width':667,'height':375});page.wait_for_function('innerWidth===667');page.evaluate('qa.step(.05)');check('resize clears view gesture',state()['camera']['pointers']==0);page.mouse.up()
 page.set_viewport_size({'width':390,'height':844});page.wait_for_function('qa.inspect().display.width===390 && qa.inspect().display.height===844 && qa.inspect().display.rotation===0',timeout=5000);check('portrait fullscreen action visible',page.locator('#rotateHint').is_visible());page.set_viewport_size({'width':844,'height':390});page.wait_for_function('qa.inspect().display.width===844 && qa.inspect().display.height===390 && qa.inspect().display.rotation===0',timeout=5000);check('portrait hint hidden in landscape',not page.locator('#rotateHint').is_visible())
 check('no page errors',not errors);b.close()
(out/'comfort-results.json').write_text(json.dumps({'checks':checks,'before':before['camera'],'after':after['camera'],'errors':errors},indent=2));print(checks)
