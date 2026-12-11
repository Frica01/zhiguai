import pathlib,json,hashlib,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
R=pathlib.Path('_accepted');rows={};errors=[];captures=[]
for label,h in [('M','b4e7a6462e2c97beea4d588279259fde42e9b3a3b513b87a86bdd7bf3c832ef7'),('N','5502f579adcc1abd8867ea09b528aad15933a919ce73d757e3daecdd52e7da98')]:
 assert hashlib.sha256((R/f'{label}.html').read_bytes()).hexdigest()==h
def inspect(page):return page.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),event:qa.visitors(),a:qa.ambience()})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def turn(page,delta):
 dx=delta/.0033
 if abs(dx)<.3:return
 # The real canvas pointer handler updates yaw, never the player coordinates.
 page.mouse.move(420,160);page.mouse.down();page.mouse.move(420+dx,160);page.mouse.up()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('M','N'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('http://127.0.0.1:8769/'+label+'.html',wait_until='load')
   page.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   page.locator('#start').tap();page.evaluate('qa.start()')
   rows[label]=[];saved=set();lastz=-1
   page.keyboard.down('w')
   for k in range(170):
    d=inspect(page);p0=d['p'];z=p0['z'];x=p0['x']
    if z>=91:break
    # Follow the original trail centerline ahead of current position.
    target=math.atan2(road(z+5)-x,5);delta=(target-p0['yaw']+math.pi)%(2*math.pi)-math.pi
    turn(page,max(-.6,min(.6,delta)))
    page.evaluate('qa.step(4)');d=inspect(page);rows[label].append(d)
    for e in d['a']['events']:
     age=d['p']['elapsed']-e['at']
     for i,t in enumerate((0,.4,.8,1.6,2.8)):
      key=(e['z'],i)
      if age>=t and age<t+.25 and key not in saved:
       saved.add(key);f=f'{label}-{e["kind"]}-{e["z"]}-{i}.png'
       page.screenshot(path=str(E/f));captures.append({'label':label,'file':f,'event':e,'age':age,'position':[d['p']['x'],d['p']['z']],'yaw':d['p']['yaw'],'birds':d['a']['birds']})
    # Original smoothstep stride derivative peaks at 1.5; contact occupies 16% of stride.
    assert math.hypot(d['p']['x']-x,d['p']['z']-z)<=3.6*1.5/(1-.16)*.2+1e-6
    assert d['p']['meshes']==174 and d['p']['triangles']==149374
    lastz=z
   page.keyboard.up('w');page.evaluate('qa.step(8)')
   end=inspect(page);rows[label].append(end)
   assert end['p']['z']>=90,(label,end['p'])
   assert [(e['kind'],e['z'],e['audio']) for e in end['a']['events']]==[('crow',13,True),('bat',29,True),('crow',53,True),('bat',80,True)]
   assert all(not q['enabled'] for q in end['a']['birds'])
   assert end['g']['landings']>55 and end['event']['extinguished'] and end['event']['nearShrine'] and end['event']['vanished']
   page.screenshot(path=str(E/f'{label}-end.png'))
   c.close()
  b.close()
 assert not errors,errors
 assert len(rows['M'])==len(rows['N'])
 for a,b in zip(rows['M'],rows['N']):
  for k in ('x','z','yaw','pitch','steps','meshes','triangles'):assert a['p'][k]==b['p'][k],k
  assert a['g']==b['g'] and a['v']==b['v'] and a['event']==b['event']
finally:
 (E/'natural-road.json').write_text(json.dumps({'rows':rows,'captures':captures,'errors':errors,'scope':'actual keyboard forward + real pointer steering from spawn; no qa.camera teleport; screenshots for visual review'},indent=2))
