import pathlib,json,sys,math
from playwright.sync_api import sync_playwright
E=pathlib.Path('evidence');track=sys.argv[1];r={'track':track,'errors':[],'states':[]}
def look(p,x,z,yaw=0):p.evaluate('a=>qa.camera(...a)',[x,z,yaw,.12])
def grab(p):return p.evaluate('qa.coffinRest()')
def mobile(p):return p.evaluate('qa.mobile()')
def stable(p):return p.evaluate('()=>{const q=qa.inspect();return [q.x,q.z,q.steps,q.elapsed]}')
try:
 with sync_playwright() as w:
  b=w.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
  c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,service_workers='block');p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto('http://127.0.0.1:8769/G.html',wait_until='domcontentloaded')
  if track=='loading' or p.evaluate("!!document.getElementById('load-progress')"):
   p.wait_for_function("window.qa?.loading().ready",timeout=90000)
   r['loading']=p.evaluate('qa.loading()');assert [x['n'] for x in r['loading']['history']]==list(range(8)) and r['loading']['value']==7 and r['loading']['ready']
   assert p.locator('#loading').is_hidden() and p.locator('#start').is_visible()
  p.wait_for_function('window.qa && qa.perspective().l2.textureLoaded && qa.mortuary().altar.image.ready',timeout=90000);p.locator('#start').tap();p.evaluate('qa.start()')
  p.wait_for_function("qa.nightScore().ready && qa.nightScore().context==='running' && qa.suona().ready",timeout=30000)
  assert p.evaluate('qa.inspect().triangles')==171970
  if track=='coffin':
   h=p.evaluate('qa.mortuary()');bed=next(q for q in h['extra']['coffins'] if q['kind']=='ajar');look(p,bed['x'],bed['z']-1.65)
   assert p.locator('#coffin-rest').is_visible();before=stable(p);p.locator('#coffin-rest').tap();assert grab(p)['phase']=='climb-in' and p.locator('#coffin-wake').is_hidden()
   p.keyboard.press('Escape');p.keyboard.down('w')
   for i in range(48):
    p.evaluate('qa.step(1)');v=grab(p);r['states'].append(v)
    if i in [7,23,39,47]:p.screenshot(path=str(E/f'enter-{i}.png'))
   p.keyboard.up('w');r['before']=before;r['asleep']={'stable':stable(p),'state':grab(p),'wake_visible':p.locator('#coffin-wake').is_visible()};assert stable(p)==before and grab(p)['phase']=='asleep' and p.locator('#coffin-wake').is_visible(),r['asleep']
   assert len({tuple(q['camera']) for q in r['states']})>20 and any(q['hands'] for q in r['states'])
   p.locator('#coffin-wake').tap();assert grab(p)['phase']=='climb-out'
   for i in range(45):
    p.evaluate('qa.step(1)');r['states'].append(grab(p))
    if i in [7,22,39,44]:p.screenshot(path=str(E/f'exit-{i}.png'))
   r['after']={'stable':stable(p),'state':grab(p)};assert grab(p)['phase']=='idle' and not grab(p)['resting'] and stable(p)==before,r['after']
   assert p.evaluate('qa.nightScore().starts')==1 and p.evaluate('qa.nightScore().zone')!='rest'
   p.evaluate('qa.step(1)');r['resumed']=stable(p);assert r['resumed'][:3]==before[:3] and abs(r['resumed'][3]-before[3]-.05)<1e-9,r['resumed']
  elif track=='mobile':
   session=c.new_cdp_session(p)
   def touch(kind,pts):session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in pts]})
   assert mobile(p)['fixedStick']==False
   touch('touchStart',[(1,140,100)]);assert mobile(p)['moveId'] is None and mobile(p)['views']==1;touch('touchEnd',[])
   touch('touchStart',[(1,100,295)]);assert mobile(p)['moveId'] is not None;touch('touchMove',[(1,100,255)]);assert mobile(p)['joy']['y']<-.8
   touch('touchStart',[(1,100,255),(2,650,180)]);assert mobile(p)['views']==1
   p.evaluate('qa.step(10)');touch('touchCancel',[]);assert mobile(p)['moveId'] is None and mobile(p)['views']==0 and mobile(p)['joy']=={'x':0,'y':0}
   assert p.locator('#hud button').count()==2;p.locator('#pause').tap();assert p.locator('#menu').is_visible() and p.locator('#advanced-settings').is_hidden()
   p.screenshot(path=str(E/'menu.png'));p.locator('#advanced-toggle').tap();assert p.locator('#stick-mode').is_visible();p.locator('#stick-mode').tap();assert mobile(p)['fixedStick'];p.locator('#stick-mode').tap();p.locator('#resume').tap();assert p.locator('#menu').is_hidden() and p.locator('#advanced-settings').is_hidden()
   p.set_viewport_size({'width':390,'height':844});p.wait_for_function('qa.mobile().height>qa.mobile().width');p.screenshot(path=str(E/'portrait.png'))
   p.locator('#pause').tap();p.screenshot(path=str(E/'portrait-menu.png'));p.locator('#direction').tap();p.wait_for_function('qa.mobile().rotation!==0');assert mobile(p)['joy']=={'x':0,'y':0};p.locator('#resume').tap()
   r['mobile']=mobile(p)
  else:
   assert p.evaluate('qa.nightScore().starts')==1
   p.screenshot(path=str(E/'ready.png'))
  r['final']=p.evaluate('()=>({triangles:qa.inspect().triangles,score:qa.nightScore(),cue:qa.suona(),mobile:qa.mobile()})')
  assert r['final']['triangles']==171970 and not r['errors']
  c.close();b.close()
 r['pass']=True
finally:(E/'report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
