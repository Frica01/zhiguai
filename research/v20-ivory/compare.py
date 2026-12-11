import pathlib,json,math,hashlib
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];motion=[];audio={}
base=json.loads(pathlib.Path('_base/integration-report.json').read_text())
assert len(base['route'])==136 and len(base['local'])==65 and not base['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),visitor:qa.visitors(),f:qa.festival(),hall:qa.mortuary()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def step(p,n):p.evaluate('n=>qa.step(n)',n)
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('F','J','F2'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/'+('F' if label=='F2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()')
   p.locator('#pause').tap();p.locator('#restart').tap();assert read(p)['p']['elapsed']==0
   rows[label]=[];d=read(p);f=d['f']
   assert len(f['white'])==2 and len(f['red'])==4 and len(f['ground'])==104 and len(f['air'])==24
   assert f['meshCount']==(111 if label=='J' else 109) and f['triangles']==(8576 if label=='J' else 7880)
   assert d['p']['meshes']==(313 if label=='J' else 311) and d['p']['triangles']==(157448 if label=='J' else 156752)
   assert d['hall']['bounds']==base['route'][0]['hall']['bounds'] and d['hall']['obstacles']==base['route'][0]['hall']['obstacles']
   audio[label]=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio[label]==base['audio_sha256']
   for name,x,z,pitch in [('approach',road(99),89,-.04),('gate',road(99),94,-.10),('close',road(99)-1.8,95.2,-.17)]:
    cam(p,x,z,0,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
    d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
   if label=='J':
    for k in range(64):
     step(p,1);d=read(p);motion.append(d['f'])
     for q in d['f']['white']:
      lo,hi=q['localMin'],q['localMax'];assert abs(hi[0]-lo[0]-1.44)<1e-8 and abs(hi[1]-lo[1]-.94)<1e-8 and q['vertices']==280
      assert q['worldMax'][2]<98.73 and q['worldMin'][1]>q['anchor'][1]-1.45
    assert max(q['white'][0]['rotation'][2] for q in motion)-min(q['white'][0]['rotation'][2] for q in motion)>.07
    p.screenshot(path=str(E/'J-sway.png'))
    p.locator('#pause').tap();before=read(p);step(p,10);assert before['f']==read(p)['f']
    p.locator('#restart').tap();d=read(p);assert d['p']['z']==0 and not d['f']['bursts'] and not d['hall']['observed']
   c.close()
  browser.close()
 for i,name in enumerate(('approach','gate','close')):
  a,b,c=[rows[k][i] for k in ('F','J','F2')]
  for key in ('g','v','story','visitor','hall'):assert a[key]==b[key]==c[key],key
  for key in ('red','ground','air','bursts','active','paperColors'):assert a['f'][key]==b['f'][key]==c['f'][key],key
  imgs=[Image.open(E/f'{k}-{name}.png').convert('RGB').crop((0,0,844,260)) for k in ('F','J','F2')]
  diff=lambda a,b:sum(1 for q in ImageChops.difference(a,b).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(imgs[0],imgs[1]),'return_changed':diff(imgs[0],imgs[2])})
 assert all(q['changed']>150 and q['changed']>2*q['return_changed'] for q in deltas),deltas
 assert not errors,errors
finally:
 (E/'ivory-report.json').write_text(json.dumps({'rows':rows,'motion':motion,'deltas':deltas,'audio':audio,'errors':errors},indent=2))
