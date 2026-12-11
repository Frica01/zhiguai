import pathlib,json,math,hashlib
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};motion=[];errors=[];deltas=[];walk=[];story=[];captures=[]
old=json.loads(pathlib.Path('_base/density-report.json').read_text())
assert len(old['walk'])==50 and len(old['flight'])==40 and len(old['motion'])==30 and not old['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def safe(d):
 x,z=d['p']['x'],d['p']['z'];assert all(not(abs(x-o['x'])<o['w']/2+.27-1e-8 and abs(z-o['z'])<o['d']/2+.27-1e-8) for o in d['h']['obstacles'])
def capture(p):
 d=read(p);story.append(d)
 k=d['s']['active']
 if d['s']['visible'] and k in ('register','ending','chapter') and k not in captures:
  assert not p.locator('#hall-clue').is_visible()
  assert p.locator('#road-story').inner_text()==d['s']['text']
  shot(p,'M-'+k);captures.append(k)
 return d
def wait(p,k):
 for i in range(150):
  d=capture(p)
  if d['s']['active']==k and d['s']['visible']:return d
  step(p,4)
 raise AssertionError((k,read(p)['s']))
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('N','M','N2'):
   c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('N' if label=='N2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
   p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   h=read(p)['h'];hx,hy,hz=h['center'];rows[label]=[]
   for name,x,z,yaw,pitch in [('wide',hx,103.8,0,-.04),('table',hx,109.55,0,.42),('detail',hx,110.12,0,.53)]:
    cam(p,x,z,yaw,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}');d=read(p);rows[label].append(d);shot(p,label+'-'+name)
    assert d['p']['elapsed']==0 and d['p']['meshes']<=520 and d['p']['triangles']<=172000
   if label=='M':
    a=read(p)['h']['altar'];x,y,z=a['table']['center'];ls=a['oilLamps'];assert len(ls)==2 and [q['side'] for q in ls]==[-1,1]
    assert abs(ls[0]['center'][0]+ls[1]['center'][0]-2*x)<1e-9 and all(abs(q['center'][1]-y)<1e-9 and abs(q['center'][2]-(z-.27))<1e-9 and abs(q['center'][0]-q['candle'][0])<1e-9 for q in ls)
    assert len(a['flames'])==4 and all(sum(v['name']==n for v in a['bounds'])==2 for n in ('kerosene lamp reservoir','kerosene glass upper','kerosene small flame','altar candle flame'))
    for i in range(24):
     step(p,2);q=read(p)['h']['altar'];motion.append(q['flames'])
     assert all(.82<=f['scale']<=1.18 and .05<f['height']<.135 for f in q['flames'])
     assert q['smoke']['anchor']==q['smoke']['origin']
    assert motion[0]!=motion[-1];shot(p,'M-lamp-motion')
    # Negative case: without reading the register, the exit never completes the chapter.
    cam(p,hx,104.9);step(p,8);d=capture(p);assert not d['s']['chapterComplete'] and not any(e['id']=='ending' for e in d['s']['history'])
    ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
    cam(p,ax,az-1.25,0,.1);safe(read(p));p.locator('#hall-inspect').tap()
    cam(p,sx,sz,0,.55);safe(read(p));p.locator('#hall-inspect').tap()
    cam(p,ax,az-1.25,0,.4);p.locator('#hall-inspect').tap()
    assert read(p)['h']['registerRead'];assert not any(e['id']=='ending' for e in read(p)['s']['history'])
    cam(p,hx,106.8,0,0);step(p,1);wait(p,'register')
    # Walk naturally backwards out of the hall while the register narration is still shown.
    p.keyboard.down('s')
    for i in range(40):
     step(p,1);d=capture(p);safe(d);walk.append(d['p'])
     if d['p']['z']<105.75:break
    p.keyboard.up('s');assert walk[-1]['z']<105.82 and walk[-1]['z']>=101.2
    d=wait(p,'ending');assert d['s']['text']=='小僵尸 · 今夜……就在这里歇一歇吧。'
    p.locator('#pause').tap();before=read(p)['s'];assert not p.locator('#road-story').is_visible();step(p,20);assert read(p)['s']==before
    p.locator('#resume').tap();assert p.locator('#road-story').is_visible()
    d=wait(p,'chapter');assert d['s']['text']=='第一章 · 夜有归处' and not d['s']['chapterComplete']
    for i in range(60):
     step(p,4);d=capture(p)
     if d['s']['chapterComplete']:break
    assert d['s']['chapterComplete'] and captures==['register','ending','chapter']
    cam(p,hx,106.8);step(p,8);cam(p,hx,104.8);step(p,8);d=capture(p)
    assert [e['id'] for e in d['s']['history']].count('ending')==1 and [e['id'] for e in d['s']['history']].count('chapter')==1
    assert hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
    p.locator('#pause').tap();p.locator('#restart').tap();d=read(p)
    assert not d['s']['chapterComplete'] and not d['s']['history'] and not d['h']['registerRead']
   c.close()
  b.close()
 for i,name in enumerate(('wide','table','detail')):
  a,b,c=[rows[k][i] for k in ('N','M','N2')]
  for k in ('f','gate'):assert a[k]==b[k]==c[k]
  for k in ('coffin','extra','obstacles','tablet','seal','register'):assert a['h'][k]==b['h'][k]==c['h'][k],k
  for k in ('image','table','incense','smoke','light'):assert a['h']['altar'][k]==b['h']['altar'][k]==c['h']['altar'][k],k
  assert {k:v for k,v in b['s'].items() if k!='chapterComplete'}==a['s']==c['s']
  assert b['p']['meshes']==a['p']['meshes']+5
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('N','M','N2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(q['return_changed']==0 for q in deltas) and sum(q['changed']>100 for q in deltas)>=2,deltas
 assert not errors,errors
finally:
 (E/'pair-report.json').write_text(json.dumps({'rows':rows,'motion':motion,'walk':walk,'story':story,'captures':captures,'deltas':deltas,'errors':errors},ensure_ascii=False,indent=2))
