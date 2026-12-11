import pathlib,json,sys,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');kind=sys.argv[1];r={'track':kind,'errors':[],'rows':{}}
def snap(p):
 return p.evaluate('()=>({p:qa.inspect(),set:qa.paperSet(),h:qa.mortuary(),g:qa.gait()})')
def look(p,x,z,yaw,pitch=.12):
 p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def screenshot(p,name):
 p.screenshot(path=str(E/(name+'.png')))
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','candidate'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
   p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=60000)
   p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   q=snap(p);r['rows'][name]={'p':q['p'],'set':q['set'],'coffins':q['h']['extra']['coffins'],'obstacles':q['h']['obstacles']}
   horse=next(x for x in q['set']['records'] if x['kind']=='horse');xx,zz=horse['x'],horse['z'];side=q['set']['side']
   look(p,xx-side*2.3,zz-2.1,math.atan2(side*2.3,2.1));screenshot(p,name+'-paper')
   p.evaluate("qa.camera(0,0,0,0);qa.key('w',true);qa.step(24);qa.key('w',false)")
   r['rows'][name]['motion']=p.evaluate('()=>{let p=qa.inspect();return [p.x,p.z,p.steps,p.yaw,p.pitch]}')
   if kind=='art' and name=='candidate':
    target=lambda z:6*math.sin(z*.041)+3*math.sin(z*.083)
    dx=target(zz-2.1)-xx;dz=-2.1;dot=(math.cos(horse['ang'])*dx-math.sin(horse['ang'])*dz)/math.hypot(dx,dz);assert dot>.999
    r['forward_dot']=dot
   if kind=='grave' and name=='candidate':
    g=p.evaluate('qa.graveDetails()');assert len(g['records'])==15 and g['ready'];r['grave']=g
    for a in [x for x in g['records'] if x['portrait']]:
     fx,fz=a['front'];look(p,a['x']+fx*1.55,a['z']+fz*1.55,math.atan2(-fx,-fz),.22)
     assert p.locator('#grave-talk').is_visible();p.locator('#grave-talk').tap()
     assert p.evaluate('qa.graveDetails().reply.id')==a['id'];screenshot(p,'grave-'+str(a['id']))
     look(p,0,0,0);assert not p.locator('#grave-talk').is_visible()
   if kind=='coffin':
    bed=next(a for a in q['h']['extra']['coffins'] if a['kind']=='ajar')
    look(p,bed['x'],bed['z']-1.65,0,.22);screenshot(p,name+'-coffin')
    if name=='candidate':
     assert p.locator('#coffin-rest').is_visible()
     before=p.evaluate('qa.inspect()');p.locator('#coffin-rest').tap();assert p.evaluate('qa.coffinRest().resting')
     p.evaluate("qa.key('w',true);qa.step(24);qa.key('w',false)")
     assert p.evaluate('qa.inspect().x')==before['x'] and p.evaluate('qa.inspect().z')==before['z']
     screenshot(p,'sleep');p.locator('#coffin-wake').tap();after=p.evaluate('qa.inspect()')
     assert not p.evaluate('qa.coffinRest().resting') and all(before[k]==after[k] for k in ('x','z','yaw','pitch','steps'))
     look(p,0,0,0);assert not p.locator('#coffin-rest').is_visible()
   c.close()
  b.close()
 a=r['rows']['baseline'];d=r['rows']['candidate'];assert a['motion']==d['motion'] and a['obstacles']==d['obstacles'] and a['coffins']==d['coffins']
 assert d['p']['triangles']<=172000 and not r['errors'];r['pass']=True
finally:
 (E/'report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
