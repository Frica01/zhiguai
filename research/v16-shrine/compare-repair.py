import json,pathlib,math,hashlib
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');errors=[];pairs=[];rows=[];audio=None
ref=json.loads(pathlib.Path('_accepted/motion-comparison.json').read_text())
def read(page):return page.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),event:qa.visitors(),shrine:qa.shrineResponse()})')
def cam(page,x,z,yaw=0,pitch=0):page.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(page,n):page.evaluate('n=>qa.step(n)',n)
def pair(page,name):
 shots=[];states=[]
 for tag,on in [('A',False),('Q',True),('A2',False)]:
  page.evaluate('v=>qa.shrineTest(v)',on);page.evaluate('()=>{document.activeElement?.blur();for(let i=0;i<4;i++)qa.render()}')
  s=read(page);states.append(s);f=E/f'{name}-{tag}.png';page.screenshot(path=str(f));shots.append(f)
  assert s['p']['meshes']==174 and s['p']['triangles']==149374
  if not on:assert s['shrine']['light']==0 and not s['shrine']['enabled'] and all(x['enabled'] for x in s['shrine']['flames'])
 images=[Image.open(f).convert('RGB').crop((200,75,644,365)) for f in shots];d=ImageChops.difference(images[0],images[1]);same=ImageChops.difference(images[0],images[2])
 pairs.append({'name':name,'states':states,'pixels_changed':sum(1 for p in d.getdata() if max(p)>3),'return_changed':sum(1 for p in same.getdata() if max(p)>3),'bbox':d.getbbox()})
 page.evaluate('qa.shrineTest(true)')
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8769/R.html',wait_until='load')
  page.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  assert page.evaluate('qa.inspect().webgl')==2
  page.locator('#start').tap();page.evaluate('qa.start()')
  audio=hashlib.sha256(json.dumps(page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio==ref['audio_sha256']['M']
  cam(page,0,0);page.locator('#perspective').tap()
  page.keyboard.down('w')
  for k in range(72):
   if k==48:page.keyboard.up('w')
   step(page,1);d=read(page);old=ref['rows']['M'][k];rows.append(d)
   assert d['g']==old['g'] and d['v']==old['v'] and d['event']==old['event']
   for key in ('x','z','steps','meshes','triangles'):assert d['p'][key]==old['p'][key],key
   assert not d['shrine']['enabled']
  assert rows[-1]['g']['landings']==7
  page.locator('#perspective').tap()
  x,y,z=read(page)['event']['shrine']
  cam(page,x,z-6,0,.08);step(page,30)
  d=read(page);assert d['shrine']['level']==1 and d['shrine']['enabled']
  assert len(d['shrine']['flames'])==2 and all(q.startswith('visitor ') for q in d['shrine']['receiverNames'])
  pair(page,'approach-lit')
  cam(page,x,z-2,0,.18);step(page,30);d=read(page)
  assert d['shrine']['level']<1e-8 and not d['shrine']['enabled'] and not any(f['enabled'] for f in d['shrine']['flames']) and d['event']['nearShrine']
  pair(page,'near-extinguished')
  cam(page,x,z-6,0,.08);step(page,40);d=read(page)
  assert d['shrine']['level']==1 and d['shrine']['enabled'] and all(f['enabled'] for f in d['shrine']['flames'])
  pair(page,'depart-relit')
  page.locator('#pause').tap();before=read(page);step(page,10);after=read(page);assert after['shrine']==before['shrine'] and after['p']['elapsed']==before['p']['elapsed']
  page.locator('#restart').tap();d=read(page);assert d['shrine']['level']==1 and not d['shrine']['enabled'] and not d['event']['nearShrine']
  assert all(p['pixels_changed']>=50 and p['return_changed']==0 for p in pairs),'No reversible shrine ROI response'
  assert not errors
  c.close();b.close()
finally:
 (E/'shrine-repair-report.json').write_text(json.dumps({'pairs':pairs,'rows':rows,'errors':errors,'audio_sha256':audio,'scope':'controlled shrine approach/retreat, local light and existing flames; actual visual review pending'},indent=2))
