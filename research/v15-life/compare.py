import json,pathlib,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');errors=[];runs={};audio={};natural=[];ref=json.loads(pathlib.Path('_accepted/motion-comparison.json').read_text())
def read(page):return page.evaluate('()=>({p:qa.inspect(),v:qa.perspective(),g:qa.gait(),visitor:qa.visitors(),a:qa.ambience()})')
def pos(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def cam(page,x,z,yaw=0,pitch=0):page.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(page,n):page.evaluate('n=>qa.step(n)',n)
def start(page,label):
 page.goto('http://127.0.0.1:8769/'+label+'.html',wait_until='load')
 page.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
 assert page.evaluate('qa.inspect().webgl')==2
 page.locator('#start').tap();page.evaluate('qa.start()')
 return hashlib.sha256(json.dumps(page.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('M','N'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   audio[label]=start(page,label);assert audio[label]==ref['audio_sha256']['M']
   cam(page,pos(-20),-20);step(page,50);d=read(page);assert not d['a']['events'] and not any(b['enabled'] for b in d['a']['birds'])
   runs[label]=[]
   for i,(kind,z,side) in enumerate([('crow',13,-1),('bat',29,1),('crow',53,1),('bat',80,-1)]):
    xx=pos(z)+side*6;px=xx-side*5;pz=z-7
    cam(page,px,pz,math.atan2(xx-px,z-pz),-.12)
    d=read(page);assert len(d['a']['events'])==i+1 and d['a']['events'][-1]['kind']==kind and d['a']['events'][-1]['z']==z
    assert d['a']['events'][-1]['audio'],d['a']['events']
    event=d['a']['encounters'][i];initial=[b for b in d['a']['birds'] if b['kind']==kind]
    assert len(initial)==(3 if kind=='crow' else 4) and all(b['enabled'] for b in initial)
    samples=[]
    if label=='N':
     esc=event['escape'];assert abs(math.hypot(esc['dx'],esc['dz'])-1)<1e-9 and abs(esc['fromX']-px)<1e-9 and abs(esc['fromZ']-pz)<1e-9
    for k in range(43):
     if k:step(page,2)
     d=read(page);birds=[b for b in d['a']['birds'] if b['kind']==kind];samples.append(d)
     assert len(d['a']['events'])==i+1
     assert all(math.isfinite(v) for b in birds for v in b['position']+b['wings'])
     if label=='N' and k<42:
      assert all(b['enabled'] for b in birds)
      for j,b in enumerate(birds):
       a=initial[j]['position'];v=b['position'];dot=(v[0]-a[0])*esc['dx']+(v[2]-a[2])*esc['dz']
       assert dot>=-1e-7
       if k==10:assert dot>2 and v[1]>a[1]+.5
     if k in (0,4,10,20,42) and i<2:page.screenshot(path=str(E/f'{label}-{kind}-{k:02}.png'))
     if label=='N' and i==0 and k==4:
      before=read(page);page.locator('#pause').tap();step(page,10);after=read(page)
      assert after['p']['paused'] and after['p']['elapsed']==before['p']['elapsed'] and after['a']==before['a']
      page.locator('#resume').tap()
    step(page,4);d=read(page);assert not any(b['enabled'] for b in d['a']['birds']) and len(d['a']['events'])==i+1
    runs[label].append({'kind':kind,'z':z,'trigger':event,'samples':samples,'after':d})
   page.locator('#pause').tap();page.locator('#restart').tap()
   d=read(page);assert not d['a']['events'] and all(e['started'] is None for e in d['a']['encounters']) and not any(b['enabled'] for b in d['a']['birds'])
   if label=='N':
    assert all('escape' not in e for e in d['a']['encounters'])
    cam(page,0,0);page.locator('#perspective').tap()
    page.keyboard.down('w')
    for k in range(72):
     if k==48:page.keyboard.up('w')
     step(page,1);d=read(page);natural.append(d);old=ref['rows']['M'][k]
     assert d['g']==old['g'] and d['v']==old['v']
     for key in ('x','z','steps','triangles','meshes'):assert d['p'][key]==old['p'][key],key
     assert d['visitor']==old['event']
     assert abs((d['p']['elapsed']-natural[0]['p']['elapsed'])-(old['p']['elapsed']-ref['rows']['M'][0]['p']['elapsed']))<1e-9
    assert natural[-1]['g']['landings']==7
    page.screenshot(path=str(E/'N-motion.png'));page.locator('#perspective').tap();assert page.evaluate("qa.perspective().mode==='first' && !qa.perspective().l2.visible && qa.perspective().l2.rigEnabled")
    page.screenshot(path=str(E/'N-first-restored.png'))
   c.close()
  browser.close()
 assert not errors and audio['M']==audio['N']
 for a,b in zip(runs['M'],runs['N']):
  assert a['kind']==b['kind'] and a['z']==b['z']
  for x,y in zip(a['samples'],b['samples']):
   assert x['v']==y['v'] and x['g']==y['g']
   assert x['a']['props']==y['a']['props'] and x['a']['haloCount']==y['a']['haloCount']
   assert [(e['kind'],e['z'],e['audio']) for e in x['a']['events']]==[(e['kind'],e['z'],e['audio']) for e in y['a']['events']]
   assert x['p']['meshes']==y['p']['meshes'] and x['p']['triangles']==y['p']['triangles']
finally:
 (E/'life-report.json').write_text(json.dumps({'runs':runs,'natural':natural,'audio_sha256':audio,'errors':errors,'scope':'controlled encounter cameras and keyboard natural gait, software WebGL2; visual/phone acceptance pending'},indent=2))
