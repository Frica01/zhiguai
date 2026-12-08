from harness import launch_browser,load_game
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,os
out=Path(__file__).resolve().parent.parent/'evidence'; url=os.environ.get('ZHIGUAI_TEST_URL','http://127.0.0.1:8765/zhiguai/');checks=[]
with sync_playwright() as p:
 b=launch_browser(p);ctx=b.new_context(viewport={'width':844,'height':390},service_workers='allow');pg=ctx.new_page();load_game(pg);state=pg.evaluate('qa.inspect()');assert state['webgl']==2,state['backend'];checks.append('real WebGL2 context (software renderer allowed)');pg.evaluate('navigator.serviceWorker.ready');pg.wait_for_function('navigator.serviceWorker.controller !== null');checks.append('actual ServiceWorker active/controller');pg.locator('#modalGo').click();pg.locator('#introSkip').click();pg.screenshot(path=str(out/'11-webgl.png'));ctx.set_offline(True);pg.reload();pg.wait_for_function('window.qa');assert pg.evaluate('qa.inspect().webgl')==2;pg.locator('#modalGo').click();pg.locator('#introSkip').click();assert pg.evaluate('qa.inspect().mode')=='playing';checks.append('offline reload and actual start');b.close()
(out/'http-offline-results.json').write_text(json.dumps({'checks':checks,'backend':state['backend'],'webgl':state['webgl'],'note':'CI software WebGL does not establish physical GPU performance'},indent=2));print(checks)
