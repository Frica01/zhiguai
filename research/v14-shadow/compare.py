import json,pathlib,math,hashlib,time
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');errors=[];rows=[];views=[];audio=None
old=json.loads(pathlib.Path('_accepted/motion-comparison.json').read_text());base=old['rows']['M']
def inspect(page):return page.evaluate('()=>({p:qa.inspect(),v:qa.perspective(),g:qa.gait(),event:qa.visitors(),shadow:qa.shadow()})')
def settle(page):
 page.wait_for_function('()=>{qa.render();return qa.shadow().ready}',timeout=30000)
 page.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
def pair(page,z,yaw,pitch):
 page.evaluate("([z,yaw,pitch])=>qa.camera(6*Math.sin(z*.041)+3*Math.sin(z*.083),z,yaw,pitch)",[z,yaw,pitch]);settle(page)
 state=inspect(page);assert state['v']['avatar'] and state['shadow']['active']
 name=f'{z}-{yaw:.2f}-{pitch:.2f}';shots=[];states=[]
 for label,on in [('A',False),('H',True),('A2',False)]:
  page.evaluate('(on)=>qa.shadowTest(on)',on);settle(page)
  s=inspect(page);assert s['shadow']['active']==on and s['shadow']['receiver']==on
  f=E/f'{name}-{label}.png';page.screenshot(path=str(f));shots.append(f);states.append(s)
  assert s['v']==state['v'] and s['g']==state['g']
 assert states[1]['shadow']['passes']>states[0]['shadow']['passes']
 images=[Image.open(f).convert('RGB') for f in shots]
 d=ImageChops.difference(images[0],images[1]);same=ImageChops.difference(images[0],images[2])
 views.append({'name':name,'states':states,'diff_bbox':d.getbbox(),'return_diff_bbox':same.getbbox(),'pixels_changed':sum(1 for v in d.getdata() if max(v)>3)})
 page.evaluate('qa.shadowTest(true)')
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8769/H.html',wait_until='load')
  page.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  assert page.evaluate('qa.inspect().webgl')==2
  page.locator('#start').tap();page.evaluate('qa.start()');page.evaluate('qa.camera(0,0,0,0)')
  settle(page);assert not inspect(page)['shadow']['active']
  page.screenshot(path=str(E/'first.png'))
  audio=hashlib.sha256(json.dumps(page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
  assert audio==old['audio_sha256']['M']
  page.locator('#perspective').tap();settle(page)
  page.keyboard.down('w')
  for k in range(72):
   if k==48:page.keyboard.up('w')
   page.evaluate('qa.step(1)');d=inspect(page);rows.append(d);ref=base[k]
   assert d['g']==ref['g'] and d['event']==ref['event']
   assert d['v']==ref['v']
   for key in ('x','z','steps','triangles','meshes'):assert d['p'][key]==ref['p'][key],key
   assert abs((d['p']['elapsed']-rows[0]['p']['elapsed'])-(ref['p']['elapsed']-base[0]['p']['elapsed']))<1e-9
   sh=d['shadow'];assert sh['active']==d['v']['avatar'] and sh['receiver']==sh['active']
   if sh['active']:assert sh['casters']==['V12 L2 imported GLB'] and sh['size']=={'width':512,'height':512}
   if k in (0,4,12,19,35,47,71):page.screenshot(path=str(E/f'motion-{k:02}.png'))
  assert rows[-1]['g']['landings']==7 and rows[-1]['g']['contact']
  for z,yaw,pitch in [(0,0,.25),(12,.79,.25),(40,3.14,.30)]:pair(page,z,yaw,pitch)
  assert any(v['pixels_changed']>0 for v in views),'No visible shadow pixel difference'
  page.locator('#perspective').tap();settle(page)
  d=inspect(page);assert d['v']['mode']=='first' and not d['shadow']['active'] and not d['shadow']['receiver'] and d['shadow']['casters']==[]
  page.screenshot(path=str(E/'first-restored.png'))
  c.close();browser.close()
 assert not errors,errors
finally:
 (E/'shadow-report.json').write_text(json.dumps({'rows':rows,'views':views,'errors':errors,'pcm_sha256':audio,'scope':'software WebGL2 local native shadow; A/H/A2 visual review pending; no real phone GPU proof'},indent=2))
