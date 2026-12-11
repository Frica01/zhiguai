import pathlib,json,hashlib,math,io
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');errors=[];views={};deltas=[];route=[];local=[];wind=[];shots=[];audio=None
r=json.loads(pathlib.Path('_lantern/lantern-report.json').read_text());base=r['rows'];assert len(base)==136 and len(r['timeline'])==320 and not r['errors']
h=json.loads(pathlib.Path('_visual/visual-report.json').read_text())['rows']['Z'][0]['state']['hall']
old=json.loads(pathlib.Path('_hall/hall-report.json').read_text());assert len(old['rows'])==135 and not old['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),visitor:qa.visitors(),story:qa.roadStory(),a:qa.ambience(),f:qa.festival(),hall:qa.mortuary?qa.mortuary():null})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')));shots.append(n)
def turn(p,delta):
 dx=delta/.0033
 if abs(dx)<.3:return
 p.mouse.move(420,160);p.mouse.down();p.mouse.move(420+dx,160);p.mouse.up()
def context(browser,label):
 c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
 p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/'+('L' if label=='L2' else label)+'.html',wait_until='load')
 p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
 p.locator('#start').tap();p.evaluate('qa.start()');return c,p
def safe(d):
 x,z=d['p']['x'],d['p']['z'];assert all(not(abs(x-b['x'])<b['w']/2+.27-1e-8 and abs(z-b['z'])<b['d']/2+.27-1e-8) for b in d['hall']['obstacles'])
def go(p,x,z,limit=100):
 p.keyboard.down('w')
 for k in range(limit):
  d=read(p);px,pz=d['p']['x'],d['p']['z']
  if math.hypot(x-px,z-pz)<.45:break
  target=math.atan2(x-px,z-pz);delta=(target-d['p']['yaw']+math.pi)%(2*math.pi)-math.pi
  turn(p,max(-.6,min(.6,delta)));step(p,2);d=read(p);safe(d);local.append(d)
 p.keyboard.up('w');step(p,8);d=read(p);assert math.hypot(d['p']['x']-x,d['p']['z']-z)<.7,(x,z,d['p']);return d
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  # Pick actual ash, half and complete paper positions from the accepted geometry data.
  ground=base[0]['f']['ground'];fixtures=[]
  for kind in (0,1,2,3,4):
   q=min((x for x in ground if x['kind']==kind and 92<x['z']<97),key=lambda x:abs(x['x']-road(99)))
   fixtures.append((kind,q['x'],q['z']-.85))
  for label in ('L','P','L2'):
   c,p=context(browser,label);d=read(p);assert d['f']['ground']==ground and d['f']['meshCount']==109 and d['f']['triangles']==7880
   views[label]=[]
   for kind,x,z in fixtures:
    cam(p,x,z,0,1.10);p.evaluate('()=>{for(let i=0;i<5;i++)qa.render()}')
    shot(p,f'{label}-paper-{kind}');views[label].append(read(p))
   c.close()
  def image(label,k):return Image.open(E/f'{label}-paper-{k}.png').convert('RGB').crop((245,65,599,315))
  for k,_,_ in fixtures:
   a,b,c=image('L',k),image('P',k),image('L2',k)
   diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
   deltas.append({'kind':k,'changed':diff(a,b),'return_changed':diff(a,c)})
  assert all(d['changed']>100 and d['changed']>d['return_changed']*2 for d in deltas),deltas
  c,p=context(browser,'F');d=read(p);assert d['p']['meshes']==311 and d['p']['triangles']==156752
  assert d['hall']['bounds']==h['bounds'] and d['hall']['obstacles']==h['obstacles'] and d['hall']['materials']==h['materials']
  assert d['f']['ground']==ground and d['f']['meshCount']==109 and d['f']['triangles']==7880
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
  assert audio==r['audio_sha256']==old['audio_sha256']
  # New combination requires one natural journey; no repeat of the 320-state independent wind or 135-state hall tests.
  p.keyboard.down('w')
  for k in range(170):
   d=read(p);x,z=d['p']['x'],d['p']['z']
   if z>=95:break
   target=math.atan2(road(z+5)-x,5);delta=(target-d['p']['yaw']+math.pi)%(2*math.pi)-math.pi
   turn(p,max(-.6,min(.6,delta)));step(p,4);d=read(p);route.append(d)
   a=base[k];assert all(d['p'][k]==a['p'][k] for k in ('x','z','yaw','pitch','steps'))
   assert all(d[k]==a[k] for k in ('g','v','visitor'))
   assert all(d['story'][k]==a['story'][k] for k in ('active','queue','gate','visible','text','remaining'))
   assert not d['hall']['observed'] and (d['p']['meshes'],d['p']['triangles'])==(311,156752)
  p.keyboard.up('w');step(p,8);assert len(route)==136 and read(p)['story']['gate']
  shot(p,'F-gate')
  hx,hy,hz=h['center'];ax,ay,az=h['tablet']
  go(p,hx,104.7);shot(p,'F-hall-entry')
  go(p,hx,107.0);go(p,ax,108.8);d=go(p,ax,az-1.25)
  assert d['hall']['near'] and p.locator('#hall-inspect').is_visible()
  p.locator('#hall-inspect').tap();d=read(p);assert d['hall']['observed'] and p.locator('#hall-clue').is_visible();shot(p,'F-tablet-clue')
  if p.locator('#road-story').is_visible():
   a,b=p.locator('#road-story').bounding_box(),p.locator('#hall-clue').bounding_box();assert a['y']>=b['y']+b['height'] or b['y']>=a['y']+a['height']
  # Same original known coffin approach and collision fixture, shorter integration probe.
  cx,cy,cz=h['coffin'];cam(p,cx,106.5,0,.13);p.keyboard.down('w')
  for i in range(25):
   step(p,1);d=read(p);safe(d);local.append(d)
  p.keyboard.up('w');step(p,8);d=read(p);assert 107.3<d['p']['z']<cz-1.12-.26;shot(p,'F-coffin')
  # Local wind coexistence, bounded time until a real burst (original 320-sample evidence retained).
  cam(p,road(99),95,0,0)
  for k in range(110):
   step(p,4);d=read(p);f=d['f'];wind.append({'active':f['active'],'bursts':f['bursts'],'white':f['white'],'red':f['red']})
   assert 0<=f['active']<=24 and d['hall']['observed']
   if f['active']>=14:shot(p,'F-paper-gust');break
  assert max(q['active'] for q in wind)>=14
  p.locator('#pause').tap();before=read(p);step(p,20);after=read(p);assert before['f']==after['f'] and before['hall']==after['hall'] and before['p']['elapsed']==after['p']['elapsed']
  p.locator('#restart').tap();d=read(p);assert d['p']['z']==0 and not d['hall']['observed'] and not d['story']['history'] and not d['f']['active'] and not d['f']['bursts']
  assert not errors,errors
  c.close();browser.close()
finally:
 (E/'integration-report.json').write_text(json.dumps({'views':views,'deltas':deltas,'route':route,'local':local,'wind':wind,'shots':shots,'audio_sha256':audio,'errors':errors,'scope':'material A/B/A, new merged natural route and targeted physical hall/air coexistence; actual visual adoption pending'},indent=2))
