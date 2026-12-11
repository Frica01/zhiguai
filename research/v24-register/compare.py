import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];orders=[];errors=[];audio=None
old=json.loads(pathlib.Path('_base/red-report.json').read_text());assert not old['errors'] and len(old['walk'])==34
def read(p):return p.evaluate('()=>({p:qa.inspect(),g:qa.gait(),v:qa.perspective(),story:qa.roadStory(),visitor:qa.visitors(),f:qa.festival(),hall:qa.mortuary(),gate:qa.gateArt()})')
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/S.html',wait_until='load')
  p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.locator('#pause').tap();p.locator('#restart').tap()
  d=read(p);h=d['hall'];base=old['rows']['R'][0]
  assert d['p']['meshes']==386 and d['p']['triangles']==165500 and h['meshes']==base['hall']['meshes']+2
  assert h['obstacles']==base['hall']['obstacles'] and [x for x in h['bounds'] if x['name'] not in ('hall register binding','hall register page')]==base['hall']['bounds']
  assert h['register']['ready'] and abs(h['register']['center'][1]-h['register']['tableTop']-.035)<1e-8
  assert d['f']==base['f'] and d['gate']==base['gate'] and not p.locator('#hall-inspect').is_visible()
  audio=hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest();assert audio=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
  ax,ay,az=h['tablet'];sx,sz=h['seal']['sensor']
  for order in [('tablet','seal'),('seal','tablet')]:
   for i,t in enumerate(order):
    if t=='tablet':cam(p,ax,az-1.25,0,.10)
    else:cam(p,sx,sz,0,.55)
    d=read(p);assert d['hall']['target']==t and p.locator('#hall-inspect').is_visible()
    assert p.locator('#hall-inspect').inner_text()==('查看牌位' if t=='tablet' else '查看封条')
    p.locator('#hall-inspect').tap();d=read(p);rows.append(d);assert d['hall']['linked']==(i==1) and not d['hall']['registerRead']
    shot(p,'-'.join(order)+'-'+t)
   cam(p,ax,az-1.25,0,.40);assert p.locator('#hall-inspect').inner_text()=='翻看残簿'
   p.locator('#hall-inspect').tap();d=read(p);assert d['hall']['registerRead'] and d['hall']['linked']
   assert '无名客，夜半入庄' in p.locator('#hall-clue').inner_text();shot(p,'-'.join(order)+'-register')
   rows.append(d)
   p.locator('#pause').tap();assert not p.locator('#hall-clue').is_visible();before=read(p);p.evaluate('qa.step(20)');assert read(p)==before
   p.locator('#resume').tap();assert p.locator('#hall-clue').is_visible()
   cam(p,0,0);assert not p.locator('#hall-inspect').is_visible() and not p.locator('#hall-clue').is_visible() and read(p)['hall']['registerRead']
   orders.append(order)
   p.locator('#pause').tap();p.locator('#restart').tap();d=read(p);assert not d['hall']['registerRead'] and not d['hall']['linked'] and not d['f']['bursts'] and d['p']['z']==0
  assert not errors,errors;c.close();b.close()
finally:
 (E/'register-report.json').write_text(json.dumps({'rows':rows,'orders':orders,'audio_sha256':audio,'errors':errors,'scope':'new optional third clue with both existing clue orders; no repeat prior route and art tests'},indent=2))
