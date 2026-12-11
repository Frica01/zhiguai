import pathlib,json,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];walk=[];pos=None
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),f:qa.festival(),s:qa.roadStory(),a:qa.ambience(),set:qa.paperSet?.()})')
def cam(p,x,z,yaw,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def path(z):return 6*math.sin(.041*z)+3*math.sin(.083*z)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
  # Read actual placement once, then capture same camera across baseline, variant and restored baseline.
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/P.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');pos=p.evaluate('qa.paperSet()');c.close()
  assert [r['kind'] for r in pos['records']]==['girl','horse'] and pos['triangles']<=250
  boy=pos['boy'];gx,gz=pos['records'][0]['x'],pos['records'][0]['z'];hx,hz=pos['records'][1]['x'],pos['records'][1]['z'];z=boy['z']
  views=[]
  for name,tx,tz,delta in [('group',boy['x'],z,-2.8),('girl',gx,gz,-1.8),('horse',hx,hz,-1.8),('passing',boy['x'],z,1.3)]:
   zz=tz+delta;xx=path(zz);yaw=math.atan2(tx-xx,tz-zz);views.append((name,xx,zz,yaw,.06))
  for label in ('V','P','V2'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/'+('V' if label=='V2' else label)+'.html');p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap();p.wait_for_function('qa.mortuary().extra.scare.audioReady');rows[label]=[]
   for name,xx,zz,yaw,pitch in views:
    cam(p,xx,zz,yaw,pitch);d=read(p);rows[label].append(d);p.screenshot(path=str(E/f'{label}-{name}.png'))
    assert d['p']['triangles']<=172000 and d['p']['meshes']<=520
   cam(p,path(z-3),z-3,0,0);p.evaluate("qa.key('w',true)")
   r=[]
   for i in range(40):p.evaluate('qa.step(1)');d=read(p);r.append(d['p'])
   p.evaluate("qa.key('w',false)");walk.append(r);c.close()
  b.close()
 for i,(name,*_) in enumerate(views):
  a,j,c=[rows[k][i] for k in ('V','P','V2')]
  for k in ('h','f','s','a'):assert a[k]==j[k]==c[k],k
  assert j['p']['triangles']==a['p']['triangles']+pos['triangles']
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('V','P','V2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return':diff(ims[0],ims[2])})
 assert all(x['return']==0 for x in deltas) and sum(x['changed']>100 for x in deltas)>=3
 for a,j,c in zip(*walk):
  for k in ('x','z','steps','yaw','pitch'):assert a[k]==j[k]==c[k],k
 assert not errors,errors
finally:
 (E/'report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'walk':walk,'placement':pos,'errors':errors},ensure_ascii=False))
