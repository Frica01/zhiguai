import pathlib,json,hashlib,math
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];motion=[];walk=[];flight=[]
old=json.loads(pathlib.Path('_base/visual-report.json').read_text());assert len(old['motion'])==24 and not old['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def safe(d):
 x,z=d['p']['x'],d['p']['z']
 assert all(not(abs(x-o['x'])<o['w']/2+.27-1e-8 and abs(z-o['z'])<o['d']/2+.27-1e-8) for o in d['h']['obstacles']),(x,z)
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('Q','N','Q2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('Q' if label=='Q2' else label)+'.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   h=read(p)['h'];hx,hy,hz=h['center'];rows[label]=[]
   for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('left',hx,106.4,-.55,.25),('right',hx,106.4,.55,.25),('rear',hx,109.8,-.95,.30),('table',hx,109.55,0,.42)]:
    cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');d=read(p);rows[label].append(d);shot(p,label+'-'+name)
    assert d['p']['elapsed']==0 and d['p']['meshes']<=520 and d['p']['triangles']<=172000
   if label=='N':
    a=read(p)['h'];co=a['extra']['coffins'];assert len(co)==6 and [q['kind'] for q in co]==['plot','red-line','ajar','closed','red-line','closed']
    assert co[4]['cords']==15
    # Independent box clearance against all prior objects and other new coffins.
    for i,o in enumerate(a['obstacles']):
     if o not in [q['proxy'] for q in co[3:]]:continue
     assert all(abs(o['x']-v['x'])>=(o['w']+v['w'])/2-1e-8 or abs(o['z']-v['z'])>=(o['d']+v['d'])/2-1e-8 for j,v in enumerate(a['obstacles']) if i!=j),(o,a['obstacles'])
     assert abs(o['x']-hx)+o['w']/2<5.54 and o['z']-o['d']/2>=105.82 and o['z']+o['d']/2<=112.08
    for i in range(30):
     step(p,2);q=read(p)['h']['altar']['smoke'];motion.append(q)
     assert max(abs(x-y) for x,y in zip(q['anchor'],q['origin']))<1e-8 and q['vertices']==126 and q['alpha']==.44
     assert abs(q['tip'][0]-q['origin'][0])<=.086 and abs(q['tip'][2]-q['origin'][2])<=.071
    assert motion[0]['sample']!=motion[-1]['sample'];shot(p,'N-smoke')
    cam(p,hx,105.6);p.keyboard.down('w')
    for i in range(50):
     step(p,2);d=read(p);safe(d);walk.append(d)
    p.keyboard.up('w');assert 109.5<walk[-1]['p']['z']<110.51
    shot(p,'N-center-passage')
    # Preserve the original half-open coffin's approach and one-shot actual audio.
    op=co[2];p.wait_for_function('qa.mortuary().extra.scare.audioReady')
    cam(p,op['x']-.95,106.25,.15,.28);p.keyboard.down('w')
    for i in range(30):
     step(p,1);d=read(p);safe(d)
     if d['h']['extra']['scare']['events']:break
    p.keyboard.up('w');sc=read(p)['h']['extra']['scare'];assert len(sc['events'])==1 and sc['events'][0]['audio']
    for i in range(40):
     step(p,1);sc=read(p)['h']['extra']['scare'];flight.append(sc);assert len(sc['events'])==1
     if i==4:shot(p,'N-bat')
    assert not flight[-1]['active']
    ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
    cam(p,ax,az-1.25,0,.1);safe(read(p));p.locator('#hall-inspect').tap()
    cam(p,sx,sz,0,.55);safe(read(p));p.locator('#hall-inspect').tap()
    cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap();assert read(p)['h']['registerRead']
    p.locator('#pause').tap();before=read(p);step(p,20);assert before==read(p)
    p.locator('#restart').tap();assert not read(p)['h']['registerRead'] and not read(p)['h']['extra']['scare']['events']
   c.close()
  browser.close()
 for i,name in enumerate(('wide','left','right','rear','table')):
  a,b,c=[rows[k][i] for k in ('Q','N','Q2')]
  for k in ('f','s','gate'):assert a[k]==b[k]==c[k],k
  for k in ('coffin','tablet','register','seal'):assert a['h'][k]==b['h'][k]==c['h'][k],k
  assert a['h']['extra']['coffins']==b['h']['extra']['coffins'][:3]==c['h']['extra']['coffins']
  for k in ('image','table','incense','flames','light'):assert a['h']['altar'][k]==b['h']['altar'][k]==c['h']['altar'][k],k
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('Q','N','Q2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(q['return_changed']==0 for q in deltas) and sum(q['changed']>500 for q in deltas)>=3
 assert not errors,errors
finally:
 (E/'density-report.json').write_text(json.dumps({'rows':rows,'motion':motion,'walk':walk,'flight':flight,'deltas':deltas,'errors':errors},ensure_ascii=False,indent=2))
