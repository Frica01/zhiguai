import pathlib,json,hashlib,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];offline={};checks=[]
old=json.loads(pathlib.Path('_base/mobile-final-report.json').read_text());assert not old['errors'] and len(old['journey'])==12
build=json.loads((E/'runtime-build.json').read_text())
def read(p):return p.evaluate('()=>({p:qa.inspect(),m:qa.mobile(),q:qa.quality(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival(),offline:qa.offline()})')
def record(p,n):d=read(p);rows.append({'name':n,**d});return d
def ready(p):p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
def bounds(d):assert d['q']['pixels']<=(800000 if d['q']['choice']=='smooth' else 2000000)+4000
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='allow')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  url='http://127.0.0.1:8769/preview/night-road/'
  p.goto(url,wait_until='load');ready(p);p.wait_for_function("qa.offline()==='ready'",timeout=60000)
  d=record(p,'online-ready');assert d['q']['choice']=='auto' and abs(d['q']['ratio']-1.5)<1e-8;bounds(d)
  offline['cache']=p.evaluate("""async()=>{const names=await caches.keys();const name=names.find(k=>k.startsWith('zhiguai-night-road:'));const c=await caches.open(name);const keys=await c.keys();const a=await (await c.match(keys[0])).arrayBuffer();return {names,scope:(await navigator.serviceWorker.getRegistration()).scope,keys:keys.map(x=>x.url),sha:Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),v=>v.toString(16).padStart(2,'0')).join('')}}""")
  assert offline['cache']['scope']==url and offline['cache']['keys']==[url+'index.html'] and offline['cache']['sha']==build['V']
  p.evaluate("async()=>{await (await caches.open('unrelated-sentinel')).put('/sentinel',new Response('kept'))}")
  p.locator('#start').tap();p.evaluate('qa.start()')
  for _ in range(6):p.evaluate("qa.qualityProbe(Array(60).fill(55),4600)")
  d=record(p,'slow-policy');assert d['q']['auto']==.75 and d['q']['ratio']==.75;bounds(d)
  for _ in range(6):p.evaluate("qa.qualityProbe(Array(60).fill(16),4600)")
  d=record(p,'recovery-policy');assert d['q']['auto']==1.5 and d['q']['ratio']==1.5;bounds(d)
  # Real policy pixel sizes and identical scene/plot; supplied intervals are not GPU performance results.
  p.evaluate('qa.camera(0,0,0,0)');p.screenshot(path=str(E/'V-high-auto.png'))
  p.locator('#pause').tap();p.locator('#quality').tap();d=record(p,'smooth');assert d['q']['choice']=='smooth' and abs(d['q']['ratio']-.85)<1e-8;bounds(d)
  p.locator('#resume').tap();p.screenshot(path=str(E/'V-smooth.png'))
  p.locator('#pause').tap();p.locator('#quality').tap();d=record(p,'high');assert d['q']['choice']=='high' and d['q']['ratio']==1.5;bounds(d);p.locator('#resume').tap()
  p.set_viewport_size({'width':1366,'height':1024});p.wait_for_timeout(750);d=record(p,'pixel-cap');bounds(d);assert d['q']['ratio']<1.5
  p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(750);p.locator('#direction').tap();p.wait_for_timeout(750);d=record(p,'rotated-quality');bounds(d);assert abs(d['m']['rotation'])==90 and d['q']['width']>d['q']['height']
  p.screenshot(path=str(E/'V-rotated.png'))
  # Real offline navigation, not a cached screenshot. No network after this point.
  c.set_offline(True);p.goto(url+'index.html',wait_until='load');ready(p);p.locator('#start').tap();p.evaluate('qa.start()');d=record(p,'offline-start');p.screenshot(path=str(E/'V-offline.png'))
  assert d['p']['running'] and d['h']['altar']['image']['ready'] and len(d['h']['extra']['coffins'])==6 and len(d['h']['altar']['oilLamps'])==2
  p.evaluate("qa.key('w',true);qa.step(15);qa.key('w',false)");assert read(p)['p']['z']>.1
  offline['sentinel']=p.evaluate("async()=>await (await (await caches.open('unrelated-sentinel')).match('/sentinel')).text()");assert offline['sentinel']=='kept'
  assert p.evaluate("navigator.serviceWorker.controller.scriptURL").startswith(url+'sw.js')
  # A sibling scope is not controlled by the night-road worker.
  c.set_offline(False);other=c.new_page();other.goto('http://127.0.0.1:8769/sibling.html');assert not other.evaluate("!!navigator.serviceWorker.controller");other.close()
  for d in rows:
   assert d['p']['meshes']==513 and d['p']['triangles']==171750
  assert hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  assert not errors,errors;c.close();b.close()
finally:
 (E/'runtime-report.json').write_text(json.dumps({'rows':rows,'offline':offline,'errors':errors,'scope':'actual Chromium shell cache/offline reload and rendering dimensions; injected frame intervals test policy only; no device FPS claim'},ensure_ascii=False,indent=2))
