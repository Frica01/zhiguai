import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];captures=[];audio=None;fonts=[];wind=[]
old=json.loads(pathlib.Path('_story/story-report.json').read_text())['rows']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),visitor:qa.visitors(),a:qa.ambience(),story:qa.roadStory(),shrine:qa.shrineResponse()})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def turn(p,delta):
 dx=delta/.0033
 if abs(dx)<.3:return
 p.mouse.move(420,160);p.mouse.down();p.mouse.move(420+dx,160);p.mouse.up()
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8769/U.html',wait_until='load')
  p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  cdp=c.new_cdp_session(p);cdp.send('DOM.enable');cdp.send('CSS.enable')
  p.locator('#start').tap();p.evaluate('qa.start()')
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
  assert audio=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  assert not read(p)['story']['history']
  p.keyboard.down('w')
  saved=set()
  for k in range(170):
   d=read(p);x,z=d['p']['x'],d['p']['z']
   if z>=95:break
   target=math.atan2(road(z+5)-x,5);delta=(target-d['p']['yaw']+math.pi)%(2*math.pi)-math.pi
   turn(p,max(-.6,min(.6,delta)));p.evaluate('qa.step(4)');d=read(p);rows.append(d)
   assert math.hypot(d['p']['x']-x,d['p']['z']-z)<=3.6*1.5/(1-.16)*.2+1e-6
   assert d['p']['meshes']==174 and d['p']['triangles']==149374 and d['p']['webgl']==2
   h=d['story']['history'];ids=[e['id'] for e in h];assert len(ids)==len(set(ids))
   if d['story']['active'] and d['story']['active'] not in saved:
    id=d['story']['active'];saved.add(id)
    loc=p.locator('#road-story');assert loc.is_visible() and loc.inner_text()==d['story']['text']
    box=loc.bounding_box();assert box and box['width']>100 and box['x']>=0 and box['x']+box['width']<=844 and box['y']>=0 and box['y']+box['height']<=390
    root=cdp.send('DOM.getDocument')['root']['nodeId'];node=cdp.send('DOM.querySelector',{'nodeId':root,'selector':'#road-story'})['nodeId']
    fs=cdp.send('CSS.getPlatformFontsForNode',{'nodeId':node})['fonts'];fonts.append({'id':id,'fonts':fs,'box':box})
    assert any('CJK' in f['familyName'] and f['glyphCount']>0 for f in fs),fs
    p.screenshot(path=str(E/f'{id}.png'));captures.append(id)
   if 'lamp' in ids:assert d['visitor']['extinguished']
   if 'shrine' in ids:assert d['visitor']['nearShrine']
   if 'guest' in ids:assert d['visitor']['seen'] and d['visitor']['vanished']
   if 'gate' in ids:
    e=next(e for e in h if e['id']=='gate');assert math.hypot(e['x']-road(99),e['z']-99)<5.5
  assert len(rows)==len(old)
  for a,b in zip(rows,old):
   for k in ('x','z','yaw','pitch','steps','meshes','triangles'):assert a['p'][k]==b['p'][k],k
   assert a['g']==b['g'] and a['v']==b['v'] and a['visitor']==b['visitor']
   for k in ('active','queue','gate','visible','text','remaining'):assert a['story'][k]==b['story'][k],k
   assert [(e['id'],e['x'],e['z']) for e in a['story']['history']]==[(e['id'],e['x'],e['z']) for e in b['story']['history']]
  assert captures==['lamp','shrine','guest','gate']
  p.keyboard.up('w');p.evaluate('qa.step(8)')
  end=read(p);assert end['p']['z']>=95 and end['story']['gate']
  ids=[e['id'] for e in end['story']['history']];assert ids[0]=='lamp' and 'shrine' in ids and ids[-1]=='gate'
  assert [(e['kind'],e['z'],e['audio']) for e in end['a']['events']]==[('crow',13,True),('bat',29,True),('crow',53,True),('bat',80,True)]
  assert end['g']['landings']>55 and end['visitor']['vanished']
  p.locator('#pause').tap();before=read(p);p.evaluate('qa.step(20)');after=read(p);assert before['story']==after['story'] and before['p']['elapsed']==after['p']['elapsed']
  p.locator('#resume').tap();p.evaluate('qa.step(300)');d=read(p);assert d['story']['history']==end['story']['history'] and not d['story']['active'] and not d['story']['visible']
  p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert not d['story']['history'] and not d['story']['gate'] and not d['story']['visible'] and d['p']['z']==0
  # Focused coexistence probe after the complete natural journey.
  sx,sy,sz=d['visitor']['shrine']
  p.evaluate('a=>qa.camera(...a)',[sx,sz-6,0,.08]);p.evaluate('qa.step(30)')
  for k in range(16):
   p.evaluate('qa.step(2)');q=read(p)['shrine'];wind.append(q)
   assert q['level']==1 and q['enabled'] and all(f['enabled'] and .14<=f['scale'][1]<=.20 for f in q['flames'])
  assert max(q['light'] for q in wind)-min(q['light'] for q in wind)>.12
  p.screenshot(path=str(E/'shrine-wind.png'))
  p.evaluate('a=>qa.camera(...a)',[sx,sz-2,0,.18]);p.evaluate('qa.step(30)');d=read(p)
  assert d['shrine']['level']==0 and not d['shrine']['enabled'] and not any(f['enabled'] for f in d['shrine']['flames']) and d['story']['history'][-1]['id']=='shrine'
  p.evaluate('a=>qa.camera(...a)',[sx,sz-6,0,.08]);p.evaluate('qa.step(40)');d=read(p)
  assert d['shrine']['level']==1 and d['shrine']['enabled'] and all(f['enabled'] for f in d['shrine']['flames'])
  assert not errors,errors
  c.close();browser.close()
finally:
 (E/'merge-report.json').write_text(json.dumps({'rows':rows,'captures':captures,'fonts':fonts,'wind':wind,'audio_sha256':audio,'errors':errors,'scope':'natural keyboard/pointer route from spawn; captions and gate one-shot; no phone adaptation'},indent=2))
