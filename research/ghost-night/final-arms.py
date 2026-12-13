import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');r={'errors':[],'views':[],'coffin':[]}
import base64,struct,hashlib
def frame(p,name):
 raw=base64.b64decode(p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}").split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 (E/(name+'.png')).write_bytes(raw)
 return {'sha256':hashlib.sha256(raw).hexdigest(),'size':struct.unpack('>II',raw[16:24])}
def state(p):return p.evaluate('qa.coffinRest()')
def stable(p):return p.evaluate('()=>{const q=qa.inspect();return [q.x,q.z,q.steps,q.elapsed]}')
def ringcheck(a):
 assert a['fit'] and a['first'] and a['enabled'] and all(x['vertices']==153 and x['minZ']>.055 and x['maxY']<-1.02 for x in a['rings']),a
def curve(p,profile):
 a=p.evaluate('qa.armCurve()');assert a['profile']==profile,a
 for x in a['arms']:
  assert x['finite'] and x['cuffExact'] and x['maxVertexError']<1e-6 and x['proposed']<x['old']*.80,x
 return a
def clearance(v,bed):
 # Conservative camera-center radius against actual rim, floor and lid envelope.
 x,y,z=v['camera'];dx=x-bed['x'];dy=y-bed['y'];dz=z-bed['z']
 if dy<.75:
  assert -.35+.065<=dx<=-.05-.065 and abs(dz)<=.98-.065 and dy>=.085+.065,(v['camera'],bed)
  # Camera descends only after entering opening; reach is fully retracted.
  if dy<.66+.065:assert not v['hands'],v
 if v['hands']:
  assert set(v['armFit']['groups'])=={0},v['armFit']
  ringcheck(v['armFit'])
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('G',):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
   p.wait_for_function('window.qa?.loading().ready',timeout=90000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running' && qa.suona().ready",timeout=30000)
   for width,height in [(844,390),(390,844),(667,375)]:
    p.set_viewport_size({'width':width,'height':height});p.wait_for_function("a=>qa.mobile().width===a[0]&&qa.mobile().height===a[1]",arg=[width,height])
    p.evaluate('qa.camera(0,0,0,0);qa.render()')
    frame(p,f'{name}-{width}x{height}')
    if name=='G':
     a=p.evaluate('qa.armFit()');r['views'].append({'viewport':[width,height],'idle':a});ringcheck(a);r['views'][-1]['curve']=curve(p,'straight')
     p.evaluate("qa.key('w',true)")
     for i in range(16):
      p.evaluate('qa.step(1)');a=p.evaluate('qa.armFit()');r['views'][-1].setdefault('hop',[]).append(a);ringcheck(a);curve(p,'straight')
     p.evaluate("qa.key('w',false);qa.camera(0,0,0,0)")
     assert p.evaluate('qa.inspect().triangles')==171970
   if name=='baseline':c.close();continue
   p.set_viewport_size({'width':844,'height':390});p.wait_for_function('qa.mobile().width===844')
   # User explicitly retired third-person play. Retain first-person and all clearance checks.
   assert p.locator('#perspective').count()==0 and p.evaluate("qa.perspective().mode==='first' && !qa.perspective().avatar")
   r['firstOnly']=p.evaluate('qa.perspective()')
   p.locator('#pause').tap();p.locator('#hero-info').tap();assert p.evaluate('qa.heroBook().open');p.locator('#hero-close').tap();p.locator('#resume').tap();p.evaluate('qa.step(1)')
   ringcheck(p.evaluate('qa.armFit()'));curve(p,'straight')
   p.wait_for_function("qa.nightScore().context==='running'")
   h=p.evaluate('qa.mortuary()');bed=next(x for x in h['extra']['coffins'] if x['kind']=='ajar')
   for label,x,z,yaw in [('front',bed['x'],bed['z']-1.65,0),('side',bed['x']-.98,bed['z']-.35,math.pi/2)]:
    p.evaluate('a=>qa.camera(...a)',[x,z,yaw,.12])
    assert p.locator('#coffin-rest').is_visible(),label
    before=stable(p);rows={'approach':label,'before':before,'frames':[]};r['coffin'].append(rows)
    p.locator('#coffin-rest').tap();assert state(p)['phase']=='climb-in'
    for i in range(48):
     p.evaluate('qa.step(1)');v=state(p);rows['frames'].append(v);clearance(v,bed);curve(p,'cinema')
     if i in [7,23,31,39,47]:frame(p,f'{label}-in-{i}')
    assert state(p)['phase']=='asleep' and stable(p)==before and p.locator('#coffin-wake').is_visible()
    p.locator('#coffin-wake').tap();assert state(p)['phase']=='climb-out'
    for i in range(45):
     p.evaluate('qa.step(1)');v=state(p);rows['frames'].append(v)
     if v['phase']!='idle':clearance(v,bed);curve(p,'cinema')
     if i in [7,14,22,39,44]:frame(p,f'{label}-out-{i}')
    assert state(p)['phase']=='idle' and stable(p)==before and set(p.evaluate('qa.armFit().groups'))=={1}
    ringcheck(p.evaluate('qa.armFit()'));curve(p,'straight');p.evaluate('qa.step(1)');assert stable(p)[:3]==before[:3] and abs(stable(p)[3]-before[3]-.05)<1e-9
   r['final']=p.evaluate('()=>({triangles:qa.inspect().triangles,score:qa.nightScore(),cue:qa.suona(),loading:qa.loading()})')
   assert r['final']['triangles']==171970 and r['final']['score']['starts']==1 and r['final']['loading']['ready']
   c.close()
  b.close()
 assert not r['errors'];r['pass']=True
finally:(E/'clearance-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
