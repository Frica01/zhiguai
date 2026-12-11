import pathlib,json,hashlib,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows=[];captures=[];errors=[];deltas=[];audio=None
old=json.loads(pathlib.Path('_warm/warm-report.json').read_text());floor=json.loads(pathlib.Path('_floor/floor-report.json').read_text())
assert len(old['rows'])==154 and old['captures']==['night','white','home','bat','register'] and not old['errors']
assert len(floor['deltas'])==4 and all(x['return_changed']==0 for x in floor['deltas']) and not floor['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),f:qa.festival(),s:qa.roadStory(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def wait(p,id):
 for i in range(140):
  d=read(p);rows.append(d)
  if d['s']['active']==id and d['s']['visible']:
   assert not p.locator('#hall-clue').is_visible()
   shot(p,'H-'+id);captures.append(id);return d
  step(p,4)
 raise AssertionError((id,read(p)['s']))
def finish(p,id):
 for i in range(80):
  if read(p)['s']['active']!=id:return
  step(p,4)
 raise AssertionError(id)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/H.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
  d=read(p);h=d['h'];hx,hy,hz=h['center'];bound,op=h['extra']['coffins'][1:]
  assert d['p']['meshes']==421 and d['p']['triangles']==167666
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio==old['audio_sha256']
  for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('floor',hx,107,0,.95),('red',bound['x']+.95,106.6,-.34,.30),('ajar',op['x']-.95,106.25,.15,.28)]:
   cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');shot(p,'H-'+name)
   d=read(p);assert d['p']['elapsed']==0
   # Caption queue adds no new geometry, the floor image is compared outside subtitle region.
   a=Image.open(pathlib.Path('_floor')/('L-'+name+'.png')).convert('RGB').crop((0,0,844,270))
   z=Image.open(E/('H-'+name+'.png')).convert('RGB').crop((0,0,844,270))
   delta=sum(1 for q in ImageChops.difference(a,z).getdata() if max(q)>5)
   deltas.append({'view':name,'changed':delta});assert delta==0,(name,delta)
  p.locator('#pause').tap();p.locator('#restart').tap()
  cam(p,road(85),85);step(p,1);wait(p,'night');finish(p,'night')
  cam(p,hx,95);step(p,1);wait(p,'white');finish(p,'white')
  cam(p,hx,106.6);step(p,1);wait(p,'home');finish(p,'home')
  p.wait_for_function('qa.mortuary().extra.scare.audioReady')
  cam(p,op['x']-.95,106.25,.15,.28);p.keyboard.down('w')
  for i in range(30):
   step(p,1);d=read(p)
   if d['h']['extra']['scare']['events']:break
  p.keyboard.up('w');assert d['h']['extra']['scare']['events'][0]['audio']
  d=wait(p,'bat');assert not d['h']['extra']['scare']['active']
  ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
  cam(p,ax,az-1.25,0,.1);p.locator('#hall-inspect').tap();step(p,1);assert p.locator('#hall-clue').is_visible() and not p.locator('#road-story').is_visible()
  cam(p,sx,sz,0,.55);p.locator('#hall-inspect').tap();step(p,1)
  cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap();step(p,1);assert read(p)['h']['registerRead']
  cam(p,hx,106.5);step(p,1);wait(p,'register');finish(p,'register')
  assert captures==old['captures']
  p.locator('#pause').tap();p.locator('#restart').tap();assert not read(p)['s']['history'] and not read(p)['h']['registerRead']
  assert not errors,errors;c.close();b.close()
finally:
 (E/'merge-report.json').write_text(json.dumps({'rows':rows,'captures':captures,'deltas':deltas,'audio_sha256':audio,'errors':errors},ensure_ascii=False,indent=2))
