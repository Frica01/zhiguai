import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];captures=[];audio=None
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),visitor:qa.visitors(),a:qa.ambience(),story:qa.roadStory()})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def turn(p,delta):
 dx=delta/.0033
 if abs(dx)<.3:return
 p.mouse.move(420,160);p.mouse.down();p.mouse.move(420+dx,160);p.mouse.up()
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8769/T.html',wait_until='load')
  p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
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
    id=d['story']['active'];saved.add(id);p.screenshot(path=str(E/f'{id}.png'));captures.append(id)
   if 'lamp' in ids:assert d['visitor']['extinguished']
   if 'shrine' in ids:assert d['visitor']['nearShrine']
   if 'guest' in ids:assert d['visitor']['seen'] and d['visitor']['vanished']
   if 'gate' in ids:
    e=next(e for e in h if e['id']=='gate');assert math.hypot(e['x']-road(99),e['z']-99)<5.5
  p.keyboard.up('w');p.evaluate('qa.step(8)')
  end=read(p);assert end['p']['z']>=95 and end['story']['gate']
  ids=[e['id'] for e in end['story']['history']];assert ids[0]=='lamp' and 'shrine' in ids and ids[-1]=='gate'
  assert [(e['kind'],e['z'],e['audio']) for e in end['a']['events']]==[('crow',13,True),('bat',29,True),('crow',53,True),('bat',80,True)]
  assert end['g']['landings']>55 and end['visitor']['vanished']
  p.locator('#pause').tap();before=read(p);p.evaluate('qa.step(20)');after=read(p);assert before['story']==after['story'] and before['p']['elapsed']==after['p']['elapsed']
  p.locator('#resume').tap();p.evaluate('qa.step(300)');d=read(p);assert d['story']['history']==end['story']['history'] and not d['story']['active'] and not d['story']['visible']
  p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert not d['story']['history'] and not d['story']['gate'] and not d['story']['visible'] and d['p']['z']==0
  assert not errors,errors
  c.close();b.close()
finally:
 (E/'story-report.json').write_text(json.dumps({'rows':rows,'captures':captures,'audio_sha256':audio,'errors':errors,'scope':'natural keyboard/pointer route from spawn; captions and gate one-shot; no phone adaptation'},indent=2))
