import pathlib,json,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[]
base=json.loads(pathlib.Path('_base/pair-report.json').read_text());assert not base['errors'] and base['story'][-1]['s']['chapterComplete']
def read(p):return p.evaluate('()=>({p:qa.inspect(),m:qa.mobile(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival()})')
def rec(p,name):d=read(p);rows.append({'name':name,**d});return d
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def physical(p,x,y):
 r=p.locator('#mobile-stage').bounding_box();rot=read(p)['m']['rotation']
 return (r['x']+r['width']-y,r['y']+x) if rot==90 else (r['x']+y,r['y']+r['height']-x) if rot==-90 else (r['x']+x,r['y']+y)
def touch(cdp,p,t,pts):
 cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':physical(p,x,y)[0],'y':physical(p,x,y)[1],'id':i} for i,x,y in pts]})
def verify(p,cdp):
 a=read(p);w,h=a['m']['width'],a['m']['height'];assert w>=h
 touch(cdp,p,'touchStart',[(1,w*.22,h*.70)]);assert read(p)['m']['moveId'] is not None
 touch(cdp,p,'touchMove',[(1,w*.22,h*.70-38)])
 assert read(p)['m']['joy']['y']<-.5
 touch(cdp,p,'touchStart',[(1,w*.22,h*.70-38),(2,w*.70,h*.55)])
 touch(cdp,p,'touchMove',[(1,w*.22,h*.70-38),(2,w*.76,h*.58)])
 d=rec(p,'simultaneous');assert d['m']['views']==1 and d['m']['joy']['y']<-.5 and abs(d['p']['yaw']-a['p']['yaw'])>.05
 p.evaluate('qa.step(12)');assert math.hypot(read(p)['p']['x']-a['p']['x'],read(p)['p']['z']-a['p']['z'])>.1
 touch(cdp,p,'touchEnd',[]);d=rec(p,'released');assert d['m']['moveId'] is None and d['m']['views']==0 and d['m']['joy']=={'x':0,'y':0}
 # Two right fingers change only FOV; remaining finger cannot produce a yaw jump.
 a=read(p);touch(cdp,p,'touchStart',[(3,w*.62,h*.48),(4,w*.78,h*.48)])
 touch(cdp,p,'touchMove',[(3,w*.54,h*.48),(4,w*.88,h*.48)])
 d=rec(p,'pinch');assert d['m']['fov']<a['m']['fov']-.05 and d['p']['yaw']==a['p']['yaw'] and d['p']['x']==a['p']['x'] and d['p']['z']==a['p']['z']
 touch(cdp,p,'touchEnd',[(3,w*.54,h*.48)]);touch(cdp,p,'touchMove',[(3,w*.63,h*.60)]);assert read(p)['p']['yaw']==a['p']['yaw']
 touch(cdp,p,'touchEnd',[]);p.locator('#reset-view').tap();assert read(p)['m']['fov']==.95 and read(p)['p']['pitch']==0
 touch(cdp,p,'touchStart',[(5,w*.22,h*.70)]);touch(cdp,p,'touchCancel',[]);assert read(p)['m']['moveId'] is None
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  for width,height in [(844,390),(390,844)]:
   c=b.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True,service_workers='block')
   p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/T.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready')
   shot(p,f'intro-{width}');p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_timeout(700);d=rec(p,'start');assert d['m']['rotation']==0 and d['m']['width']==width and d['m']['height']==height
   assert d['p']['meshes']==513 and d['p']['triangles']==171750 and len(d['h']['extra']['coffins'])==6
   if width<height:
    p.locator('#direction').tap();p.wait_for_timeout(700);d=rec(p,'logical-landscape');assert abs(d['m']['rotation'])==90 and d['m']['width']==height and d['m']['height']==width
   shot(p,f'landscape-{width}')
   cdp=c.new_cdp_session(p);verify(p,cdp)
   p.locator('#pause').tap();assert read(p)['p']['paused'] and read(p)['m']['views']==0
   p.locator('#stick-mode').tap();assert read(p)['m']['fixedStick'];p.locator('#resume').tap();shot(p,f'fixed-{width}')
   p.locator('#pause').tap();p.locator('#stick-mode').tap();p.locator('#resume').tap()
   # Explicit no-API fallback; not a claim of iOS/WeChat hardware coverage.
   p.evaluate("()=>{Object.defineProperty(document.documentElement,'requestFullscreen',{value:undefined,configurable:true});Object.defineProperty(document.documentElement,'webkitRequestFullscreen',{value:undefined,configurable:true})}")
   p.locator('#full').tap();p.wait_for_timeout(700);d=rec(p,'fullscreen-fallback');assert not d['m']['nativeFullscreen'] and d['m']['immersive']=='viewport' and not d['m']['fullscreenPending']
   if width<height:
    p.locator('#direction').tap();p.wait_for_timeout(700);d=rec(p,'portrait-return');assert d['m']['rotation']==0 and d['m']['width']==width;shot(p,'portrait-return')
   p.locator('#pause').tap();p.locator('#restart').tap();d=rec(p,'restart');assert d['p']['z']==0 and d['m']['fov']==.95 and not d['s']['chapterComplete']
   c.close()
  b.close()
 assert not errors,errors
finally:
 (E/'mobile-report.json').write_text(json.dumps({'rows':rows,'errors':errors,'scope':'software Chromium CDP touch, native API missing simulation; not physical Android/iOS/WeChat'},ensure_ascii=False,indent=2))
