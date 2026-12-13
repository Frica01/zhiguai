import pathlib,json,math,base64,struct,hashlib,sys
from playwright.sync_api import sync_playwright
P=pathlib.Path('evidence');track=sys.argv[1];r={'track':track,'errors':[],'frames':{},'samples':[]}
def frame(p,name):
 raw=base64.b64decode(p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}").split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 (P/(name+'.png')).write_bytes(raw);r['frames'][name]={'sha':hashlib.sha256(raw).hexdigest(),'size':struct.unpack('>II',raw[16:24])}
def look(p,x,z,y=0,pitch=.12):p.evaluate('a=>qa.camera(...a)',[x,z,y,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def read(p,k):return p.evaluate('k=>qa[k]()',k)
def boot(b,name):
 c=b.new_context(viewport={'width':844,'height':390},is_mobile=True,has_touch=True,service_workers='block')
 p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html')
 p.wait_for_function('window.qa?.loading().ready',timeout=90000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running' && qa.suona().ready",timeout=30000)
 return c,p
def restart(p):
 p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#restart').tap();p.wait_for_function("qa.nightScore().context==='running'")
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  names=['baseline','G'] if track in ('avatar','horse') else ['G']
  for n in names:
   c,p=boot(b,n);q=read(p,'inspect');r.setdefault('runtime',{})[n]=q;assert q['triangles']<=172000
   if track=='avatar':
    p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#perspective').tap();p.locator('#resume').tap()
    look(p,0,0,0,.12);v=read(p,'perspective');assert v['mode']=='third' and v['avatar'] and v['l2']['textureLoaded'];r.setdefault('avatar',{})[n]=v;frame(p,n+'-rear')
    look(p,0,0,.7,.24);frame(p,n+'-rear-angle')
    p.evaluate("qa.key('w',true)");step(p,3);frame(p,n+'-hop');p.evaluate("qa.key('w',false)")
    p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#perspective').tap();p.locator('#resume').tap();step(p,1);assert read(p,'perspective')['mode']=='first';r.setdefault('first',{})[n]=read(p,'armFit')
   elif track=='horse':
    h=next(a for a in read(p,'paperSet')['records'] if a['kind']=='horse');a=h['ang']+.55
    look(p,h['x']+14*math.cos(a),h['z']-14*math.sin(a),math.atan2(-math.cos(a),math.sin(a)))
    step(p,40);v=read(p,'paperMotionInfo');frame(p,n+'-far1');step(p,5);v2=read(p,'paperMotionInfo');frame(p,n+'-far2');r.setdefault('horse',{})[n]={'far1':v,'far2':v2}
    assert not v['active'] and not v2['active'] and v2['bursts']==0 and read(p,'suona')['starts']==0
    if n=='G':assert v['energy']>.9 and v['vertices']!=v2['vertices'] and v['root']==v2['root']
    look(p,h['x']+2.6*math.cos(a),h['z']-2.6*math.sin(a),math.atan2(-math.cos(a),math.sin(a)))
    for i in range(120):
     step(p,1)
     if read(p,'suona')['starts']:break
    near=read(p,'paperMotionInfo');r['horse'][n]['near']=near;r['horse'][n]['cue']=read(p,'suona');assert near['active'] and near['energy']>.52 and read(p,'suona')['starts']==1;frame(p,n+'-near')
    look(p,0,0);step(p,20);r['horse'][n]['leave']=read(p,'paperMotionInfo');assert not read(p,'suona')['playing']
    if n=='G':assert r['horse'][n]['leave']['energy']>.9
   elif track=='grave':
    for g in read(p,'graveDetails')['records']:
     if not g['portrait']:continue
     look(p,g['x']+g['front'][0]*1.35,g['z']+g['front'][1]*1.35,math.atan2(-g['front'][0],-g['front'][1]))
     assert p.locator('#grave-talk').is_visible();p.locator('#grave-talk').tap();v=read(p,'ghostPortrait');assert v['visible'] and v['id']==g['id'] and v['text']==read(p,'graveDetails')['reply']['text'];r['samples'].append(v)
     frame(p,'grave-'+str(g['id']));p.locator('#ghost-portrait').screenshot(path=str(P/('portrait-'+str(g['id'])+'.png')),timeout=20000)
     step(p,90);assert not read(p,'ghostPortrait')['visible']
    assert len(r['samples'])==3 and len(set(v['svg'] for v in r['samples']))==3
    p.set_viewport_size({'width':390,'height':844});p.wait_for_function('qa.mobile().height>qa.mobile().width');g=next(g for g in read(p,'graveDetails')['records'] if g['portrait']);look(p,g['x']+g['front'][0]*1.35,g['z']+g['front'][1]*1.35);p.locator('#grave-talk').tap();v=read(p,'ghostPortrait');assert v['visible'] and v['bounds']['width']<=390;p.locator('#ghost-portrait').screenshot(path=str(P/'portrait-mobile.png'),timeout=20000);p.locator('#pause').tap();assert not read(p,'ghostPortrait')['visible']
   else:
    v=read(p,'ghostParade');route=v['route'];look(p,0,0);step(p,20);assert not read(p,'ghostParade')['played']
    if track=='environment':read(p,'ghostWeather')
    z=route['start']-10;x=p.evaluate('z=>6*Math.sin(z*.041)+3*Math.sin(z*.083)',z)+route['lane']+1.7
    look(p,x,z,0,.1);frame(p,'before')
    for j in range(47):
     step(p,10);v=read(p,'ghostParade');r['samples'].append(v if track=='parade' else {'parade':v,'weather':read(p,'ghostWeather')})
     if j in (5,12,19,27,35,45):frame(p,'parade-'+str(j))
    assert v['played'] and v['age']<0 and not any(a['enabled'] for a in v['figures']) and v['nodes']==0 and v['starts']>0 and v['said']
    assert sum(a['triangles'] for a in v['figures'])==480
    assert [a['kind'] for a in v['events']].count('arrive')==[a['kind'] for a in v['events']].count('depart')==1
    if track=='environment':
     weather=[a['weather'] for a in r['samples']];assert max(a['pulse'] for a in weather)>.3 and weather[-1]['pulse']==0
     assert all(a['before']==a['after'] for a in weather if a['pulse']==0)
     assert any(any(b['intensity']>a['intensity'] for b,a in zip(q['before']['lamps'],q['after']['lamps'])) for q in weather if q['pulse']>.3)
     assert any(q['before']['paper']!=q['after']['paper'] for q in weather if q['pulse']>.3)
     assert any(any(b['y']>a['y'] for b,a in zip(q['before']['flames'],q['after']['flames'])) for q in weather if q['pulse']>.3)
    restart(p);assert not read(p,'ghostParade')['played'];r['reset']=read(p,'ghostParade')
   r.setdefault('end',{})[n]=read(p,'inspect');c.close()
  b.close()
 if track=='avatar':
  a,g=r['avatar']['baseline'],r['avatar']['G'];assert a['l2']['triangles']==g['l2']['triangles'] and a['l2']['textureSize']==g['l2']['textureSize'] and a['camera']==g['camera'] and g['l2']['anisotropy']==8
  assert r['frames']['baseline-rear']['size']==r['frames']['G-rear']['size'] and r['frames']['baseline-rear']['sha']!=r['frames']['G-rear']['sha']
  from PIL import Image,ImageStat,ImageChops
  a=Image.open(P/'baseline-rear.png').convert('RGB');g=Image.open(P/'G-rear.png').convert('RGB');d=ImageChops.difference(a,g);bbox=d.getbbox();assert bbox
  ac=a.crop(bbox).convert('L');gc=g.crop(bbox).convert('L');am=ImageStat.Stat(ac).mean[0];gm=ImageStat.Stat(gc).mean[0];r['avatarROI']={'bbox':bbox,'oldLuma':am,'newLuma':gm,'diffMean':ImageStat.Stat(d.crop(bbox)).mean};assert gm>am*1.08
 assert not r['errors'];r['pass']=True
finally:(P/'ghost-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
