import pathlib,json,hashlib,re,time,os,signal,urllib.request
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');B=json.loads((E/'build.json').read_text());url='http://127.0.0.1:8769/live/preview/night-road/'
sha=lambda x:hashlib.sha256(x).hexdigest()
scripts=[sha(x.encode()) for x in re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',(E/'live/preview/night-road/index.html').read_text(),flags=re.I)]
assert len(scripts)==2
r={'events':[],'samples':[],'errors':[],'expected_scripts':scripts}
import base64,struct,hashlib
def frame(p,name):
 data=p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}")
 assert data.startswith('data:image/png;base64,')
 raw=base64.b64decode(data.split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 width,height=struct.unpack('>II',raw[16:24]);assert width>0 and height>0
 (E/(name+'.png')).write_bytes(raw)
 return {'sha256':hashlib.sha256(raw).hexdigest(),'width':width,'height':height,'bytes':len(raw),'source':'rendered WebGL canvas'}
def bind(p,label):
 p.on('console',lambda m:r['events'].append({'page':label,'console':m.type,'text':m.text[:500]}))
 p.on('pageerror',lambda e:r['errors'].append({'page':label,'error':str(e)}))
 p.on('requestfailed',lambda req:r['events'].append({'page':label,'failed':req.url[:150],'reason':req.failure}))
 p.on('response',lambda res:r['events'].append({'page':label,'response':res.url[:150],'status':res.status,'sw':res.from_service_worker}) if res.request.is_navigation_request() else None)
def cache(p):
 return p.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();const keys=(await caches.keys()).filter(k=>k.startsWith('zhiguai-night-road:'+r.scope+':'));const a=[];for(const k of keys){const res=await caches.match(new URL('index.html',r.scope).href,{cacheName:k});const bytes=res?await res.arrayBuffer():null;a.push({name:k,sha:bytes?Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join(''):null});}return {active:r.active?.state,controller:navigator.serviceWorker.controller?.state,entries:a};}""")
def snap(p):
 return p.evaluate("""()=>({document:document.readyState,scriptLengths:[...document.scripts].map(s=>s.textContent.length),babylon:typeof BABYLON,qa:!!window.qa,loading:document.getElementById('loading')?.hidden,loadingText:document.getElementById('loading')?.textContent,texture:window.qa?.perspective()?.l2?.textureLoaded,altar:window.qa?.mortuary()?.altar?.image?.ready,offline:window.qa?.offline(),canvas:!!document.getElementById('view'),visibility:document.visibilityState})""")
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='allow')
  p=c.new_page();bind(p,'warm');p.goto(url)
  p.wait_for_function("!!window.qa && qa.offline()==='ready' && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready")
  p.wait_for_function('qa.loading().ready');p.locator('#start').tap();p.wait_for_function('qa.nightScore().ready');r['warm_score']=p.evaluate('qa.nightScore()');r['warm']=snap(p);r['cache']=cache(p);assert len(r['cache']['entries'])==1 and r['cache']['entries'][0]['sha']==B['C'] and r['cache']['controller']=='activated'
  p.evaluate("async()=>await (await caches.open('unrelated-polish-sentinel')).put('/sentinel',new Response('kept'))")
  # No migration replay. Free the old page/GPU before opening a fresh navigation.
  p.close();q=c.new_page();bind(q,'offline')
  os.kill(int(pathlib.Path('/tmp/polish-origin.pid').read_text()),signal.SIGTERM)
  for _ in range(30):
   try:urllib.request.urlopen(url+'index.html',timeout=1).close()
   except OSError:break
   time.sleep(.1)
  else:raise AssertionError('origin still reachable')
  r['origin_stopped']=True
  response=q.goto(url+'index.html',wait_until='commit',timeout=30000);r['response']={'status':response.status,'sw':response.from_service_worker}
  assert response.ok and response.from_service_worker
  for i in range(30):
   try:d=snap(q);r['samples'].append(d)
   except Exception as e:r['samples'].append({'probe_error':str(e)[:300]});d={}
   if d.get('qa') and d.get('texture') and d.get('altar'):break
   q.wait_for_timeout(1000)
  else:
   q.screenshot(path=str(E/'offline-failure.png'),timeout=10000)
   raise AssertionError(('offline initialization not ready',r['samples'][-1]))
  actual=q.evaluate("""async()=>Promise.all([...document.scripts].map(async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s.textContent))),v=>v.toString(16).padStart(2,'0')).join('')))""");r['actual_scripts']=actual;assert actual==scripts
  q.wait_for_function('qa.loading().ready');q.locator('#start').tap();q.evaluate('qa.start()');q.wait_for_function('qa.mortuary().extra.scare.audioReady')
  q.evaluate("qa.key('w',true);qa.step(15);qa.key('w',false)")
  q.wait_for_function('qa.nightScore().ready');r['offline_score']=q.evaluate('qa.nightScore()');assert abs(r['offline_score']['duration']-36)<=1/24000 and r['offline_score']['starts']==1 and r['offline_score']['context']=='running',r['offline_score']
  q.wait_for_function('qa.suona().ready');r['offline_suona']=q.evaluate('qa.suona()');assert abs(r['offline_suona']['duration']-6)<=1/24000 and r['offline_suona']['starts']==0
  h=q.evaluate("qa.paperSet().records.find(p=>p.kind==='horse')");a=h['ang']+.55
  import math
  q.evaluate('a=>qa.camera(...a)',[h['x']+2.6*math.cos(a),h['z']-2.6*math.sin(a),0,.12])
  for i in range(110):
   q.evaluate('qa.step(1)')
   if q.evaluate('qa.suona().starts')==1:break
  r['offline_suona_play']=q.evaluate('qa.suona()');assert r['offline_suona_play']['starts']==1 and r['offline_suona_play']['playing']
  r['state']=q.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary()})');assert r['state']['p']['running'] and r['state']['p']['z']>.1 and r['state']['p']['triangles']==157116
  assert len(r['state']['set']['records'])==2 and r['state']['set']['triangles']>=580 and len(r['state']['h']['extra']['coffins'])==6 and len(r['state']['h']['altar']['oilLamps'])==2
  r['after']=cache(q);assert len(r['after']['entries'])==1 and r['after']['entries'][0]['sha']==B['C']
  r['sentinel']=q.evaluate("async()=>await (await (await caches.open('unrelated-polish-sentinel')).match('/sentinel')).text()");assert r['sentinel']=='kept'
  r['offlineFrame']=frame(q,'offline-fresh')
  q.locator('#pause').tap();q.wait_for_function("qa.nightScore().context==='suspended'");q.locator('#hero-info').tap()
  q.wait_for_function('qa.heroBook().image.ready');r['offlineHero']=q.evaluate('qa.heroBook()')
  assert r['offlineHero']['open'] and r['offlineHero']['mode']=='first' and q.locator('#perspective').count()==0
  r['offlineHeroSHA']=q.evaluate("""async()=>{const b=await (await fetch(document.getElementById('hero-photo').src)).arrayBuffer();return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('')}""")
  assert r['offlineHeroSHA']==B['meta']['hero']['portrait_sha']
  q.locator('#hero-close').tap();q.locator('#resume').tap();q.wait_for_function("qa.nightScore().context==='running'")
  hx=q.evaluate('qa.mortuary().center[0]');q.evaluate('a=>qa.camera(...a)',[hx,106.6,math.pi,.05]);q.evaluate('qa.step(2)')
  q.evaluate('a=>qa.camera(...a)',[hx,104.2,math.pi,.05]);q.evaluate('qa.step(65)')
  r['offlineRealm']=q.evaluate('qa.ghostRealm()');r['offlineParade']=q.evaluate('qa.ghostParade()')
  assert r['offlineRealm']['blend']==1 and r['offlineRealm']['moon'] and r['offlineRealm']['hidden']==1 and r['offlineRealm']['wisps']==8
  assert len(r['offlineParade']['figures'])==10 and r['offlineParade']['sign']['ready']
  r['offlineRealmFrame']=frame(q,'offline-realm')
  assert not r['errors']
  c.close();b.close()
finally:
 (E/'offline-diagnostic.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
