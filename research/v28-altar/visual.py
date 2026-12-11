import pathlib,json,math,statistics
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];motion=[];deltas=[]
old=json.loads(pathlib.Path('_accepted/altar-report.json').read_text());assert not old['errors'] and len(old['deltas'])==6 and len(old['motion'])==24 and len(old['walk'])==35
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('A','Q','A2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('A' if label=='A2' else label)+'.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   hx,hy,hz=read(p)['h']['center'];rows[label]=[]
   for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('portrait',hx,109.55,0,-.16),('table',hx,109.55,0,.42)]:
    cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
    assert d['p']['elapsed']==0 and d['p']['meshes']==480 and d['p']['triangles']==170494
   if label=='Q':
    for i in range(24):
     p.evaluate('qa.step(2)');q=read(p)['h']['altar'];motion.append(q['flames'])
     for j,f in enumerate(q['flames']):
      base=.105 if j<2 else .084
      assert .82<=f['scale']<=1.18 and abs(f['height']-base*f['scale'])<1e-10
     for b in q['bounds']:
      if b['name'] in ('altar candle flame','kerosene small flame'):assert .05<b['max'][1]-b['min'][1]<.135
    assert motion[0]!=motion[-1]
    p.screenshot(path=str(E/'Q-flame-motion.png'))
   c.close()
  browser.close()
 for i,name in enumerate(('wide','portrait','table')):
  a,b,c=[rows[k][i] for k in ('A','Q','A2')]
  for k in ('f','s','gate'):assert a[k]==b[k]==c[k],k
  for k in ('obstacles','coffin','tablet','register','seal','extra'):assert a['h'][k]==b['h'][k]==c['h'][k],k
  for k in ('image','table','incense','light','meshes','triangles'):assert a['h']['altar'][k]==b['h']['altar'][k]==c['h']['altar'][k],k
  def staticbounds(d):return [q for q in d['h']['altar']['bounds'] if q['name'] not in ('altar candle flame','kerosene small flame')]
  assert staticbounds(a)==staticbounds(b)==staticbounds(c)
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('A','Q','A2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(q['changed']>500 and q['return_changed']==0 for q in deltas),deltas
 assert not errors,errors
finally:
 (E/'visual-report.json').write_text(json.dumps({'rows':rows,'motion':motion,'deltas':deltas,'errors':errors},indent=2))
