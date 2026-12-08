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
 page.evaluate('qa.stop()')
 # Confirm the browser actually delivers a resize before testing input release.
 # Preserve the original movement assertion and record a diagnostic even on failure.
 diag=page.evaluate("""() => {
   const snapshot=()=>({width:innerWidth,height:innerHeight,fullscreen:!!document.fullscreenElement,player:qa.inspect().player});
   window.__resizeProbe={before:snapshot(),events:[]};
   window.addEventListener('resize',()=>window.__resizeProbe.events.push(snapshot()));
   return window.__resizeProbe;
 }""")
 try:
  page.evaluate("qa.keys('w',true)")
  before=page.evaluate('qa.inspect().player')
  page.evaluate('qa.step(.05)')
  check('movement active before resize',before!=page.evaluate('qa.inspect().player'))
  page.set_viewport_size({'width':667,'height':375})
  page.wait_for_function('window.__resizeProbe.events.length > 0 && innerWidth === 667 && innerHeight === 375',timeout=5000)
  pos=page.evaluate('qa.inspect().player')
  page.evaluate('qa.step(.05)')
  check('resize releases movement',pos==page.evaluate('qa.inspect().player'))
  check('no page errors',not errors)
 finally:
  diag=page.evaluate("({probe:window.__resizeProbe,after:{width:innerWidth,height:innerHeight,fullscreen:!!document.fullscreenElement,player:qa.inspect().player}})")
  diag['checks']=checks
  diag['errors']=errors
  (out/'mobile-resize-diagnostic.json').write_text(json.dumps(diag,ensure_ascii=False,indent=2))
  print(json.dumps(diag,ensure_ascii=False))
  b.close()
(out/'mobile-results.json').write_text(json.dumps({'checks':checks,'fullscreen_entered':is_full,'fallback':note,'mode':MODE,'errors':errors},ensure_ascii=False,indent=2));print(checks)
