import pathlib,json,math,hashlib
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');rows=[];errors=[];journey=[];clues=[]
old=json.loads(pathlib.Path('_base/mobile-report.json').read_text());assert len(old['rows'])==14 and not old['errors']
def read(p):return p.evaluate('()=>({p:qa.inspect(),m:qa.mobile(),h:qa.mortuary(),s:qa.roadStory(),f:qa.festival()})')
def rec(p,n):
 d=read(p);rows.append({'name':n,**d});return d
def shot(p,n):p.screenshot(path=str(E/(n+'.png')))
def cam(p,x,z,yaw=0,pitch=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,pitch])
def step(p,n):p.evaluate('n=>qa.step(n)',n)
def safe(d):
 x,z=d['p']['x'],d['p']['z'];assert all(not(abs(x-o['x'])<o['w']/2+.27-1e-8 and abs(z-o['z'])<o['d']/2+.27-1e-8) for o in d['h']['obstacles'])
def phys(p,x,y):
 r=p.locator('#mobile-stage').bounding_box();rot=read(p)['m']['rotation']
 return (r['x']+r['width']-y,r['y']+x) if rot==90 else (r['x']+y,r['y']+r['height']-x) if rot==-90 else (r['x']+x,r['y']+y)
def touch(cdp,p,t,pts):
 cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':phys(p,x,y)[0],'y':phys(p,x,y)[1],'id':i} for i,x,y in pts]})
def no_overlap(p):
 a=p.locator('#hint').bounding_box();b=p.locator('#credit').bounding_box()
 assert a['x']+a['width']<=b['x'] or b['x']+b['width']<=a['x'] or a['y']+a['height']<=b['y'] or b['y']+b['height']<=a['y'],(a,b)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  # Same portrait viewport before/after: actual boxes, actual screenshots.
  for name in ('T','U'):
   c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8769/'+name+'.html',wait_until='load')
   p.wait_for_function('!!window.qa && qa.perspective().l2.textureLoaded');p.locator('#start').tap();p.evaluate('qa.start()');p.wait_for_timeout(700);shot(p,name+'-portrait')
   if name=='T':c.close();continue
   no_overlap(p);rec(p,'portrait-clean')
   # Actual native fullscreen request from gesture; test exit and retain orientation choice.
   p.locator('#full').tap();p.wait_for_function('!qa.mobile().fullscreenPending')
   d=rec(p,'native-enter');assert d['m']['nativeFullscreen'] and d['m']['immersive']=='native';shot(p,'U-native-full')
   p.locator('#full').tap();p.wait_for_function('!qa.mobile().fullscreenPending && !qa.mobile().nativeFullscreen')
   d=rec(p,'native-exit');assert not d['m']['orientationLocked'] and d['m']['immersive']=='viewport'
   # Simulated rejected native request, not a real device claim.
   p.evaluate("()=>Object.defineProperty(document.documentElement,'requestFullscreen',{value:()=>Promise.reject(new DOMException('denied','NotAllowedError')),configurable:true})")
   p.locator('#full').tap();p.wait_for_function('!qa.mobile().fullscreenPending');d=rec(p,'native-denied')
   assert not d['m']['nativeFullscreen'] and d['m']['immersive']=='viewport';shot(p,'U-denied')
   assert d['m']['width']>=d['m']['height']
   cdp=c.new_cdp_session(p);w,h=d['m']['width'],d['m']['height']
   # Actual touch approach to original half-open coffin, then original clue taps and natural exit.
   h0=d['h'];hx,hy,hz=h0['center'];op=h0['extra']['coffins'][2]
   p.wait_for_function('qa.mortuary().extra.scare.audioReady')
   cam(p,op['x']-.95,106.25,.15,.28)
   touch(cdp,p,'touchStart',[(1,w*.22,h*.70)]);touch(cdp,p,'touchMove',[(1,w*.22,h*.70-42)])
   for i in range(35):
    step(p,1);d=read(p);safe(d);journey.append(d)
    if d['h']['extra']['scare']['events']:break
   touch(cdp,p,'touchEnd',[]);assert d['h']['extra']['scare']['events'][0]['audio']
   for i in range(42):step(p,1)
   assert not read(p)['h']['extra']['scare']['active']
   ax,ay,az=h0['tablet'];sx,sz=h0['seal']['sensor']
   for t,x,z,pitch in [('tablet',ax,az-1.25,.1),('seal',sx,sz,.55),('register',ax,az-1.25,.4)]:
    cam(p,x,z,0,pitch);safe(read(p));p.locator('#hall-inspect').tap();clues.append(read(p));shot(p,'U-'+t)
   assert clues[-1]['h']['registerRead']
   cam(p,hx,106.8);step(p,1)
   touch(cdp,p,'touchStart',[(2,w*.22,h*.65)]);touch(cdp,p,'touchMove',[(2,w*.22,h*.65+42)])
   for i in range(40):
    step(p,1);d=read(p);safe(d);journey.append(d)
    if d['p']['z']<105.75:break
   touch(cdp,p,'touchEnd',[]);assert d['p']['z']<105.82 and d['p']['z']>=101.2
   for i in range(200):
    step(p,4);d=read(p)
    if d['s']['active']=='chapter':shot(p,'U-chapter')
    if d['s']['chapterComplete']:break
   assert d['s']['chapterComplete'] and d['m']['moveId'] is None
   rec(p,'chapter-touch-complete')
   # Rotating while touch is active releases ownership.
   touch(cdp,p,'touchStart',[(3,w*.22,h*.70)]);assert read(p)['m']['moveId'] is not None
   p.set_viewport_size({'width':844,'height':390});p.wait_for_timeout(700);d=rec(p,'layout-release')
   assert d['m']['moveId'] is None and d['m']['views']==0 and d['m']['joy']=={'x':0,'y':0}
   touch(cdp,p,'touchEnd',[])
   p.locator('#pause').tap();p.locator('#restart').tap();assert not read(p)['s']['chapterComplete'] and not read(p)['h']['registerRead']
   assert read(p)['p']['meshes']==513 and read(p)['p']['triangles']==171750
   assert hashlib.sha256(json.dumps(p.evaluate("['crow','bat'].map(k=>qa.ambiencePCM(k))"),separators=(',',':')).encode()).hexdigest()=='4fca389b8bf868a3429924fd2e49a391873085e6c36f83105f468a6c10208247'
   c.close()
  b.close()
 assert not errors,errors
finally:
 (E/'mobile-final-report.json').write_text(json.dumps({'rows':rows,'journey':journey,'clues':clues,'errors':errors,'scope':'Chromium native fullscreen enter/exit, simulated rejection, actual touch approach/exit and clue taps from controlled camera probes; no full natural road or physical device claim'},ensure_ascii=False,indent=2))
