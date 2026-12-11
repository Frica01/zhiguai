import pathlib,json,hashlib,math
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];movement=[]
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),visitor:qa.visitors(),f:qa.festival(),hall:qa.mortuary(),gate:qa.gateArt?qa.gateArt():null})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('J','G','J2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('J' if label=='J2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   rows[label]=[]
   for name,x,z,pitch in [('approach',road(99),89,-.04),('gate',road(99),94,-.10),('close',road(99)-1.8,95.2,-.17)]:
    p.evaluate('a=>qa.camera(...a)',[x,z,0,pitch]);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
    d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
    assert d['p']['elapsed']==0
    if label=='G':
     q=d['gate'];assert q['ready'] and q['count']==19 and q['triangles']==198
     assert all(all(math.isfinite(t) for t in b['min']+b['max']) for b in q['bounds'])
     assert d['p']['meshes']==331 and d['p']['triangles']==157644
   if label=='G':
    p.evaluate('a=>qa.camera(...a)',[road(99),95,0,0]);p.keyboard.down('w')
    for i in range(60):
     p.evaluate('qa.step(1)');d=read(p);movement.append(d)
    p.keyboard.up('w');assert movement[-1]['p']['z']>104
    p.screenshot(path=str(E/'G-through-gate.png'))
   c.close()
  browser.close()
 for i,name in enumerate(('approach','gate','close')):
  a,b,c=[rows[k][i] for k in ('J','G','J2')]
  for k in ('g','v','story','visitor','f','hall'):assert a[k]==b[k]==c[k],k
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('J','G','J2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(d['changed']>150 and d['return_changed']==0 for d in deltas)
 assert not errors,errors
finally:
 (E/'gate-report.json').write_text(json.dumps({'rows':rows,'movement':movement,'deltas':deltas,'errors':errors},indent=2))
