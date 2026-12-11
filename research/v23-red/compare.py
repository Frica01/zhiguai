import pathlib,json,math,hashlib
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];motion=[];walk=[]
base=json.loads(pathlib.Path('_base/pale-report.json').read_text());assert not base['errors'] and len(base['journey'])==65
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),visitor:qa.visitors(),story:qa.roadStory(),f:qa.festival(),hall:qa.mortuary(),gate:qa.gateArt()})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def turn(p,delta):
 dx=delta/.0033
 if abs(dx)<.3:return
 p.mouse.move(420,160);p.mouse.down();p.mouse.move(420+dx,160);p.mouse.up()
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('H','R','H2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('H' if label=='H2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   rows[label]=[]
   for name,z,yaw,pitch in [('road',77,0,-.10),('silk',82,-.45,-.14),('gate',89,0,-.08),('side',90,.55,-.15)]:
    cam(p,road(z),z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
    d=read(p);rows[label].append(d);shot(p,label+'-'+name)
    assert d['p']['elapsed']==0
    if label=='R':
     assert len(d['f']['red'])==10 and all(q['count']==5 for q in d['f']['red'])
     assert len(d['f']['silk'])==4 and all(q['anchorError']<1e-8 and q['maxDisplacement']<=.111 for q in d['f']['silk'])
     assert d['p']['meshes']<=386 and d['p']['triangles']<=168000
   if label=='R':
    for i in range(48):
     step(p,2);d=read(p);motion.append(d['f']);assert all(q['anchorError']<1e-8 and q['maxDisplacement']<=.111 for q in d['f']['silk'])
    assert motion[0]['silk'][0]['sample']!=motion[-1]['silk'][0]['sample'];shot(p,'R-wind')
    cam(p,road(77),77,0,0);p.keyboard.down('w')
    for i in range(100):
     d=read(p);x,z=d['p']['x'],d['p']['z']
     if z>=101:break
     delta=(math.atan2(road(z+5)-x,5)-d['p']['yaw']+math.pi)%(2*math.pi)-math.pi
     turn(p,max(-.6,min(.6,delta)));step(p,4);d=read(p);walk.append(d)
     assert abs(d['p']['x']-road(d['p']['z']))<1.7
    p.keyboard.up('w');assert walk[-1]['p']['z']>=101
    assert d['story']['gate'];shot(p,'R-through')
    p.locator('#pause').tap();before=read(p);step(p,20);assert before==read(p)
    p.locator('#restart').tap();d=read(p);assert d['p']['z']==0 and not d['hall']['linked'] and not d['f']['bursts']
   c.close()
  browser.close()
 for i,name in enumerate(('road','silk','gate','side')):
  a,b,c=[rows[k][i] for k in ('H','R','H2')]
  for k in ('g','v','visitor','story','hall','gate'):assert a[k]==b[k]==c[k],k
  for k in ('white','ground','air','bursts','active','paperColors'):assert a['f'][k]==b['f'][k]==c['f'][k],k
  assert b['f']['red'][:4]==a['f']['red']
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('H','R','H2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(d['changed']>100 and d['return_changed']==0 for d in deltas),deltas
 assert not errors,errors
finally:
 (E/'red-report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'motion':motion,'walk':walk,'errors':errors},indent=2))
