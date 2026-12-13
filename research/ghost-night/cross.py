import pathlib,json,math,base64,struct,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');r={'errors':[],'frames':{},'graves':[],'parade':[]}
def read(p,k):return p.evaluate('k=>qa[k]()',k)
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def look(p,x,z,y=0,pitch=.12):p.evaluate('a=>qa.camera(...a)',[x,z,y,pitch])
def frame(p,n):
 raw=base64.b64decode(p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}").split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 (E/(n+'.png')).write_bytes(raw);r['frames'][n]={'sha':hashlib.sha256(raw).hexdigest(),'size':struct.unpack('>II',raw[16:24])}
def reset(p):
 p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#restart').tap();p.wait_for_function("qa.nightScore().context==='running'")
 assert not read(p,'ghostParade')['played'] and not read(p,'heroBook')['open'] and not read(p,'ghostPortrait')['visible']
def book(p):
 p.locator('#pause').tap();p.wait_for_function("qa.nightScore().context==='suspended'")
 before=read(p,'inspect');p.locator('#hero-info').tap();p.wait_for_function('qa.heroBook().image.ready');v=read(p,'heroBook')
 assert v['open'] and v['mode']=='first' and v['paused'] and v['menuMainHidden'] and v['image']['width']==367 and v['image']['height']==860
 assert p.locator('#perspective').count()==0 and p.locator('#hud button').count()==2
 p.evaluate("qa.key('w',true);qa.step(20);qa.key('w',false)");after=read(p,'inspect')
 assert all(before[k]==after[k] for k in ('x','z','steps','elapsed'))
 return v
def closebook(p):
 p.keyboard.press('Escape');assert not read(p,'heroBook')['open'] and p.locator('#menu').is_visible()
 p.locator('#resume').tap();p.wait_for_function("qa.nightScore().context==='running'")
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},is_mobile=True,has_touch=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/G.html');p.wait_for_function('window.qa?.loading().ready',timeout=90000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running' && qa.suona().ready")
  assert read(p,'inspect')['triangles']==171970 and read(p,'perspective')['mode']=='first'
  h=next(a for a in read(p,'paperSet')['records'] if a['kind']=='horse');a=h['ang']+.55
  look(p,h['x']+14*math.cos(a),h['z']-14*math.sin(a),math.atan2(-math.cos(a),math.sin(a)))
  step(p,40);v=read(p,'paperMotionInfo');step(p,5);v2=read(p,'paperMotionInfo');assert not v['active'] and not v2['active'] and v['energy']>.9 and v['root']==v2['root'] and v['vertices']!=v2['vertices'] and read(p,'suona')['starts']==0
  frame(p,'horse-far')
  look(p,h['x']+2.6*math.cos(a),h['z']-2.6*math.sin(a),math.atan2(-math.cos(a),math.sin(a)))
  for i in range(120):
   step(p,1)
   if read(p,'suona')['starts']:break
  near=read(p,'paperMotionInfo');cue=read(p,'suona');assert near['active'] and near['energy']>.52 and cue['starts']==1 and cue['playing'];frame(p,'horse-near')
  look(p,0,0);step(p,20);leave=read(p,'paperMotionInfo');assert leave['energy']>.9 and not read(p,'suona')['playing'];r['horse']={'far':v,'far2':v2,'near':near,'cue':cue,'leave':leave}
  reset(p)
  for g in read(p,'graveDetails')['records']:
   if not g['portrait']:continue
   look(p,g['x']+g['front'][0]*1.35,g['z']+g['front'][1]*1.35,math.atan2(-g['front'][0],-g['front'][1]))
   assert p.locator('#grave-talk').is_visible();p.locator('#grave-talk').tap();v=read(p,'ghostPortrait')
   assert v['visible'] and v['id']==g['id'] and v['text']==read(p,'graveDetails')['reply']['text'];r['graves'].append(v)
   if len(r['graves'])==1:
    r['bookAfterGrave']=book(p);assert not read(p,'ghostPortrait')['visible'];p.locator('#hero-book').screenshot(path=str(E/'hero-after-grave.png'),timeout=45000);closebook(p)
   else:step(p,90)
   assert not read(p,'ghostPortrait')['visible']
  assert len(r['graves'])==3 and len(set(v['svg'] for v in r['graves']))==3
  reset(p)
  route=read(p,'ghostParade')['route'];read(p,'ghostWeather');z=route['start']-10;x=p.evaluate('z=>6*Math.sin(z*.041)+3*Math.sin(z*.083)',z)+route['lane']+1.7
  look(p,x,z,0,.1);frame(p,'parade-before')
  for j in range(47):
   step(p,10);v=read(p,'ghostParade');r['parade'].append({'parade':v,'weather':read(p,'ghostWeather')})
   if j in (5,12,19,27,35,45):frame(p,'parade-'+str(j))
   if j==10:
    r['bookDuringParade']=book(p);frozen=read(p,'ghostParade');assert frozen['nodes']==0 and frozen['age']==v['age'] and frozen['figures']==v['figures']
    step(p,20);assert read(p,'ghostParade')==frozen
    closebook(p)
  assert v['played'] and v['said'] and v['age']<0 and v['nodes']==0 and not any(q['enabled'] for q in v['figures']) and v['starts']>0 and sum(q['triangles'] for q in v['figures'])==480
  assert [e['kind'] for e in v['events']].count('arrive')==[e['kind'] for e in v['events']].count('depart')==1
  weather=[q['weather'] for q in r['parade']];assert max(q['pulse'] for q in weather)>.3 and weather[-1]['pulse']==0 and all(q['before']==q['after'] for q in weather if q['pulse']==0)
  assert any(any(b['intensity']>a['intensity'] for b,a in zip(q['before']['lamps'],q['after']['lamps'])) for q in weather if q['pulse']>.3)
  assert any(q['before']['paper']!=q['after']['paper'] for q in weather if q['pulse']>.3)
  assert any(any(b['y']>a['y'] for b,a in zip(q['before']['flames'],q['after']['flames'])) for q in weather if q['pulse']>.3)
  reset(p);r['final']=read(p,'inspect');assert r['final']['triangles']==171970 and read(p,'perspective')['mode']=='first' and not r['errors']
  c.close();b.close()
 r['pass']=True
finally:(E/'cross-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
