import pathlib,json,hashlib,base64,sys
from playwright.sync_api import sync_playwright
P=pathlib.Path('evidence');build=json.loads((P/'build.json').read_text());r={'errors':[],'views':[]}
def snap(p):return p.evaluate("()=>{const a=qa.inspect();return {x:a.x,z:a.z,steps:a.steps,elapsed:a.elapsed,mode:qa.perspective().mode}}")
def capture(p,name):
 # Actual DOM + canvas screenshot; no generated mock.
 p.screenshot(path=str(P/(name+'.png')),timeout=45000)
 return hashlib.sha256((P/(name+'.png')).read_bytes()).hexdigest()
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/G.html');p.wait_for_function('window.qa?.loading().ready',timeout=90000)
  p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running'")
  assert p.locator('#perspective').count()==0 and p.locator('#hud button').count()==2 and p.evaluate('qa.perspective().mode')=='first'
  assert p.evaluate('qa.inspect().triangles')==171490
  for width,height in [(844,390),(390,844),(667,375)]:
   p.set_viewport_size({'width':width,'height':height});p.wait_for_function('a=>qa.mobile().width===a[0] && qa.mobile().height===a[1]',arg=[width,height])
   p.evaluate("qa.key('w',true);qa.step(3);qa.key('w',false)")
   p.locator('#pause').tap();p.wait_for_function("qa.nightScore().context==='suspended'");before=snap(p);p.locator('#hero-info').tap()
   p.wait_for_function('qa.heroBook().image.ready')
   v=p.evaluate('qa.heroBook()');assert v['open'] and v['paused'] and v['menuMainHidden'] and v['mode']=='first' and v['image']['width']==367 and v['image']['height']==860
   assert v['rect']['x']>=-1 and v['rect']['y']>=-1 and v['rect']['right']<=width+1 and v['rect']['bottom']<=height+1
   assert all(x in v['text'] for x in ['无名','初醒的小僵尸','无名牌位','更多身世'])
   p.evaluate("qa.key('w',true);qa.step(20);qa.key('w',false)");assert snap(p)==before and p.evaluate('qa.mobile().moveId') is None
   v['viewport']=[width,height];v['screenshot']=capture(p,f'hero-{width}x{height}');r['views'].append(v)
   p.locator('#hero-book').evaluate('(e)=>e.scrollTop=e.scrollHeight')
   if width<height: r['portrait_scroll']=p.locator('#hero-book').evaluate('(e)=>({top:e.scrollTop,height:e.scrollHeight,client:e.clientHeight})')
   p.keyboard.press('Escape');assert not p.evaluate('qa.heroBook().open') and p.locator('#menu').is_visible() and snap(p)==before
   p.locator('#hero-info').tap();p.locator('#hero-close').tap();assert p.locator('#hero-info').is_visible() and not p.evaluate('qa.heroBook().open')
   p.locator('#resume').tap();p.wait_for_function("qa.nightScore().context==='running'")
   assert p.locator('#menu').is_hidden() and p.evaluate('qa.perspective().mode')=='first'
  h=p.evaluate('qa.mortuary()');bed=next(x for x in h['extra']['coffins'] if x['kind']=='ajar')
  p.evaluate('a=>qa.camera(...a)',[bed['x'],bed['z']-1.65,0,.12]);assert p.locator('#coffin-rest').is_visible();p.locator('#coffin-rest').tap();p.evaluate('qa.step(48)');assert p.evaluate('qa.coffinRest().phase')=='asleep'
  p.locator('#coffin-wake').tap();p.evaluate('qa.step(45)');assert p.evaluate("qa.coffinRest().phase==='idle' && qa.perspective().mode==='first'")
  r['arm']=p.evaluate('qa.armFit()');assert r['arm']['first'] and r['arm']['fit'] and r['arm']['enabled'] and all(a['minZ']>.055 and a['maxY']<-1.02 for a in r['arm']['rings'])
  r['final']=p.evaluate('qa.inspect()');assert r['final']['triangles']==171490
  assert not r['errors'];c.close();b.close()
 r['pass']=True
finally:(P/'hero-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
