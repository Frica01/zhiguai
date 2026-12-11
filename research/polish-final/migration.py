import pathlib,json,hashlib,shutil,time,urllib.request
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');B=json.loads((E/'build.json').read_text())
report={'rows':[],'errors':[],'lifecycle':[],'origin':{},'offline':{}}
url='http://127.0.0.1:8769/live/preview/night-road/'
sha=lambda x:hashlib.sha256(x).hexdigest()
def origin():
 return {n:sha(urllib.request.urlopen(url+n,timeout=10).read()) for n in ('index.html','sw.js')}
def snapshot(p):
 return p.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();const names=(await caches.keys()).filter(k=>k.startsWith('zhiguai-night-road:'+r.scope+':')).sort();const entries=[];for(const name of names){const response=await caches.match(new URL('index.html',r.scope).href,{cacheName:name});const bytes=response?await response.arrayBuffer():null;entries.push({name,sha:bytes?Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join(''):null});}return {scope:r.scope,active:r.active?.state||null,installing:r.installing?.state||null,waiting:r.waiting?.state||null,controller:navigator.serviceWorker.controller?.state||null,entries,events:window.__migrationEvents||[]};}""")
def wait_version(p,expected):
 deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  d=snapshot(p);report['lifecycle'].append(d)
  entries=d['entries']
  if len(entries)==1 and entries[0]['name'].endswith(':'+expected) and entries[0]['sha']==expected and d['active']=='activated' and d['controller']=='activated' and not d['installing'] and not d['waiting']:
   # Only inspect the one verified active cache after activation; never open a cache during deletion.
   keys=p.evaluate("""async name=>{if(!(await caches.has(name)))return null;const c=await caches.open(name);return (await c.keys()).map(k=>k.url)}""",entries[0]['name'])
   assert keys==[url+'index.html'],keys
   entries[0]['keys']=keys
   return d
  p.wait_for_timeout(250)
 raise AssertionError(('cache migration not complete',report['lifecycle'][-1]))
def ready(p):p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='allow')
  p=c.new_page();p.on('pageerror',lambda e:report['errors'].append(str(e)))
  report['origin']['old']=origin();assert report['origin']['old']=={'index.html':B['V'],'sw.js':B['previous_sw']}
  p.goto(url);ready(p);p.wait_for_function("qa.offline()==='ready'")
  report['offline']['old']=wait_version(p,B['V']);assert not p.evaluate('!!qa.paperSet')
  p.evaluate("""async()=>{await (await caches.open('unrelated-polish-sentinel')).put('/sentinel',new Response('kept'));window.__migrationEvents=[];const r=await navigator.serviceWorker.getRegistration();const log=(name,worker)=>window.__migrationEvents.push({event:name,state:worker?.state||null});r.addEventListener('updatefound',()=>{const w=r.installing;log('updatefound',w);w?.addEventListener('statechange',()=>log('statechange',w));});navigator.serviceWorker.addEventListener('controllerchange',()=>log('controllerchange',navigator.serviceWorker.controller));}""")
  for f in ('index.html','sw.js'):
   dst=E/'live/preview/night-road'/f;tmp=dst.with_suffix('.next');shutil.copyfile(E/'site/preview/night-road'/f,tmp);tmp.replace(dst)
  report['origin']['new']=origin();assert report['origin']['new']=={'index.html':B['C'],'sw.js':B['sw']}
  p.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update()}")
  report['offline']['new']=wait_version(p,B['C'])
  assert report['offline']['new']['entries'][0]['name']!=report['offline']['old']['entries'][0]['name']
  assert any(e['event']=='controllerchange' for e in report['offline']['new']['events'])
  # Shut down the actual test origin, rather than emulate offline via CDP on a fresh target.
  # Keep same browser and registration; no live HTTP fallback is possible.
  q=c.new_page();q.on('pageerror',lambda e:report['errors'].append(str(e)))
  import os,signal
  os.kill(int(pathlib.Path('/tmp/polish-origin.pid').read_text()),signal.SIGTERM)
  for _ in range(30):
   try:urllib.request.urlopen(url+'index.html',timeout=1).close()
   except OSError:break
   time.sleep(.1)
  else:raise AssertionError('origin still reachable')
  report['origin']['stopped']=True
  response=q.goto(url+'index.html',wait_until='commit',timeout=30000);assert response and response.ok and response.from_service_worker
  report['offline']['response_committed']=True
  # The 13MB response exceeds the inspector resource buffer; hash the actual
  # executing script nodes, in addition to the whole cache body already verified.
  ready(q)
  import re
  exact_scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>',(E/'C.html').read_text(),flags=re.I)
  expected=[sha(x.encode()) for x in exact_scripts]
  actual=q.evaluate("""async()=>Promise.all([...document.scripts].map(async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s.textContent))),v=>v.toString(16).padStart(2,'0')).join('')))""")
  report['offline']['expected_scripts']=expected;report['offline']['actual_scripts']=actual
  assert len(expected)==2 and actual==expected
  report['offline']['from_service_worker']=response.from_service_worker
  q.locator('#start').tap();q.evaluate('qa.start()');q.wait_for_function('qa.mortuary().extra.scare.audioReady')
  d=q.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),n:qa.near(),h:qa.mortuary()})');report['rows'].append(d)
  assert d['p']['running'] and d['p']['meshes']==518 and d['p']['triangles']==171991 and len(d['set']['records'])==2 and len(d['h']['extra']['coffins'])==6 and len(d['h']['altar']['oilLamps'])==2
  q.evaluate("qa.key('w',true);qa.step(15);qa.key('w',false)");assert q.evaluate('qa.inspect().z')>.1
  q.screenshot(path=str(E/'C-offline-updated.png'))
  report['offline']['sentinel']=q.evaluate("async()=>await (await (await caches.open('unrelated-polish-sentinel')).match('/sentinel')).text()");assert report['offline']['sentinel']=='kept'
  report['offline']['from_service_worker']=response.from_service_worker
  report['offline']['after_restart']=snapshot(q)
  assert report['offline']['after_restart']['entries'][0]['sha']==B['C']
  assert not report['errors'];c.close();b.close()
finally:
 (E/'migration-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
