from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence';checks=[]
def check(name,v):checks.append({'test':name,'pass':bool(v)});assert v,name
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':390,'height':844},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()')
 state=lambda:pg.evaluate('qa.inspect()')
 check('initial portrait',state()['display']['rotation']==0 and state()['display']['width']==390)
 pg.locator('#startManual').tap();check('title manual landscape',state()['display']['rotation']==90 and state()['display']['width']==844 and state()['display']['height']==390 and not state()['display']['fullscreen'])
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();pg.locator('#menuOpen').tap();pg.locator('#joyMode').tap();pg.locator('#menuClose').tap();pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'display-manual-landscape.png'))
 a=state()['player'];button=pg.locator('[data-key=w]');r=button.bounding_box();pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);pg.mouse.down();pg.evaluate('qa.step(.05)');pg.mouse.up();check('rotated directional button',state()['player'][2]<a[2])
 before=state()['camera'];pg.mouse.move(210,400);pg.mouse.down();pg.mouse.move(210,480,steps=8);pg.mouse.up();after=state()['camera'];check('rotated drag uses local horizontal delta',abs(after['alpha']-before['alpha'])>.4 and abs(after['beta']-before['beta'])<.02)
 pg.locator('#viewReset').tap();pg.locator('#menuOpen').tap();pg.locator('#screenToggle').tap();check('manual portrait restored',state()['display']['rotation']==0 and state()['display']['width']==390)
 pg.locator('#full').tap();pg.wait_for_function("!!document.fullscreenElement || !!document.getElementById('displayNote').textContent",timeout=5000)
 check('fullscreen independent',state()['display']['manual']=='portrait')
 if state()['display']['fullscreen']:
  pg.locator('#full').tap();pg.wait_for_function('!document.fullscreenElement',timeout=5000)
 check('fullscreen exit retains portrait choice',state()['display']['manual']=='portrait')
 pg.locator('#screenToggle').tap();pg.locator('#menuClose').tap();pg.set_viewport_size({'width':844,'height':390});pg.wait_for_function("qa.inspect().display.rotation===0 && qa.inspect().display.width===844")
 check('physical landscape no double rotation',state()['display']['rotation']==0)
 pg.set_viewport_size({'width':390,'height':844});pg.wait_for_function("qa.inspect().display.rotation===90")
 check('manual preference preserved',state()['display']['rotation']==90)
 check('no page errors',not errors);b.close()
(out/'display-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print(checks)
