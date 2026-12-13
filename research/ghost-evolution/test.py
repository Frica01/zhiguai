import pathlib,json,math,base64,struct,hashlib,sys
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');track=sys.argv[1];r={'track':track,'errors':[],'frames':{},'samples':[]}
def read(p,k):return p.evaluate('k=>qa[k]()',k)
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def look(p,x,z,y=0,pitch=.12):p.evaluate('a=>qa.camera(...a)',[x,z,y,pitch])
def frame(p,n):
 raw=base64.b64decode(p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}").split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 (E/(n+'.png')).write_bytes(raw);r['frames'][n]={'sha':hashlib.sha256(raw).hexdigest(),'size':struct.unpack('>II',raw[16:24])}
def restart(p):
 p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#restart').tap();p.wait_for_function("qa.nightScore().context==='running'")
def boot(b,name):
 c=b.new_context(viewport={'width':844,'height':390},is_mobile=True,has_touch=True,service_workers='block')
 p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
 p.wait_for_function('window.qa?.loading().ready',timeout=90000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running' && qa.suona().ready")
 return c,p
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for name in ('baseline','G'):
   c,p=boot(b,name);q=read(p,'inspect');r[name]=q
   assert read(p,'perspective')['mode']=='first' and q['triangles']<=172000
   if track=='procession':
    v=read(p,'ghostParade');route=v['route'];read(p,'ghostWeather')
    z=route['start']-10;x=p.evaluate('z=>6*Math.sin(z*.041)+3*Math.sin(z*.083)',z)+route['lane']+2.2
    if name=='G':
     assert len(v['figures'])==10 and v['sign']['ready'] and read(p,'perspective')['l2']['retired']
     assert q['triangles']==r['baseline']['triangles']-16000-480+sum(a['triangles'] for a in v['figures'])
    look(p,x,z,0,.1);frame(p,name+'-before');rows=[]
    for j in range(47):
     step(p,10);v=read(p,'ghostParade');rows.append({'parade':v,'weather':read(p,'ghostWeather')})
     if j in (0,3,9,14,22,30,38,46):frame(p,name+'-'+str(j))
     if name=='G' and 0<=v['age']<23:
      assert len([a for a in v['figures'] if a['enabled']])==10 and all(a['clear'] for a in v['figures'])
      for rank in range(5):
       pair=[a for a in v['figures'] if a['rank']==rank]
       assert len(pair)==2 and abs(pair[0]['position'][2]-pair[1]['position'][2])<1e-6 and abs(abs(pair[0]['position'][0]-pair[1]['position'][0])-1.48)<1e-6
      assert v['sign']['alpha']==v['alpha'] and v['alpha']<=.64+1e-9
    r.setdefault('procession',{})[name]=rows
    assert v['played'] and v['said'] and v['age']<0 and v['nodes']==0 and not any(a['enabled'] for a in v['figures']) and v['starts']>0
    if name=='G':
     assert rows[0]['parade']['alpha']<=.12 and max(a['parade']['alpha'] for a in rows)>=.60 and len({a['variant'] for a in v['figures']})==3
     weather=[a['weather'] for a in rows];assert weather[-1]['pulse']==0 and all(a['before']==a['after'] for a in weather if a['pulse']==0)
     assert any(any(b['intensity']>a['intensity'] for b,a in zip(q['before']['lamps'],q['after']['lamps'])) for q in weather if q['pulse']>.3)
     assert any(q['before']['paper']!=q['after']['paper'] for q in weather if q['pulse']>.3)
     assert any(any(b['y']>a['y'] for b,a in zip(q['before']['flames'],q['after']['flames'])) for q in weather if q['pulse']>.3)
     restart(p);look(p,x,z,0,.10);step(p,100);v=read(p,'ghostParade');lead=v['figures'][0]['position'];look(p,lead[0]+.85,lead[2]-4.1,math.atan2(-.85,4.1),.06);frame(p,'G-tablet-front')
     p.locator('#pause').tap();p.wait_for_function("qa.nightScore().context==='suspended'");f=read(p,'ghostParade');assert f['nodes']==0
     p.locator('#hero-info').tap();assert read(p,'heroBook')['open'];step(p,20);assert read(p,'ghostParade')==f;p.locator('#hero-close').tap();p.locator('#resume').tap()
   else:
    h=read(p,'mortuary');hx=h['center'][0]
    roadX=p.evaluate('z=>6*Math.sin(z*.041)+3*Math.sin(z*.083)',88)
    r.setdefault('worldLocks',{})[name]={'obstacles':h['obstacles'],'coffins':h['extra']['coffins'],'cords':h['extra']['cordSurface'],'seal':h['seal'],'mounds':read(p,'moundBudget')}
    look(p,roadX,88,math.pi,-.12);step(p,2);frame(p,name+'-open-road-before')
    look(p,hx,104.2,math.pi,0.05);step(p,2);frame(p,name+'-exterior')
    if name=='G': assert not read(p,'ghostRealm')['unlocked']
    look(p,hx,106.6,math.pi,.05);step(p,2)
    if name=='G':assert read(p,'ghostRealm')['entered'] and not read(p,'ghostRealm')['unlocked']
    p.evaluate("qa.key('w',true)")
    for i in range(100):
     step(p,1)
     if read(p,'inspect')['z']<105.45:break
    p.evaluate("qa.key('w',false)");door=read(p,'inspect');assert door['z']<105.45
    r.setdefault('doorExit',{})[name]={k:door[k] for k in ('x','z','steps')}
    look(p,hx,104.2,math.pi,.05);step(p,65);frame(p,name+'-after')
    look(p,roadX,88,math.pi,-.12);step(p,1);frame(p,name+'-open-road-after')
    if name=='G':
     v=read(p,'ghostRealm');r['realm']=v;assert v['unlocked'] and v['blend']==1 and v['moon'] and not v['originalMoon'] and v['wisps']==8 and v['hidden']==v['canopies']>0 and v['triangles']==18 and q['triangles']==171988
     assert all(a['name'] in ('batch pine needles','pine silhouette') and a['triangles']>0 and not a['enabled'] for a in v['canopyBatches'])
     assert r['worldLocks']['baseline']==r['worldLocks']['G'] and r['doorExit']['baseline']==r['doorExit']['G']
     assert not read(p,'roadStory')['chapterComplete'] and read(p,'roadStory')['endingRoute'] is None
     p.locator('#pause').tap();p.wait_for_function("qa.nightScore().context==='suspended'");step(p,30);assert read(p,'ghostRealm')==v;p.locator('#resume').tap()
     look(p,hx,106.6,0,.05);step(p,65);inside=read(p,'ghostRealm');assert inside['inside'] and inside['blend']==0 and not inside['moon'] and inside['originalMoon'] and inside['hidden']==0;frame(p,'G-interior-neutral')
     look(p,hx,104.2,math.pi,.05);step(p,65);assert read(p,'ghostRealm')['blend']==1
     restart(p);v=read(p,'ghostRealm');assert not v['entered'] and not v['unlocked'] and v['blend']==0 and not v['moon'] and v['originalMoon'] and v['hidden']==0;r['reset']=v
   r.setdefault('end',{})[name]=read(p,'inspect');c.close()
  b.close()
 assert not r['errors'];r['pass']=True
finally:(E/'evolution-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
