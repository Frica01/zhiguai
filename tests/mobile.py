from harness import load_game,launch_browser,MODE
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path(__file__).resolve().parent.parent/'evidence';checks=[]
def check(name,x):
 checks.append({'test':name,'pass':bool(x)});assert x,name
with sync_playwright() as p:
 b=launch_browser(p);page=b.new_page(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=3);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));load_game(page);check('portrait hint visible',page.locator('#rotateHint').is_visible());check('startup choice shown',page.locator('#startupDisplay').is_visible());page.locator('#startPortrait').tap();page.locator('#modalGo').tap();page.locator('#introSkip').click();check('portrait choice honored',not page.locator('#startupDisplay').is_visible() and page.evaluate("qa.inspect().display.manual")=='portrait');page.locator('#menuOpen').tap();page.locator('#joyMode').tap();page.locator('#menuClose').tap();page.screenshot(path=str(out/'09-portrait.png'));page.set_viewport_size({'width':844,'height':390});check('landscape hint hidden',not page.locator('#rotateHint').is_visible());page.screenshot(path=str(out/'10-landscape.png'));page.locator('#menuOpen').tap();page.locator('#full').tap();page.wait_for_function("!!document.fullscreenElement || !!document.getElementById('displayNote').textContent",timeout=5000);is_full=page.evaluate('!!document.fullscreenElement');note=page.locator('#displayNote').inner_text();check('fullscreen entered or visible fallback',is_full or bool(note));
 if is_full:
  page.wait_for_function("document.getElementById('full').textContent==='退出全屏' && document.getElementById('modalFull').textContent==='退出全屏'",timeout=5000);check('fullscreen exit label',page.locator('#full').inner_text()=='退出全屏');check('fullscreen modal label',page.locator('#modalFull').text_content()=='退出全屏');page.locator('#full').tap();page.wait_for_function("!document.fullscreenElement && document.getElementById('full').textContent==='全屏' && document.getElementById('modalFull').textContent==='全屏'",timeout=5000);check('fullscreen exit',not page.evaluate('!!document.fullscreenElement'));check('fullscreen labels restored',page.locator('#full').inner_text()=='全屏' and page.locator('#modalFull').text_content()=='全屏')
 page.locator('#menuClose').tap();page.evaluate('qa.stop()')
 page.wait_for_function('!document.fullscreenElement && innerWidth === 844 && innerHeight === 390',timeout=5000)
 page.evaluate("window.__resizeProbe=[]; window.addEventListener('resize',()=>window.__resizeProbe.push([innerWidth,innerHeight]))")
 pos=lambda:page.evaluate('qa.inspect().player')
 step=lambda:page.evaluate('qa.step(.05)')
 try:
  page.keyboard.down('w');before=pos();step();check('keyboard movement active before resize',before!=pos())
  page.set_viewport_size({'width':667,'height':375});page.wait_for_function('innerWidth === 667 && innerHeight === 375',timeout=5000)
  before=pos();step();check('resize releases movement',before==pos());page.keyboard.up('w')
  page.wait_for_function('window.__resizeProbe.some(s=>s[0]===667&&s[1]===375)',timeout=5000)
  button=page.locator('[data-key=w]');box=button.bounding_box();page.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);page.mouse.down()
  before=pos();step();check('pointer movement active before resize',before!=pos())
  page.set_viewport_size({'width':844,'height':390});page.wait_for_function('innerWidth === 844 && innerHeight === 390',timeout=5000)
  before=pos();step();check('resize releases held pointer',before==pos());page.mouse.up()
  page.wait_for_function('window.__resizeProbe.some(s=>s[0]===844&&s[1]===390)',timeout=5000)
  page.keyboard.down('w');before=pos();step();check('fresh input moves after resize',before!=pos());page.keyboard.up('w')
  before=pos();step();check('fresh input releases normally',before==pos());check('no page errors',not errors)
 finally:
  diag=page.evaluate('({events:window.__resizeProbe,width:innerWidth,height:innerHeight,fullscreen:!!document.fullscreenElement,player:qa.inspect().player})')
  diag['checks']=checks;diag['errors']=errors
  (out/'mobile-resize-diagnostic.json').write_text(json.dumps(diag,ensure_ascii=False,indent=2));print(diag);b.close()
(out/'mobile-results.json').write_text(json.dumps({'checks':checks,'fullscreen_entered':is_full,'fallback':note,'mode':MODE,'errors':errors},ensure_ascii=False,indent=2));print(checks)
