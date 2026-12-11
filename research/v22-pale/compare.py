import pathlib,json,hashlib,math,statistics
from PIL import Image,ImageChops,ImageFilter
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows={};errors=[];deltas=[];motion=[];journey=[];clues=[];audio=None
old=json.loads(pathlib.Path('_soft/soft-report.json').read_text());assert len(old['motion'])==16 and not old['errors']
gate=json.loads(pathlib.Path('_gate/gate-report.json').read_text());assert len(gate['movement'])==60 and not gate['errors']
seal=json.loads(pathlib.Path('_seal/uv-report.json').read_text());assert not seal['errors']
base=json.loads(pathlib.Path('_base/integration-report.json').read_text());assert len(base['route'])==136 and len(base['local'])==65 and not base['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),visitor:qa.visitors(),story:qa.roadStory(),f:qa.festival(),hall:qa.mortuary(),gate:qa.gateArt?qa.gateArt():null})')
def road(z):return 6*math.sin(z*.041)+3*math.sin(z*.083)
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def turn(p,delta):
 dx=delta/.0033
 if abs(dx)<.3:return
 p.mouse.move(420,160);p.mouse.down();p.mouse.move(420+dx,160);p.mouse.up()
def go(p,x,z,limit=110):
 p.keyboard.down('w')
 for k in range(limit):
  d=read(p);px,pz=d['p']['x'],d['p']['z']
  if math.hypot(x-px,z-pz)<.45:break
  target=math.atan2(x-px,z-pz);delta=(target-d['p']['yaw']+math.pi)%(2*math.pi)-math.pi
  turn(p,max(-.6,min(.6,delta)));step(p,2);d=read(p);journey.append(d)
  px,pz=d['p']['x'],d['p']['z'];assert all(not(abs(px-b['x'])<b['w']/2+.27-1e-8 and abs(pz-b['z'])<b['d']/2+.27-1e-8) for b in d['hall']['obstacles'])
 p.keyboard.up('w');step(p,8);d=read(p);assert math.hypot(d['p']['x']-x,d['p']['z']-z)<.7,(x,z,d['p']);return d
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for label in ('M','N','M2','H'):
   c=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:8769/'+('M' if label=='M2' else label)+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
   rows[label]=[]
   for name,x,z,pitch in [('approach',road(99),89,-.04),('gate',road(99),94,-.10),('close',road(99)-1.8,95.2,-.17)]:
    cam(p,x,z,0,pitch);p.evaluate('()=>{for(let i=0;i<4;i++)qa.render()}')
    d=read(p);assert d['p']['elapsed']==0
    assert d['p']['meshes']==(332 if label=='H' else 313) and d['p']['triangles']==(157646 if label=='H' else 157448)
    rows[label].append(d);shot(p,label+'-'+name)
   if label=='H':
    assert d['gate']==gate['rows']['G'][2]['gate']
    assert d['hall']['obstacles']==base['route'][0]['hall']['obstacles'] and d['hall']['bounds'][:-1]==base['route'][0]['hall']['bounds']
    assert d['hall']['seal']['ready'] and not d['hall']['linked']
    audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio==base['audio_sha256']
    cam(p,road(99),95,0,0);hx,hy,hz=d['hall']['center'];ax,ay,az=d['hall']['tablet'];cx,cz=d['hall']['seal']['sensor']
    go(p,hx,104.7);shot(p,'H-hall-entry')
    go(p,hx,107.0);go(p,ax,108.8);q=go(p,ax,az-1.25)
    assert q['hall']['target']=='tablet';p.locator('#hall-inspect').tap();q=read(p);assert q['hall']['observed'] and not q['hall']['linked'];clues.append(q);shot(p,'H-tablet')
    go(p,hx,107.0);q=go(p,cx,cz);assert q['hall']['target']=='seal'
    p.locator('#hall-inspect').tap();q=read(p);assert q['hall']['linked'] and q['hall']['sealObserved'];clues.append(q);shot(p,'H-seal-linked')
    cam(p,road(99),95,0,0)
    for i in range(110):
     step(p,4);q=read(p);motion.append(q['f']);assert q['hall']['linked']
     if q['f']['active']>=14:shot(p,'H-gust');break
    assert max(v['active'] for v in motion)>=14
    p.locator('#pause').tap();before=read(p);step(p,20);assert before==read(p)
    p.locator('#restart').tap();q=read(p);assert q['p']['z']==0 and not q['hall']['linked'] and not q['f']['bursts']
   c.close()
  browser.close()
 for i,name in enumerate(('approach','gate','close')):
  a,b,c,h=[rows[k][i] for k in ('M','N','M2','H')]
  for k in ('g','v','story','visitor','f','hall'):assert a[k]==b[k]==c[k],k
  assert b['f']==h['f'] and b['g']==h['g'] and b['story']==h['story']
  ims=[Image.open(E/f'{k}-{name}.png').convert('RGB') for k in ('M','N','M2')]
  diff=lambda x,y:sum(1 for q in ImageChops.difference(x,y).getdata() if max(q)>5)
  deltas.append({'view':name,'changed':diff(ims[0],ims[1]),'return_changed':diff(ims[0],ims[2])})
 assert all(d['changed']>100 and d['return_changed']==0 for d in deltas),deltas
 ref=Image.open('_soft/J-gate.png').convert('RGB');mask=Image.new('L',ref.size);mask.putdata([255 if min(q)>175 and max(q)-min(q)<45 and 20<=i//ref.width<=170 else 0 for i,q in enumerate(ref.getdata())]);mask=mask.filter(ImageFilter.MinFilter(7));ix=[i for i,m in enumerate(mask.getdata()) if m];assert len(ix)>100
 def stats(label):
  px=list(Image.open(E/f'{label}-gate.png').convert('RGB').getdata());y=[.2126*px[i][0]+.7152*px[i][1]+.0722*px[i][2] for i in ix];rgb=[statistics.mean(px[i][k] for i in ix) for k in range(3)]
  return {'pixels':len(y),'mean':statistics.mean(y),'std':statistics.pstdev(y),'rgb':rgb}
 uniform={k:stats(k) for k in ('M','N')}
 assert uniform['N']['mean']>=uniform['M']['mean']+25 and 215<=uniform['N']['mean']<=248 and uniform['N']['std']<8 and uniform['N']['rgb'][2]>=uniform['N']['rgb'][0]-2,uniform
 assert not errors,errors
finally:
 (E/'pale-report.json').write_text(json.dumps({'rows':rows,'deltas':deltas,'uniform':locals().get('uniform'),'journey':journey,'clues':clues,'motion':motion,'audio_sha256':audio,'errors':errors},indent=2))
