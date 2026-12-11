import pathlib,json,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};motion=[];deltas=[];errors=[]
def read(p):return p.evaluate('()=>({p:qa.inspect(),f:qa.festival(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),hall:qa.mortuary(),gate:qa.gateArt()})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('S','C','S2'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('S' if label=='S2' else label)+'.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();rows[label]=[]
   for name,z,yaw,pitch in [('road',77,0,-.10),('silk',82,-.45,-.14),('side',90,.55,-.15),('gate',89,0,-.08)]:
    p.evaluate('a=>qa.camera(...a)',[road(z),z,yaw,pitch]);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
    d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
    assert d['p']['elapsed']==0 and len(d['f']['silk'])==4 and len(d['f']['red'])==10
    assert d['p']['meshes']==386 and d['p']['triangles']<=168000
   if label=='C':
    for i in range(24):
     p.evaluate('qa.step(4)');d=read(p);motion.append(d['f']['silk']);assert all(q['anchorError']<1e-8 and q['maxDisplacement']<=.111 for q in motion[-1])
    assert motion[0][0]['sample']!=motion[-1][0]['sample'];p.screenshot(path=str(E/'C-wind.png'))
    p.locator('#pause').tap();before=read(p);p.evaluate('qa.step(20)');assert before==read(p)
   c.close()
  b.close()
 for i,name in enumerate(('road','silk','side','gate')):
  a,b,c=[rows[k][i] for k in ('S','C','S2')]
  for k in ('g','v','story','hall','gate'):assert a[k]==b[k]==c[k]
  for k in ('white','red','ground','air','bursts','active','paperColors'):assert a['f'][k]==b['f'][k]==c['f'][k]
  for x,y in zip(a['f']['silk'],b['f']['silk']):assert x['anchors']==y['anchors'] and x['center']==y['center']
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('S','C','S2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(d['return_changed']==0 for d in deltas) and sum(d['changed']>100 for d in deltas)>=2
 assert not errors,errors
finally:
 (E/'cluster-report.json').write_text(json.dumps({'rows':rows,'motion':motion,'deltas':deltas,'errors':errors},indent=2))
