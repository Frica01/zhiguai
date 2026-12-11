import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];captures=[];errors=[];walk=[];audio=None
old=json.loads(pathlib.Path('_base/final-report.json').read_text());assert not old['errors'] and len(old['flight'])==41
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),f:qa.festival(),s:qa.roadStory(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def collect(p):
 d=read(p);rows.append(d)
 if d['s']['visible'] and d['s']['active'] in ('night','white','home','bat','register') and d['s']['active'] not in captures:
  id=d['s']['active'];assert d['s']['speaker']==('旁白' if id in ('night','register') else '小僵尸')
  assert p.locator('#road-story').inner_text()==d['s']['text'] and not p.locator('#hall-clue').is_visible()
  box=p.locator('#road-story').bounding_box();assert box['x']>=0 and box['y']>=0 and box['x']+box['width']<=844 and box['y']+box['height']<=390
  shot(p,id);captures.append(id)
 return d
def wait_for(p,id,limit=140):
 for i in range(limit):
  d=collect(p)
  if d['s']['active']==id and d['s']['visible']:return d
  step(p,4)
 raise AssertionError((id,read(p)['s']))
def finish(p,id):
 for i in range(80):
  if read(p)['s']['active']!=id:return
  step(p,4);collect(p)
 raise AssertionError(id)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/W.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
  d=read(p);assert d['p']['meshes']==421 and d['p']['triangles']==167666 and not d['s']['history']
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  # Natural movement from just before the lantern approach, then hold each context for reading.
  cam(p,road(82.5),82.5);p.keyboard.down('w')
  for i in range(30):
   step(p,2);d=collect(p);walk.append(d['p'])
   if d['s']['active']=='night':break
  p.keyboard.up('w');assert d['s']['active']=='night' and d['p']['z']>=84
  p.locator('#pause').tap();before=read(p)['s'];assert not p.locator('#road-story').is_visible()
  step(p,20);assert read(p)['s']==before
  p.locator('#resume').tap();assert p.locator('#road-story').is_visible()
  finish(p,'night')
  hx,hy,hz=d['h']['center'];cam(p,hx,94.5);step(p,1);d=collect(p)
  assert any(x['id']=='gate' for x in d['s']['history'])
  wait_for(p,'white');finish(p,'white')
  cam(p,hx,106.6);step(p,1);wait_for(p,'home');finish(p,'home')
  # Existing bat is triggered by actual forward movement; response must wait for its exit.
  op=read(p)['h']['extra']['coffins'][2];p.wait_for_function('qa.mortuary().extra.scare.audioReady')
  cam(p,op['x']-.95,106.25,.15,.28);p.keyboard.down('w')
  for i in range(30):
   step(p,1);d=collect(p)
   if d['h']['extra']['scare']['events']:break
  p.keyboard.up('w');assert len(d['h']['extra']['scare']['events'])==1 and d['h']['extra']['scare']['events'][0]['audio']
  assert not any(x['id']=='bat' for x in d['s']['history'])
  d=wait_for(p,'bat');assert not d['h']['extra']['scare']['active']
  ev=d['h']['extra']['scare']['events'][0];assert next(x for x in d['s']['history'] if x['id']=='bat')['time']-ev['at']>=1.9
  # Open actual plot clues while the new caption is active: no simultaneous new caption.
  h=d['h'];ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
  cam(p,ax,az-1.25,0,.1);p.locator('#hall-inspect').tap();step(p,1);assert p.locator('#hall-clue').is_visible() and not p.locator('#road-story').is_visible()
  hidden=read(p)['s']['remaining'];step(p,12);assert read(p)['s']['remaining']==hidden
  cam(p,sx,sz,0,.55);p.locator('#hall-inspect').tap();step(p,1);assert read(p)['h']['linked']
  cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap();step(p,1);assert read(p)['h']['registerRead']
  assert not any(x['id']=='register' for x in read(p)['s']['history'])
  cam(p,hx,106.5);step(p,1);wait_for(p,'register');finish(p,'register')
  for x,z in [(hx,85),(hx,96),(hx,106.5),(op['x']-.95,106.7)]:
   cam(p,x,z);step(p,10);collect(p)
  d=read(p);ids=[e['id'] for e in d['s']['history']]
  assert all(ids.count(k)==1 for k in ('night','gate','white','home','bat','register')),ids
  assert captures==['night','white','home','bat','register'],captures
  p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert not d['s']['history'] and not d['h']['registerRead'] and not d['h']['extra']['scare']['events']
  assert not errors,errors;c.close();b.close()
finally:
 (E/'warm-report.json').write_text(json.dumps({'rows':rows,'captures':captures,'walk':walk,'audio_sha256':audio,'errors':errors},ensure_ascii=False,indent=2))
