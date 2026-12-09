from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math
root=Path('journey-evidence');root.mkdir(exist_ok=True)
checks=[];errors=[];captures={}
def check(name,value):
 checks.append({'name':name,'pass':bool(value)})
 (root/'progress.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
 assert value,name
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 ctx=browser.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
 page=ctx.new_page()
 page.on('pageerror',lambda e:(errors.append(str(e)),(root/'page-errors.json').write_text(json.dumps(errors,ensure_ascii=False))))
 page.goto('http://127.0.0.1:8767/?qa=1',wait_until='load')
 try:page.wait_for_function("document.querySelector('iframe')?.contentWindow?.__rebirth",timeout=15000)
 except Exception:
  (root/'startup.json').write_text(json.dumps(page.evaluate("""()=>({errors:[],frame:!!document.querySelector('iframe'),engine:typeof document.querySelector('iframe')?.contentWindow?.BABYLON,ready:document.querySelector('iframe')?.contentDocument?.readyState,qa:!!document.querySelector('iframe')?.contentWindow?.__rebirth})"""),indent=2));page.screenshot(path=str(root/'startup-failed.png'));raise
 def f():return page.locator('iframe').content_frame
 def snap(api):return page.evaluate(f"document.querySelector('iframe').contentWindow.{api}.inspect()")
 def advance(api,n=1):page.evaluate(f"document.querySelector('iframe').contentWindow.{api}.advance({n})")
 def axis(api,k,n):
  page.evaluate("document.querySelector('iframe').contentWindow.focus()")
  page.keyboard.down(k)
  try:advance(api,n)
  finally:page.keyboard.up(k)
 def go(api,x,z):
  cur=snap(api)['player']
  if api=='__rebirth' and x==2.45 and z==-3.3 and cur[2]>-3.2:
   if abs(cur[0])>.04:axis(api,'a' if cur[0]>0 else 'd',round(abs(cur[0])/.0775))
   cur=snap(api)['player'];axis(api,'s',round(abs(z-cur[2])/.0775))
  cur=snap(api)['player']
  for k,d in [('x',x-cur[0]),('z',z-cur[2])]:
   if abs(d)>.04:axis(api,('d' if d>0 else 'a') if k=='x' else ('w' if d>0 else 's'),round(abs(d)/.0775))
  advance(api)
  pos=snap(api)['player'];check(api+' reachable '+str((x,z)),math.hypot(pos[0]-x,pos[2]-z)<.14)
 def act(api):
  check(api+' action available '+str(snap(api)['state']['phase']),f().locator('#act').is_enabled())
  f().locator('#act').tap();advance(api,2)
 def shoot(api,n):
  captures[n]=snap(api);page.screenshot(path=str(root/(n+'.png')));(root/'captures.json').write_text(json.dumps(captures,ensure_ascii=False,indent=2))
 api='__rebirth'
 check('chapter I begins naturally and no early market button',snap(api)['state']['phase']==0 and not f().locator('#enterMarket').is_visible())
 shoot(api,'01-village-arrival')
 go(api,-1.4,-3.45);act(api);go(api,2.45,-3.3);act(api);advance(api,50)
 go(api,-2.45,1.55);act(api);act(api);go(api,2.45,-3.3);act(api);advance(api,100)
 go(api,0,4.1);act(api)
 check('actual first chapter ending and transition button',snap(api)['state']['ending']==1 and f().locator('#enterMarket').is_visible())
 shoot(api,'02-village-ending');f().locator('#enterMarket').tap()
 page.wait_for_function("document.querySelector('iframe')?.contentWindow?.__market",timeout=15000)
 api='__market';start=snap(api);check('chapter II natural handoff, one active iframe',page.evaluate('__journey.inspect()')=={'chapter':2,'transitions':2,'frames':1} and start['state']['phase']==0 and start['engine']['renderer'])
 check('market budget',start['mesh']<=500 and start['triangles']<=160000)
 shoot(api,'03-market-arrival')
 def atmos():return page.evaluate("document.querySelector('iframe').contentWindow.__market.atmosphereInspect()")
 def setatmos(v,cam=False):page.evaluate(f"document.querySelector('iframe').contentWindow.__market.setAtmosphere({str(v).lower()},{str(cam).lower()})")
 from PIL import Image,ImageChops,ImageStat
 # B/A/B: same enhanced camera and same simulation instant; separately compare original camera.
 initial=atmos();check('real photograph decoded as runtime texture',initial['photo']['dimensions']==[1024,768] and initial['photo']['enabled'] and len(initial['photo']['source'])==64)
 page.screenshot(path=str(root/'atmos-B.png'));setatmos(False);a=atmos();page.screenshot(path=str(root/'atmos-A.png'));setatmos(True);restore=atmos();page.screenshot(path=str(root/'atmos-B-restored.png'))
 diff=ImageChops.difference(Image.open(root/'atmos-B.png').convert('RGB'),Image.open(root/'atmos-B-restored.png').convert('RGB'))
 ab=ImageChops.difference(Image.open(root/'atmos-B.png').convert('RGB'),Image.open(root/'atmos-A.png').convert('RGB'))
 (root/'atmos-comparison.json').write_text(json.dumps({'B':initial,'A':a,'restored':restore,'restore_bbox':diff.getbbox(),'difference_bbox':ab.getbbox()},indent=2))
 check('atmos fixed camera B/A/B exact restoration',initial==restore and a['camera']==initial['camera'] and not diff.getbbox() and bool(ab.getbbox()))
 setatmos(False,True);page.screenshot(path=str(root/'atmos-original-camera.png'));setatmos(True,True)
 check('new closer composition is independent of puzzle state',snap(api)['state']==start['state'] and atmos()['camera']['fov']<.76)
 # Save the exact camera/geometry record before asserting, and independently
 # reject the observed white-material regression even if A/B/A restores exactly.
 final_camera=atmos()
 (root/'atmos-camera-coverage.json').write_text(json.dumps(final_camera,indent=2))
 check('real distant photo covers all four camera rays and earth extends stage',final_camera['photo']['edgeClear']>1 and final_camera['photo']['terrain'])
 sky_patch=Image.open(root/'atmos-B.png').convert('L').crop((320,8,580,45))
 stat=ImageStat.Stat(sky_patch)
 luminance={'mean':stat.mean[0],'stddev':stat.stddev[0],'near_white_fraction':sum(sky_patch.histogram()[245:])/(sky_patch.width*sky_patch.height)}
 (root/'atmos-photo-visible-pixels.json').write_text(json.dumps(luminance,indent=2))
 check('photographic sky patch retains visible tonal detail, not white fill',20<luminance['mean']<190 and luminance['stddev']>1 and luminance['near_white_fraction']<.01)
 # Real touch joystick and input events; no state injection.
 page.evaluate("""()=>{const d=document.querySelector('iframe').contentDocument;window.touchLog=[];for(const n of ['pointerdown','pointerup'])d.addEventListener(n,e=>{if(e.target.closest('#pad,#act,#choiceConfirm'))window.touchLog.push({type:n,trusted:e.isTrusted,pointer:e.pointerType,id:e.target.closest('#pad,#act,#choiceConfirm').id})},true)}""")
 cdp=ctx.new_cdp_session(page);r=f().locator('#pad').bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2
 cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y-27,'id':1}]});advance(api,16);cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});advance(api)
 check('actual market touch movement',snap(api)['player'][2]>start['player'][2]+.4)
 page.wait_for_function("document.querySelector('iframe').contentWindow.__market.atmosphereInspect().audio.ready",timeout=8000)
 go(api,0,-4.8)
 check('one location-triggered crow takeoff',atmos()['crow']['triggers']==1 and atmos()['crow']['stage']=='flight')
 samples=[]
 for k in range(12):
  advance(api,5);samples.append(atmos())
  if k==5:shoot(api,'atmos-crow-in-flight')
 f().locator('#pause').tap();paused=atmos();advance(api,80);held=atmos()
 check('crow motion and flight clock freeze during pause',paused['crow']==held['crow'])
 f().locator('#resume').tap()
 for k in range(26):advance(api,5);samples.append(atmos())
 (root/'crow-flight.json').write_text(json.dumps(samples,indent=2))
 flying=[q['crow'] for q in samples if q['crow']['stage']=='flight']
 check('crow wing motion and upward passage',len(flying)>12 and min(q['bounds'][0] for q in flying)>4.4 and max(q['position'][1] for q in flying)>6 and len({round(q['wings'][0],3) for q in flying})>8)
 check('all sampled actual flying crow vertices inside normal viewport',all(q['vertexCount']>100 and q['projected'][0]>1 and q['projected'][1]>1 and q['projected'][2]<q['viewport'][0]-1 and q['projected'][3]<q['viewport'][1]-1 for q in flying))
 check('spatial panner tracks actual crow and listener coordinates',all(q['audio']['panner'] and max(abs(x-y) for x,y in zip(q['audio']['panner']['position'],q['crow']['position']))<1e-5 and q['audio']['listener'] is not None for q in samples if q['crow']['stage']=='flight'))
 check('real crow audio decoded and started exactly once',atmos()['audio']['ready'] and atmos()['audio']['played']==1 and atmos()['audio']['frames']>1000 and atmos()['audio']['panner']['rolloff']>0 and not atmos()['audio']['error'])
 check('crow returns scene to quiet, no repeated trigger',atmos()['crow']['stage']=='gone' and not atmos()['crow']['visible'] and atmos()['crow']['triggers']==1)
 shoot(api,'atmos-after-crow')
 go(api,2.35,2.55);check('cannot skip clue and lamp',f().locator('#act').is_disabled() and snap(api)['state']['phase']==0)
 go(api,-2.25,-2.5);act(api);check('sedan gives mountain clue',snap(api)['state']['clue'] and snap(api)['state']['phase']==1);shoot(api,'04-sedan-clue')
 go(api,2.35,-1.25);act(api);v=snap(api);check('lamp reveals both actual seal textures',v['state']['lit'] and v['light']>.7 and all(q['revealed'] for q in v['notes']));shoot(api,'05-shadow-lamp')
 go(api,-2.35,2.55);act(api);s=snap(api);advance(api,50);v=snap(api)
 check('choice pauses exact market simulation',s==v and s['state']['paused'] and s['state']['pending']=='false');shoot(api,'06-false-name')
 f().locator('#resume').tap();check('cancel leaves name unchosen',snap(api)['state']['pending'] is None and snap(api)['state']['wrong']==0)
 act(api);f().locator('#choiceConfirm').tap();check('wrong seal is recoverable without progression',snap(api)['state']['phase']==2 and snap(api)['state']['wrong']==1 and not snap(api)['exitOpen'])
 go(api,2.35,2.55);act(api);shoot(api,'07-true-name');f().locator('#choiceConfirm').tap()
 check('matching seal opens exit exactly once',snap(api)['state']['chosen']=='mountain' and snap(api)['exitOpen'] and snap(api)['state']['phase']==3)
 go(api,0,6.65);act(api);check('second chapter concludes once',snap(api)['state']['finished'] and snap(api)['state']['ending']==1);shoot(api,'08-market-ending')
 f().locator('#resume').tap();check('ending cannot repeat',f().locator('#act').is_disabled() and snap(api)['state']['ending']==1)
 before=snap(api);advance(api,100);after=snap(api);check('no runtime geometry growth',before['mesh']==after['mesh']==start['mesh'] and before['triangles']==after['triangles']==start['triangles'])
 check('market figures and lanterns animate',before['figures']!=after['figures'] and before['lanterns']!=after['lanterns'])
 check('crow never retriggers after later journey',atmos()['crow']['triggers']==1 and atmos()['audio']['played']==1)
 for w,h in [(667,375),(844,390),(1280,720)]:
  page.set_viewport_size({'width':w,'height':h});advance(api,6)
  for sel in ['#act','#pad','#pause']:
   r=f().locator(sel).bounding_box();check(f'{w} {sel} inside viewport',r['x']>=0 and r['y']>=0 and r['x']+r['width']<=w+1 and r['y']+r['height']<=h+1)
  check(f'{w} photographic distance covers viewport',atmos()['photo']['edgeClear']>1)
  shoot(api,'09-viewport-'+str(w))
 events=page.evaluate('window.touchLog');check('trusted touch interaction',all(any(e['type']==typ and e['trusted'] and e['pointer']=='touch' and e['id']==target for e in events) for typ in ['pointerdown','pointerup'] for target in ['pad','act','choiceConfirm']))
 f().locator('#pause').tap();f().locator('#restart').tap();page.wait_for_function("document.querySelector('iframe')?.contentWindow?.__market && document.querySelector('iframe').contentWindow.__market.inspect().state.phase===0")
 check('market restart resets state and replaces frame',snap(api)['state']['wrong']==0 and page.evaluate('__journey.inspect()')['frames']==1)
 f().locator('#pause').tap();f().locator('#backVillage').tap();page.wait_for_function("document.querySelector('iframe')?.contentWindow?.__rebirth")
 check('return to chapter I starts clean',snap('__rebirth')['state']['phase']==0 and page.evaluate('__journey.inspect()')['frames']==1)
 check('no browser page errors',not errors)
 (root/'results.json').write_text(json.dumps({'checks':checks,'start':start,'captures':captures,'errors':errors,'events':events,'note':'Real software WebGL, no physical GPU claim'},ensure_ascii=False,indent=2))
 browser.close()
 # Independent, empty process; assert actual offline wrapper and no HTTP requests.
 browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
 ctx=browser.new_context(viewport={'width':844,'height':390},offline=True);page=ctx.new_page();requests=[];offerrors=[]
 page.on('request',lambda r:requests.append(r.url[:200]));page.on('pageerror',lambda e:offerrors.append(str(e)))
 try:
  page.goto(Path('journey-dist/index.html').resolve().as_uri()+'?qa=1',wait_until='load')
  page.wait_for_function("document.querySelector('iframe')?.contentWindow?.__rebirth",timeout=15000)
  check('offline journey boots exact chapter I',page.evaluate("document.querySelector('iframe').contentWindow.__rebirth.inspect().mesh") ==333)
  check('offline journey no HTTP and no pageerror',not offerrors and not any(r.startswith(('http://','https://')) for r in requests))
  page.screenshot(path=str(root/'10-offline-arrival.png'))
 finally:
  (root/'offline.json').write_text(json.dumps({'requests':requests,'errors':offerrors,'checks':checks},ensure_ascii=False,indent=2));browser.close()
 (root/'results.json').write_text(json.dumps({'checks':checks,'start':start,'captures':captures,'errors':errors,'events':events},ensure_ascii=False,indent=2))
