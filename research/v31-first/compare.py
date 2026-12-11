import pathlib,json,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};errors=[];deltas=[]
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),s:qa.roadStory(),h:qa.mortuary(),n:qa.near?.()})')
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
  for label in ('V','J','V2'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('V' if label=='V2' else label)+'.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   rows[label]={'first':[],'third':[],'steady':[]}
   for mode in ('first','third','steady'):
    p.locator('#pause').tap();p.locator('#restart').tap()
    if mode=='third':p.locator('#perspective').tap()
    if mode=='steady':
     p.locator('#perspective').tap();p.locator('#pause').tap();p.locator('#steady').tap();p.locator('#resume').tap()
    p.evaluate('qa.camera(0,0,0,0)');shot(p,label+'-'+mode+'-idle')
    p.evaluate("qa.key('w',true)")
    for i in range(48):
     p.evaluate('qa.step(1)');d=read(p);rows[label][mode].append(d)
     if i in (2,5,7):shot(p,f'{label}-{mode}-{i}')
    p.evaluate("qa.key('w',false)")
   c.close()
  b.close()
 for mode in ('first','third','steady'):
  a,j,c=[rows[k][mode] for k in ('V','J','V2')]
  for q,r,u in zip(a,j,c):
   assert q['g']==r['g']==u['g']
   for key in ('x','z','yaw','pitch','steps','meshes','triangles'):assert q['p'][key]==r['p'][key]==u['p'][key],(mode,key)
   assert q['s']==r['s']==u['s']
   if mode=='third':assert q['v']==r['v']==u['v']
  assert j[-1]['g']['landings']>=5
 for label in ('V','J','V2'):
  for mode in ('first','third','steady'):
   q=rows[label][mode]
   for d in q:assert math.isfinite(d['p']['y'])
 assert all(d['n']['materials'][0]['anisotropy']==8 for d in rows['J']['first'])
 for name in ('first-idle','first-2','first-5','third-idle','steady-idle'):
  a,j,c=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('V','J','V2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(a,j),'return':diff(a,c)})
 assert all(x['return']==0 for x in deltas) and deltas[0]['changed']>300
 assert not errors,errors
finally:
 (E/'report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'errors':errors},ensure_ascii=False))
