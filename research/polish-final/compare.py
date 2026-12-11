import pathlib,json,math,hashlib,shutil
from playwright.sync_api import sync_playwright
from PIL import Image
E=pathlib.Path('evidence');rows=[];errors=[];offline={};vis=[]
build=json.loads((E/'build.json').read_text());old=json.loads(pathlib.Path('_arms/report.json').read_text());paper=json.loads(pathlib.Path('_paper/report.json').read_text());pos=paper['placement']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),s:qa.roadStory(),h:qa.mortuary(),n:qa.near?.(),set:qa.paperSet?.(),m:qa.mobile(),q:qa.quality()})')
def ready(p):p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
def audio_ready(p):p.wait_for_function('qa.mortuary().extra.scare.audioReady')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def score(n):
 im=Image.open(E/(n+'.png')).convert('RGB');w,h=im.size
 return sum(b>r+9 and g>r+5 and b>40 for r,g,b in im.crop((int(.18*w),int(.63*h),int(.82*w),int(.97*h))).getdata())
def state(p,n):d=read(p);rows.append({'name':n,**d});return d
def path(z):return 6*math.sin(.041*z)+3*math.sin(.083*z)
def cached(p):
 return p.evaluate("""async()=>{const names=(await caches.keys()).filter(k=>k.startsWith('zhiguai-night-road:'));const c=await caches.open(names[0]);const keys=await c.keys();const bytes=await (await c.match(keys[0])).arrayBuffer();return {names,keys:keys.map(k=>k.url),sha:Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('')}}""")
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8769/C.html');ready(p);p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();audio_ready(p)
  cam(p,0,0);shot(p,'C-first-idle');assert score('C-first-idle')>=20000
  d=state(p,'first-idle');assert d['set']==pos and d['p']['meshes']==518 and d['p']['triangles']==171991
  p.evaluate("qa.key('w',true)")
  for i in range(16):
   p.evaluate('qa.step(1)');d=state(p,'first-'+str(i));q=old['rows']['first'][i]
   assert d['g']==q['g'] and d['n']==q['n'] and d['s']==q['s']
   for key in ('x','z','y','yaw','pitch','steps'):assert d['p'][key]==q['p'][key],key
   if i in (2,5,7):shot(p,'C-first-'+str(i));assert score('C-first-'+str(i))>=15000
  p.evaluate("qa.key('w',false)")
  p.locator('#pause').tap();p.locator('#restart').tap();audio_ready(p);p.locator('#perspective').tap();cam(p,0,0);shot(p,'C-third-idle')
  p.evaluate("qa.key('w',true)")
  for i in range(8):
   p.evaluate('qa.step(1)');d=state(p,'third-'+str(i));q=old['rows']['third'][i]
   assert d['g']==q['g'] and d['v']==q['v']
   for key in ('x','z','y','yaw','pitch','steps'):assert d['p'][key]==q['p'][key]
  p.evaluate("qa.key('w',false)");p.locator('#perspective').tap();p.locator('#pause').tap();p.locator('#restart').tap();audio_ready(p)
  boy=pos['boy'];girl,horse=pos['records']
  for i,(name,tx,tz,delta) in enumerate([('group',boy['x'],boy['z'],-2.8),('girl',girl['x'],girl['z'],-1.8),('horse',horse['x'],horse['z'],-1.8),('passing',boy['x'],boy['z'],1.3)]):
   zz=tz+delta;xx=path(zz);cam(p,xx,zz,math.atan2(tx-xx,tz-zz),.06);d=state(p,name);shot(p,'C-'+name)
   q=paper['rows']['P'][i];assert d['set']==pos and d['h']==q['h'] and d['s']==q['s']
  # Existing shrine is unchanged and audio PCM matches before.
  hx,hy,hz=d['h']['center'];cam(p,hx,106.8,0,-.04);d=state(p,'hall');shot(p,'C-hall')
  assert len(d['h']['extra']['coffins'])==6 and len(d['h']['altar']['oilLamps'])==2 and d['h']['altar']['image']['ready']
  assert hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  assert all(r['p']['triangles']==171991 and r['p']['meshes']==518 for r in rows);c.close()
  # Actual old -> new SW update at the same URL and scope; then warm offline reload.
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='allow');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));url='http://127.0.0.1:8769/live/preview/night-road/'
  p.goto(url);ready(p);p.wait_for_function("qa.offline()==='ready'");offline['old']=cached(p);assert offline['old']['sha']==build['V']
  p.evaluate("async()=>await (await caches.open('unrelated-polish-sentinel')).put('/sentinel',new Response('kept'))")
  for f in ('index.html','sw.js'):
   dst=E/'live/preview/night-road'/f;tmp=dst.with_suffix('.next');shutil.copyfile(E/'site/preview/night-road'/f,tmp);tmp.replace(dst)
  p.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update()}")
  p.wait_for_function("""async hash=>{const keys=(await caches.keys()).filter(k=>k.startsWith('zhiguai-night-road:'));return keys.length===1&&keys[0].endsWith(hash)&&!!navigator.serviceWorker.controller}""",arg=build['C'],timeout=60000)
  offline['new']=cached(p);assert offline['new']['sha']==build['C'] and offline['new']['names']!=offline['old']['names']
  c.set_offline(True);p.goto(url+'index.html');ready(p);p.locator('#start').tap();p.evaluate('qa.start()');audio_ready(p);d=state(p,'offline-updated');assert d['set']==pos and d['p']['running'];shot(p,'C-offline')
  offline['sentinel']=p.evaluate("async()=>await (await (await caches.open('unrelated-polish-sentinel')).match('/sentinel')).text()");assert offline['sentinel']=='kept'
  assert not errors,errors;c.close();b.close()
finally:
 (E/'report.json').write_text(json.dumps({'rows':rows,'offline':offline,'errors':errors,'scope':'targeted joint integration; actual old/new scoped SW migration and offline reload; software Chromium not physical device'},ensure_ascii=False))
