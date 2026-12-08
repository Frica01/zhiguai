from harness import load_game,launch_browser,MODE
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path(__file__).resolve().parent.parent/'evidence';checks=[]
def check(name,x):
 checks.append({'test':name,'pass':bool(x)});assert x,name
with sync_playwright() as p:
 b=launch_browser(p);page=b.new_page(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=3);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));load_game(page);page.locator('#modalGo').tap();check('portrait hint visible',page.locator('#rotateHint').is_visible());page.screenshot(path=str(out/'09-portrait.png'));page.set_viewport_size({'width':844,'height':390});check('landscape hint hidden',not page.locator('#rotateHint').is_visible());page.screenshot(path=str(out/'10-landscape.png'));page.locator('#full').tap();page.wait_for_timeout(500);is_full=page.evaluate('!!document.fullscreenElement');note=page.locator('#displayNote').inner_text();check('fullscreen entered or visible fallback',is_full or bool(note));
 if is_full:
  check('fullscreen exit label',page.locator('#full').inner_text()=='退出全屏');page.locator('#full').tap();page.wait_for_timeout(300);check('fullscreen exit',not page.evaluate('!!document.fullscreenElement'))
 page.evaluate('qa.stop()');page.evaluate("qa.keys('w',true)");page.set_viewport_size({'width':667,'height':375});page.wait_for_timeout(200);pos=page.evaluate('qa.inspect().player');page.evaluate('qa.step(.05)');check('resize releases movement',pos==page.evaluate('qa.inspect().player'));check('no page errors',not errors);b.close()
(out/'mobile-results.json').write_text(json.dumps({'checks':checks,'fullscreen_entered':is_full,'fallback':note,'mode':MODE,'errors':errors},ensure_ascii=False,indent=2));print(checks)
