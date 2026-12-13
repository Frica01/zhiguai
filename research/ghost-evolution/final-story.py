import pathlib,json,sys,math,base64,struct,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');track=sys.argv[1];r={'track':track,'errors':[],'routes':[]}
def frame(p,name):
 # The locked engine enables preserveDrawingBuffer; capture the actual WebGL frame
 # directly after scene.render, avoiding the browser compositor screenshot timeout.
 data=p.evaluate("()=>{qa.render();return document.getElementById('view').toDataURL('image/png')}")
 assert data.startswith('data:image/png;base64,')
 raw=base64.b64decode(data.split(',',1)[1],validate=True)
 assert raw[:8]==b'\x89PNG\r\n\x1a\n' and len(raw)>20000
 width,height=struct.unpack('>II',raw[16:24]);assert width>0 and height>0
 (E/(name+'.png')).write_bytes(raw)
 return {'sha256':hashlib.sha256(raw).hexdigest(),'width':width,'height':height,'bytes':len(raw),'source':'rendered WebGL canvas'}
def inspect(p):return p.evaluate('qa.roadStory()')
def look(p,x,z,yaw=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,.12])
def reset(p):
 p.locator('#pause').tap();p.locator('#advanced-toggle').tap();p.locator('#restart').tap()
 assert not inspect(p)['chapterComplete'] and not inspect(p)['history']
 p.wait_for_function("qa.nightScore().context==='running'")
def read_book(p,order):
 h=p.evaluate('qa.mortuary()');t=h['tablet'];q=h['seal']['sensor']
 targets={'tablet':[t[0],t[2]-1.25],'seal':q}
 for k in order+['tablet']:
  look(p,*targets[k]);assert p.evaluate('qa.mortuary().target')==k
  p.locator('#hall-inspect').tap()
 assert p.evaluate('qa.mortuary().registerRead')
 return h
def sleep(p,bed):
 look(p,bed['x'],bed['z']-1.65);assert p.locator('#coffin-rest').is_visible()
 p.locator('#coffin-rest').tap();p.evaluate('qa.step(48)');assert p.evaluate('qa.coffinRest().phase')=='asleep'
 p.locator('#coffin-wake').tap();p.evaluate('qa.step(45)');assert p.evaluate('qa.coffinRest().phase')=='idle'
def drain(p,label):
 texts=[]
 for i in range(100):
  p.evaluate('qa.step(10)');v=inspect(p)
  if v['active'] and v['visible'] and (not texts or texts[-1]['id']!=v['active']):
   texts.append({'id':v['active'],'text':v['text']})
   if v['active'] in ['ending','chapter']:
    caption=p.locator('#road-story')
    assert caption.is_visible() and caption.inner_text()==v['text']
    texts[-1]['dom']=caption.inner_text()
    texts[-1]['frame']=frame(p,f'{label}-{v["active"]}')
  if v['chapterComplete']:break
 assert inspect(p)['chapterComplete'],inspect(p)
 return texts
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/G.html')
  p.wait_for_function('window.qa?.loading().ready',timeout=90000);p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running' && qa.suona().ready",timeout=30000)
  h=p.evaluate('qa.mortuary()');bed=next(x for x in h['extra']['coffins'] if x['kind']=='ajar');center=h['center'][0]
  if track in ('story','all'):
   sleep(p,bed);assert inspect(p)['rested'] and not inspect(p)['chapterComplete'] and inspect(p)['endingRoute'] is None
   reset(p)
   for route,order in [('rest',['seal','tablet']),('exit',['tablet','seal'])]:
    # Positions are injected to exercise actual UI, not a claimed natural full playthrough.
    read_book(p,order)
    if route=='rest':sleep(p,bed)
    else:
     look(p,center,107.1);p.evaluate('qa.step(1)');look(p,center,103.5);p.evaluate('qa.step(1)')
    assert inspect(p)['endingRoute']==route,inspect(p)
    assert not inspect(p)['chapterComplete']
    if not p.locator('#hall-clue').is_hidden():look(p,center,103.5)
    texts=drain(p,route);v=inspect(p)
    ids=[x['id'] for x in v['history']];assert ids.index('register')<ids.index('ending')<ids.index('chapter') and v['completionCount']==1
    assert any(t['id']=='ending' and ('棺中一梦' in t['text'] if route=='rest' else '天色将晓' in t['text']) for t in texts)
    p.evaluate('qa.step(120)');assert inspect(p)['completionCount']==1 and p.evaluate('qa.inspect().running')
    restored=p.evaluate('qa.ghostRealm()');assert restored['blend']==0 and not restored['moon'] and restored['originalMoon'] and restored['hidden']==0
    r['routes'].append({'route':route,'story':v,'texts':texts});reset(p)
  if track in ('dawn','all'):
   look(p,center,103.5);p.evaluate('qa.render()');night=p.evaluate('qa.finaleDawn()');assert night['progress']==0
   r['dawn']={'night':night,'samples':[],'nightFrame':frame(p,'night')}
   p.evaluate('qa.step(60)');assert p.evaluate('qa.finaleDawn()')==night
   read_book(p,['tablet','seal']);look(p,center,107.1);p.evaluate('qa.step(1)');look(p,center,103.5);p.evaluate('qa.step(1)')
   samples=r['dawn']['samples']
   for i in range(140):
    p.evaluate('qa.step(5)');d=p.evaluate('qa.finaleDawn()');samples.append(d)
    if not inspect(p)['chapterComplete']:
     assert d['progress']==0 and d['hemi']==night['hemi'] and d['moon']==night['moon']
     if p.evaluate('qa.ghostRealm().blend')==0:assert d==night
    else:
     v=p.evaluate('qa.ghostRealm()');assert v['blend']==0 and not v['moon'] and v['originalMoon'] and v['hidden']==0
    if d['progress']>=1:break
   assert samples[-1]['progress']==1 and all(a['progress']<=b['progress'] for a,b in zip(samples,samples[1:]))
   assert samples[-1]['hemi']>night['hemi'] and samples[-1]['moon']<night['moon']
   r['dawn']['dawnFrame']=frame(p,'dawn');assert r['dawn']['dawnFrame']['sha256']!=r['dawn']['nightFrame']['sha256'] and r['dawn']['dawnFrame']['width']==r['dawn']['nightFrame']['width'] and r['dawn']['dawnFrame']['height']==r['dawn']['nightFrame']['height']
   p.locator('#pause').tap();d=p.evaluate('qa.finaleDawn()');p.evaluate('qa.step(10)');assert p.evaluate('qa.finaleDawn()')==d;p.locator('#resume').tap()
   reset(p);assert p.evaluate('qa.finaleDawn()')==night
  r['final']=p.evaluate('()=>({triangles:qa.inspect().triangles,score:qa.nightScore(),cue:qa.suona(),loading:qa.loading()})')
  assert r['final']['triangles']==157116 and not r['errors'] and r['final']['loading']['ready']
  c.close();b.close()
 r['pass']=True
finally:(E/'finale-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
