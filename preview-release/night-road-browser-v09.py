"""Actual A/B/A software WebGL comparison, retains V0.8 original gate separately."""
import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('preview-evidence'); root=pathlib.Path('/tmp/zhiguai-fixed/zhiguai'); (root/'baseline-v08.html').write_bytes((E/'baseline-v08.html').read_bytes())
base='http://127.0.0.1:8769/zhiguai/'; reports=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 for label,route in [('A','baseline-v08.html'),('B','preview/night-road/'),('A2','baseline-v08.html')]:
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
  page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base+route,wait_until='load',timeout=60000);page.wait_for_function('window.qa && qa.gait')
  page.locator('#start').tap();page.evaluate('qa.start()')
  assert page.evaluate('qa.inspect().webgl')==2
  assert page.evaluate('qa.inspect().triangles')==127570
  samples=[]
  for view in ['first','third']:
   if view=='third':page.locator('#perspective').tap()
   page.locator('#pause').tap();page.locator('#restart').tap()
   page.evaluate("qa.key('w',true)")
   frames=[]
   for i in range(24):
    v=page.evaluate("()=>{qa.step(1);return {g:qa.gait(),p:qa.inspect(),v:qa.perspective()}}")
    frames.append(v)
    if i<12:page.screenshot(path=str(E/f'{label}-{view}-{i:02}.png'))
   page.evaluate("qa.key('w',false);qa.step(20)")
   assert page.evaluate('qa.gait().lift')==0
   assert all(f['v']['mode']==view for f in frames)
   assert all(f['g']['lift']>=0 for f in frames)
   samples.append(frames)
  reports.append({'label':label,'frames':samples})
  c.close()
 b.close()
assert not errors,errors
for r in reports:
 peak=max(f['g']['lift'] for f in r['frames'][0]); expected=.16 if r['label']=='B' else .245
 assert expected*.92<=peak<=expected+1e-6,(r['label'],peak)
assert reports[0]['frames']==reports[2]['frames'] or all(abs(a['g']['lift']-b['g']['lift'])<1e-8 and abs(a['p']['z']-b['p']['z'])<1e-8 for x,y in zip(reports[0]['frames'],reports[2]['frames']) for a,b in zip(x,y))
(E/'v09-aba.json').write_text(json.dumps({'reports':reports,'errors':errors,'pass':True},indent=2))
