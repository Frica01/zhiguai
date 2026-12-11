import pathlib,json,hashlib,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];shots=[];audio=None;timeline=[]
old=json.loads(pathlib.Path('_accepted/merge-report.json').read_text())['rows']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),visitor:qa.visitors(),story:qa.roadStory(),a:qa.ambience(),f:qa.festival()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')));shots.append(n)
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
  p.goto('http://127.0.0.1:8769/L.html',wait_until='load')
  p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  p.locator('#start').tap();p.evaluate('qa.start()')
  d=read(p);f=d['f'];assert len(f['white'])==2 and len(f['red'])==4 and all(q['count']==5 for q in f['red'])
  assert abs(f['white'][0]['anchor'][0]+f['white'][1]['anchor'][0]-2*road(99))<1e-8
  assert len(f['ground'])==104 and set(q['kind'] for q in f['ground'])==set(range(5)) and min(q['min'] for q in f['ground'])>=.018
  assert len(f['air'])==24 and not f['active'] and not f['bursts']
  (E/'initial-budget.json').write_text(json.dumps({'parts':f['meshCount'],'triangles':f['triangles'],'sceneMeshes':d['p']['meshes'],'sceneTriangles':d['p']['triangles']}))
  assert f['meshCount']<=110 and f['triangles']<=9000
  counts=(d['p']['meshes'],d['p']['triangles'])
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
  assert audio=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  p.keyboard.down('w')
  for k in range(170):
   d=read(p);x,z=d['p']['x'],d['p']['z']
   if z>=95:break
   target=math.atan2(road(z+5)-x,5);delta=(target-d['p']['yaw']+math.pi)%(2*math.pi)-math.pi
   turn(p,max(-.6,min(.6,delta)));p.evaluate('qa.step(4)');d=read(p);rows.append(d)
   assert (d['p']['meshes'],d['p']['triangles'])==counts
   if k in (110,120,130):shot(p,f'road-{k}')
  assert len(rows)==len(old)
  for a,b in zip(rows,old):
   for k in ('x','z','yaw','pitch','steps'):assert a['p'][k]==b['p'][k],k
   assert a['g']==b['g'] and a['v']==b['v'] and a['visitor']==b['visitor']
   for k in ('active','queue','gate','visible','text','remaining'):assert a['story'][k]==b['story'][k],k
  p.keyboard.up('w');p.evaluate('qa.step(8)')
  d=read(p);assert d['story']['gate'] and [(e['kind'],e['z'],e['audio']) for e in d['a']['events']]==[('crow',13,True),('bat',29,True),('crow',53,True),('bat',80,True)]
  cam(p,road(99),95,0,0);shot(p,'white-pair')
  cam(p,road(88),84,0,-.12);shot(p,'red-strings')
  cam(p,road(99),94,0,.67);shot(p,'ground-paper')
  cam(p,road(99),92,0,0)
  captured=0
  for k in range(320):
   p.evaluate('qa.step(2)');d=read(p);f=d['f'];timeline.append({'elapsed':d['p']['elapsed'],'white':f['white'],'red':f['red'],'active':f['active'],'bursts':f['bursts'],'air':f['air']})
   assert 0<=f['active']<=24 and f['active']==sum(q['enabled'] for q in f['air'])
   if f['active']>=14 and captured<3 and k%10==0:shot(p,f'paper-burst-{captured}');captured+=1
  assert max(q['active'] for q in timeline)>=14 and any(q['active']==0 for q in timeline)
  assert len(timeline[-1]['bursts'])>=2
  assert max(q['red'][0]['rotation'][2] for q in timeline)-min(q['red'][0]['rotation'][2] for q in timeline)>.18
  assert max(q['white'][0]['rotation'][2] for q in timeline)-min(q['white'][0]['rotation'][2] for q in timeline)>.10
  assert captured>=1
  p.locator('#pause').tap();before=read(p);p.evaluate('qa.step(20)');after=read(p);assert before['f']==after['f'] and before['p']['elapsed']==after['p']['elapsed']
  p.locator('#resume').tap();cam(p,0,0);assert read(p)['f']['active']==0
  p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert d['p']['z']==0 and not d['f']['bursts'] and not d['f']['active']
  assert not errors,errors
  c.close();browser.close()
finally:
 (E/'lantern-report.json').write_text(json.dumps({'rows':rows,'timeline':timeline,'shots':shots,'audio_sha256':audio,'errors':errors,'scope':'natural route plus fixed near-gate atmosphere fixtures; actual visual and phone acceptance pending'},indent=2))
