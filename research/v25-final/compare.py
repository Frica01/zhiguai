import pathlib,json,hashlib,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};errors=[];flight=[];walk=[];deltas=[]
base=json.loads(pathlib.Path('_hall/hall-report.json').read_text());silk=json.loads(pathlib.Path('_silk/cluster-report.json').read_text())
assert len(base['flight'])==36 and len(silk['motion'])==24 and not base['errors'] and not silk['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),f:qa.festival(),hall:qa.mortuary(),story:qa.roadStory(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('P','F','P2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('P' if label=='P2' else label)+'.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   h=read(p)['hall'];hx,hy,hz=h['center'];bound,op=h['extra']['coffins'][1:];rows[label]=[]
   for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('red',bound['x']+.95,106.6,-.34,.30),('ajar',op['x']-.95,106.25,.15,.28),('floor',hx,107,0,.95),('silk',road(82),82,-.45,-.14)]:
    cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');d=read(p);rows[label].append(d);shot(p,label+'-'+name)
    assert d['p']['elapsed']==0 and d['p']['meshes']<=440 and d['p']['triangles']<=170000
   if label=='F':
    p.wait_for_function('qa.mortuary().extra.scare.audioReady')
    pcm=p.evaluate('qa.hallPCM()');assert len(pcm)==18720 and abs(max(map(abs,pcm))-base['pcm']['peak'])<1e-8
    old=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert old=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
    cam(p,op['x']-.95,106.25,.15,.28);p.keyboard.down('w')
    for i in range(30):
     step(p,1);d=read(p);walk.append(d)
     x,z=d['p']['x'],d['p']['z'];assert all(not(abs(x-b['x'])<b['w']/2+.27-1e-8 and abs(z-b['z'])<b['d']/2+.27-1e-8) for b in d['hall']['obstacles'])
     if d['hall']['extra']['scare']['events']:break
    p.keyboard.up('w')
    sc=read(p)['hall']['extra']['scare'];assert len(sc['events'])==1 and sc['events'][0]['audio'];flight.append(sc)
    for i in range(40):
     step(p,1);sc=read(p)['hall']['extra']['scare'];flight.append(sc)
     assert len(sc['events'])==1
     if i==4:shot(p,'F-bat')
    assert not flight[-1]['active']
    ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
    cam(p,ax,az-1.25,0,.1);p.locator('#hall-inspect').tap();cam(p,sx,sz,0,.55);p.locator('#hall-inspect').tap();cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap()
    assert read(p)['hall']['registerRead'];shot(p,'F-register')
    p.locator('#pause').tap();p.locator('#restart').tap();assert not read(p)['hall']['extra']['scare']['events'] and not read(p)['hall']['registerRead']
   c.close()
  browser.close()
 for i,name in enumerate(('wide','red','ajar','floor','silk')):
  a,b,c=[rows[k][i] for k in ('P','F','P2')]
  for k in ('f','story','gate'):assert a[k]==b[k]==c[k],k
  for k in ('obstacles','coffin','tablet','seal','register','extra'):assert a['hall'][k]==b['hall'][k]==c['hall'][k],k
  assert b['p']['meshes']==a['p']['meshes']+4
  assert all(q['anchorError']<1e-8 for q in b['f']['silk'])
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('P','F','P2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(q['return_changed']==0 for q in deltas) and sum(q['changed']>500 for q in deltas)>=3,deltas
 assert not errors,errors
finally:
 (E/'final-report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'walk':walk,'flight':flight,'errors':errors},indent=2))
