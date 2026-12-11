import pathlib,hashlib,json
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
P=pathlib.Path('_verified')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'U.html')=='840946a51325e819429e66dda69b3e4ac48112aea1555fc21e22dcb895d0447d'
r=json.loads((P/'merge-report.json').read_text())
assert len(r['rows'])==136 and len(r['wind'])==16 and not r['errors']
assert r['captures']==['lamp','shrine','guest','gate'] and len(r['fonts'])==4
assert all(any('CJK' in f['familyName'] and f['glyphCount']>0 for f in d['fonts']) for d in r['fonts'])
assert r['audio_sha256']=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
errors=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 context=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
 page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8769/U.html',wait_until='load')
 page.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
 page.locator('#start').tap();page.evaluate('qa.start()')
 page.evaluate('qa.step(4)')
 # Same dictionary-loop pattern, but distinct browser reference.
 for a,b in zip(r['rows'][:2],r['rows'][1:3]):assert isinstance(b,dict)
 context.close();assert page.is_closed() and len(browser.contexts)==0
 browser.close();assert not browser.is_connected()
 assert not errors
(E/'cleanup.json').write_text(json.dumps({'candidate':sha(P/'U.html'),'reused_run':48712228999,'reused_artifact':16485633401,'context_closed':True,'browser_disconnected':True,'errors':errors,'scope':'targeted lifecycle closure, no rerun of 136-state natural route'}))
