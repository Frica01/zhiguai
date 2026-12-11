import pathlib,json,hashlib,math,statistics
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];motion=[]
old=json.loads(pathlib.Path('_base/soft-report.json').read_text());assert len(old['motion'])==16 and not old['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),visitor:qa.visitors(),f:qa.festival(),hall:qa.mortuary()})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('J','M','J2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('J' if label=='J2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   rows[label]=[]
   for name,x,z,pitch in [('approach',road(99),89,-.04),('gate',road(99),94,-.10),('close',road(99)-1.8,95.2,-.17)]:
    p.evaluate('a=>qa.camera(...a)',[x,z,0,pitch]);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
    d=read(p);assert d['p']['elapsed']==0 and d['p']['meshes']==313 and d['p']['triangles']==157448
    for q in d['f']['white']:
     assert abs(q['localMax'][0]-q['localMin'][0]-1.44)<1e-8 and abs(q['localMax'][1]-q['localMin'][1]-.94)<1e-8
    rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
   if label=='M':
    for i in range(16):
     p.evaluate('qa.step(4)');d=read(p);motion.append(d['f']['white'])
     assert all(q['worldMax'][2]<98.73 and q['worldMin'][1]>q['anchor'][1]-1.45 for q in d['f']['white'])
    p.screenshot(path=str(E/'M-sway.png'))
   c.close()
  browser.close()
 for i,name in enumerate(('approach','gate','close')):
  a,b,c=[rows[k][i] for k in ('J','M','J2')]
  for k in ('g','v','story','visitor','hall'):assert a[k]==b[k]==c[k]
  for k in ('red','ground','air','bursts','active','paperColors'):assert a['f'][k]==b['f'][k]==c['f'][k]
  for x,y in zip(a['f']['white'],b['f']['white']):
   for k in ('anchor','rotation','vertices'):assert x[k]==y[k],k
   assert x['localMin'][:2]==y['localMin'][:2] and x['localMax'][:2]==y['localMax'][:2] and abs(y['localMax'][2]-y['localMin'][2]-1.44)<1e-8
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('J','M','J2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(d['changed']>100 and d['return_changed']==0 for d in deltas)
 # Compare luminance distribution inside the bright original lanterns, excluding rims via erosion.
 a,b=[Image.open(E/f'{k}-gate.png').convert('RGB') for k in ('J','M')]
 from PIL import ImageFilter
 mask=Image.new('L',a.size);mask.putdata([255 if min(q)>175 and max(q)-min(q)<45 and 20<=i//a.width<=170 else 0 for i,q in enumerate(a.getdata())]);mask=mask.filter(ImageFilter.MinFilter(7))
 ix=[i for i,m in enumerate(mask.getdata()) if m];assert len(ix)>100
 def stats(im):
  px=list(im.getdata());y=[.2126*px[i][0]+.7152*px[i][1]+.0722*px[i][2] for i in ix];return {'pixels':len(y),'mean':statistics.mean(y),'std':statistics.pstdev(y)}
 uniform={'J':stats(a),'M':stats(b)}
 assert uniform['M']['std']<uniform['J']['std']*.8 and 155<=uniform['M']['mean']<=210,uniform
 assert not errors,errors
finally:
 (E/'soft-report.json').write_text(json.dumps({'rows':rows,'motion':motion,'deltas':deltas,'uniform':locals().get('uniform'),'errors':errors},indent=2))
