import pathlib,json,math,hashlib
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];motion=[];walk=[]
base=json.loads(pathlib.Path('_base/merge-report.json').read_text());assert len(base['rows'])==61 and not base['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('H','A','H2'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('H' if label=='H2' else label)+'.html',wait_until='load');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   if label=='A':p.wait_for_function('qa.mortuary().altar.image.ready')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   h=read(p)['h'];hx,hy,hz=h['center'];rows[label]=[]
   for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('center',hx,107.2,0,0),('portrait',hx,109.55,0,-.16),('table',hx,109.55,0,.42),('bagua',hx-1.8,109.1,-.23,-.12),('sword',hx+2.1,109.1,.20,-.12)]:
    cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
    assert d['p']['elapsed']==0 and d['p']['meshes']<=500 and d['p']['triangles']<=172000
    if label=='A':
     a=d['h']['altar'];assert a['image']['ready'] and not a['image']['error'] and len(a['incense']['sticks'])==5 and len(a['flames'])==3
     assert all(all(math.isfinite(v) for v in o['min']+o['max']) for o in a['bounds'])
   if label=='A':
    for i in range(24):
     step(p,2);q=read(p)['h']['altar'];motion.append(q['flames'])
     assert all(.82<=f['scale']<=1.18 for f in q['flames'])
    assert motion[0]!=motion[-1]
    # Actual movement from central aisle toward table, verify obstacle and no overlap.
    cam(p,hx,107.6);p.keyboard.down('w')
    for i in range(35):
     step(p,2);d=read(p);walk.append(d);x,z=d['p']['x'],d['p']['z']
     assert all(not(abs(x-o['x'])<o['w']/2+.27-1e-8 and abs(z-o['z'])<o['d']/2+.27-1e-8) for o in d['h']['obstacles'])
    p.keyboard.up('w');assert 109.5<walk[-1]['p']['z']<110.51
    ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
    cam(p,ax,az-1.25,0,.1);p.locator('#hall-inspect').tap();cam(p,sx,sz,0,.55);p.locator('#hall-inspect').tap();cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap()
    assert read(p)['h']['registerRead']
    audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio==base['audio_sha256']
   c.close()
  b.close()
 for i,name in enumerate(('wide','center','portrait','table','bagua','sword')):
  a,b,c=[rows[k][i] for k in ('H','A','H2')]
  for k in ('f','s','gate'):assert a[k]==b[k]==c[k],k
  for k in ('coffin','tablet','register','seal','extra'):assert a['h'][k]==b['h'][k]==c['h'][k],k
  assert b['h']['obstacles'][:-1]==a['h']['obstacles'] and len(b['h']['obstacles'])==len(a['h']['obstacles'])+1
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('H','A','H2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(q['return_changed']==0 for q in deltas) and sum(q['changed']>500 for q in deltas)>=4
 assert not errors,errors
finally:
 (E/'altar-report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'motion':motion,'walk':walk,'errors':errors},ensure_ascii=False,indent=2))
