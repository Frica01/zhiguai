import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];orders=[];shots=[];audio=None
base=json.loads(pathlib.Path('_base/integration-report.json').read_text())
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),f:qa.festival(),hall:qa.mortuary()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')));shots.append(n)
def reset(p):p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert not d['hall']['observed'] and not d['hall']['sealObserved'] and not d['hall']['linked'] and not d['f']['bursts'] and d['p']['z']==0
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/S.html',wait_until='load')
  p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()')
  d=read(p);h=d['hall'];assert d['p']['meshes']==312 and d['p']['triangles']==156754 and h['meshes']==31 and h['triangles']==352
  assert h['obstacles']==base['route'][0]['hall']['obstacles'] and h['bounds'][:-1]==base['route'][0]['hall']['bounds']
  assert abs(h['seal']['center'][1]-h['seal']['lidY']-.008)<1e-8 and h['seal']['ready']
  assert not p.locator('#hall-inspect').is_visible()
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio==base['audio_sha256']
  ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
  for order in [('tablet','seal'),('seal','tablet')]:
   for i,t in enumerate(order):
    if t=='tablet':cam(p,ax,az-1.25,0,.10)
    else:cam(p,sx,sz,0,.55)
    d=read(p);assert d['hall']['target']==t and p.locator('#hall-inspect').is_visible()
    assert p.locator('#hall-inspect').inner_text()==('查看牌位' if t=='tablet' else '查看封条')
    p.locator('#hall-inspect').tap();d=read(p);rows.append(d);assert d['hall']['linked']==(i==1)
    assert p.locator('#hall-clue').is_visible();shot(p,'-'.join(order)+'-'+t)
    p.locator('#pause').tap();assert not p.locator('#hall-clue').is_visible();before=read(p);step(p,10);assert before==read(p)
    p.locator('#resume').tap();assert p.locator('#hall-clue').is_visible()
   assert read(p)['hall']['observed'] and read(p)['hall']['sealObserved'] and read(p)['hall']['linked']
   cam(p,0,0);assert not p.locator('#hall-inspect').is_visible() and not p.locator('#hall-clue').is_visible() and read(p)['hall']['linked']
   orders.append(order);reset(p)
  assert not errors,errors;c.close();b.close()
finally:
 (E/'seal-report.json').write_text(json.dumps({'rows':rows,'orders':orders,'shots':shots,'audio_sha256':audio,'errors':errors,'scope':'targeted independent two-order clue probe; existing natural journey retained'},indent=2))
