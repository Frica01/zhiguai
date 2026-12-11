import pathlib,json,hashlib,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];shots=[];audio=None
def read(p):return p.evaluate('()=>({p:qa.inspect(),v:qa.perspective(),g:qa.gait(),event:qa.visitors(),a:qa.ambience(),hall:qa.mortuary()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')));shots.append(n)
def move(p,key,n):
 p.keyboard.down(key)
 for i in range(n):
  p.evaluate('qa.step(1)');d=read(p);rows.append(d)
  x,z=d['p']['x'],d['p']['z']
  assert all(not(abs(x-b['x'])<b['w']/2+.27-1e-8 and abs(z-b['z'])<b['d']/2+.27-1e-8) for b in d['hall']['obstacles'])
 p.keyboard.up(key);p.evaluate('qa.step(8)')
 return read(p)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8769/Y.html',wait_until='load')
  p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
  p.locator('#start').tap();p.evaluate('qa.start()')
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()
  assert audio=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  d=read(p);hall=d['hall'];hx,hy,hz=hall['center']
  assert d['p']['meshes']==174+hall['meshes'] and d['p']['triangles']==149374+hall['triangles']
  assert hall['meshes']<=36 and hall['triangles']<=500 and len(hall['obstacles'])==9
  assert all(q['min'][2]>=103.5 and q['max'][2]<=114 and all(math.isfinite(t) for t in q['min']+q['max']) for q in hall['bounds'])
  assert not hall['observed'] and not p.locator('#hall-inspect').is_visible()
  # Exact existing pre-gate fixture; movement across gate and hall entrance uses real keys.
  cam(p,hx,95);shot(p,'gate-before')
  d=move(p,'w',55);assert d['p']['z']>103 and d['p']['z']<106.5
  shot(p,'hall-entry')
  cx,cy,cz=hall['coffin'];ax,ay,az=hall['tablet']
  cam(p,cx,106.5,0,.13);shot(p,'coffin-front')
  d=move(p,'w',45);assert d['p']['z']<cz-1.12-.26 and d['p']['z']>107.3
  shot(p,'coffin-collision')
  cam(p,ax,az-1.25,0,.10);assert read(p)['hall']['near'] and p.locator('#hall-inspect').is_visible()
  p.locator('#hall-inspect').tap();assert read(p)['hall']['observed'] and p.locator('#hall-clue').is_visible()
  shot(p,'tablet-clue')
  p.locator('#pause').tap();assert not p.locator('#hall-inspect').is_visible() and not p.locator('#hall-clue').is_visible()
  before=read(p);p.evaluate('qa.step(10)');after=read(p);assert before==after
  p.locator('#resume').tap();assert p.locator('#hall-clue').is_visible()
  d=move(p,'s',35);assert not d['hall']['near'] and not p.locator('#hall-clue').is_visible()
  cam(p,hx,107.3);p.locator('#perspective').tap();shot(p,'hall-third')
  assert read(p)['v']['mode']=='third'
  p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert d['p']['z']==0 and not d['hall']['observed'] and not p.locator('#hall-inspect').is_visible()
  assert not errors,errors
  c.close();b.close()
finally:
 (E/'hall-report.json').write_text(json.dumps({'rows':rows,'shots':shots,'audio_sha256':audio,'errors':errors,'scope':'local courtyard fixture then actual keyboard movement; no full Chapter 1 or phone acceptance'},indent=2))
