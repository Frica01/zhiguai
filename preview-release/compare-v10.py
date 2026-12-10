import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
rows=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 for label in ['A','B']:
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8769/'+label+'.html',wait_until='load');page.wait_for_function('!!window.qa')
  page.locator('#start').tap();page.evaluate('qa.start()')
  init=page.evaluate('qa.inspect()');assert init['webgl']==2
  for view in ['first','third']:
   if view=='third':page.locator('#perspective').tap()
   for z in [0,12,21,40,46,49,57,65,70]:
    page.evaluate("""z=>{qa.camera(6*Math.sin(z*.041)+3*Math.sin(z*.083),z,0,0);qa.step(30)}""",z)
    data=page.evaluate("()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),event:qa.visitors?qa.visitors():null})")
    rows.append({'label':label,'view':view,'z':z,**data})
    page.screenshot(path=str(E/f'{label}-{view}-{z}.png'))
   if view=='first':page.locator('#pause').tap();page.locator('#restart').tap()
  c.close()
 b.close()
(E/'comparison.json').write_text(json.dumps({'rows':rows,'errors':errors},indent=2))
assert not errors,errors
a=[r for r in rows if r['label']=='A'];d=[r for r in rows if r['label']=='B']
assert all(r['p']['webgl']==2 and r['g']['peak']==.16 for r in rows)
assert all(0<=r['p']['triangles']-q['p']['triangles']<=4000 for q,r in zip(a,d))
for view in ['first','third']:
 v=[r['event'] for r in d if r['view']==view]
 assert not v[0]['extinguished'] and any(x['extinguished'] for x in v) and any(x['nearShrine'] for x in v) and any(x['enabled'] for x in v) and v[-1]['vanished'] and v[-1]['fade']==0
