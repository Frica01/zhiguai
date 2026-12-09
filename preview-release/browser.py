"""Actual controlled-browser proof that official SW no longer hijacks /preview/."""
import hashlib,json,pathlib,sys
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8769/zhiguai/'
E=pathlib.Path('preview-evidence');E.mkdir(exist_ok=True)
errors=[];rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
 page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 try:
  page.goto(base,wait_until='load',timeout=60000)
  page.evaluate('navigator.serviceWorker.ready.then(r=>r.scope)')
  page.wait_for_function('!!navigator.serviceWorker.controller',timeout=30000)
  rows.append({'official_controller':page.evaluate('navigator.serviceWorker.controller.scriptURL'),'title':page.title()})
  assert '/zhiguai/sw.js' in rows[-1]['official_controller']
  page.goto(base+'preview/?qa=1',wait_until='load',timeout=60000)
  page.wait_for_function("document.querySelector('iframe')?.contentWindow?.__rebirth",timeout=30000)
  state=page.evaluate("document.querySelector('iframe').contentWindow.__rebirth.inspect()")
  rows.append({'preview_title':page.title(),'version':page.locator('#version').inner_text(),'phase':state['state']['phase'],'mesh':state['mesh'],'controller':page.evaluate('navigator.serviceWorker.controller?.scriptURL')})
  assert state['mesh']==333 and state['state']['phase']==0 and '14807f646d2a' in rows[-1]['version']
  page.screenshot(path=str(E/'fixed-preview-actual.png'))
  assert not errors,errors
  page.goto(base,wait_until='load',timeout=60000)
  assert page.locator('#version').count()==0
  rows.append({'official_return_title':page.title()})
 finally:
  (E/'browser-route.json').write_text(json.dumps({'base':base,'rows':rows,'errors':errors},ensure_ascii=False,indent=2))
  b.close()
