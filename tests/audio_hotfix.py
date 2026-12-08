from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math,wave,array,base64,io
out=Path(__file__).resolve().parent.parent/'evidence';out.mkdir(exist_ok=True);checks=[];metrics={};captures=[]
def check(n,v):
 checks.append({'test':n,'pass':bool(v)});(out/'audio-hotfix-results.json').write_text(json.dumps({'checks':checks,'metrics':metrics},ensure_ascii=False,indent=2));assert v,n
def pcm(raw):
 with wave.open(io.BytesIO(raw)) as w:
  a=array.array('h',w.readframes(w.getnframes()));return {'rms':math.sqrt(sum(x*x for x in a)/len(a))/32768,'peak':max(map(abs,a))/32768}
def signal(pg,ms=600):
 q=pg.evaluate('(ms)=>qa.soundCapture(ms)',ms);captures.append(q);(out/'audio-hotfix-live-pcm.json').write_text(json.dumps(captures));a=[x for w in q['windows'] for x in w['master']];return {'rms':math.sqrt(sum(x*x for x in a)/len(a)),'peak':max(map(abs,a))}
with sync_playwright() as p:
 b=launch_browser(p);errors=[]
 for profile,size,entry in [('landscape',(844,390),None),('portrait',(390,844),'startPortrait'),('immersive',(390,844),'startImmersive')]:
  pg=b.new_page(viewport={'width':size[0],'height':size[1]},has_touch=True,is_mobile=True,device_scale_factor=2);pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg)
  state=lambda:pg.evaluate('qa.inspect()')
  check(profile+' fresh no sound before gesture',not state()['sound']['unlocked'])
  if entry:pg.locator('#'+entry).tap()
  pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();pg.wait_for_function("qa.inspect().sound.context==='running' && qa.inspect().sound.voices===2");pg.wait_for_timeout(1200)
  q=signal(pg);metrics[profile]=q;check(profile+' natural realtime PCM',.015<q['rms']<.4 and q['peak']<.92)
  pg.locator('#menuOpen').tap();pg.wait_for_timeout(800);check(profile+' truthful status',pg.locator('#soundStatus').inner_text()=='音频引擎已启动')
  pg.locator('#soundPreview').tap();pg.wait_for_function("qa.inspect().sound.previewCount===1");q=signal(pg,400);metrics[profile+'preview']=q;check(profile+' audible menu test',q['rms']>.025 and q['peak']<.92)
  pg.screenshot(path=str(out/('audio-hotfix-'+profile+'.png')))
  pg.locator('#menuClose').tap();check(profile+' preview canceled',state()['sound']['previewVoices']==0)
  # Gesture sign via actual CDP touch; coordinates in logical screen.
  pg.evaluate('qa.stop()');pg.locator('#viewReset').tap();before=state()['camera'];rot=state()['display']['rotation'];cdp=pg.context.new_cdp_session(pg)
  x,y=(195,450) if rot else (size[0]*.72,size[1]*.40)
  def swipe(d):
   cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]})
   for i in range(1,7):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x-d*i/6 if rot else x,'y':y if rot else y+d*i/6,'id':1}]})
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  swipe(35);after=state()['camera'];check(profile+' downward drag higher camera',after['beta']<before['beta']-.12 and abs(after['alpha']-before['alpha'])<.02)
  swipe(-35);check(profile+' upward drag lower camera',state()['camera']['beta']>after['beta']+.12)
  if profile=='landscape':
   for k in range(1,6):
    a=base64.b64decode(pg.evaluate('(k)=>qa.soundRender(k,1,false,false)',k));c=base64.b64decode(pg.evaluate('(k)=>qa.soundRender(k,1,false,true)',k));x1,x2=pcm(a),pcm(c);db=20*math.log10(x2['rms']/x1['rms']);metrics['scene'+str(k)]={'A':x1,'B':x2,'gain_db':db};(out/('hotfix-A-%d.wav'%k)).write_bytes(a);(out/('hotfix-B-%d.wav'%k)).write_bytes(c)
    check('scene %d original and protected output A/B'%k,6<db<10 and x2['peak']<.92)
   pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))}")
   pg.wait_for_function("qa.inspect().sound.context==='suspended'");pg.evaluate("()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}");pg.wait_for_function("qa.inspect().sound.context==='running'");pg.locator('#modalGo').tap();pg.evaluate('qa.step(.05)');check('foreground keeps original loops',state()['sound']['starts']==1)
  pg.close()
 # Fail on all first gestures using constructor injection; then genuine trusted retry.
 pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg)
 pg.evaluate("()=>{window.NativeAC=window.AudioContext;window.AudioContext=function(){throw Error('simulated mobile audio construction failure')}}")
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();pg.locator('#menuOpen').tap();check('failure is visible',pg.locator('#soundStatus').inner_text().includes('失败') if False else '失败' in pg.locator('#soundStatus').inner_text())
 pg.screenshot(path=str(out/'audio-hotfix-blocked.png'));pg.evaluate('()=>{window.AudioContext=window.NativeAC;}');pg.locator('#soundMode').tap();pg.wait_for_function("qa.inspect().sound.context==='running' && !qa.inspect().sound.blocked");check('explicit recovery truthful',pg.locator('#soundStatus').inner_text()=='音频引擎已启动');pg.screenshot(path=str(out/'audio-hotfix-recovered.png'))
 pg.locator('#soundPreview').tap();pg.wait_for_function("qa.inspect().sound.previewCount===1");q=signal(pg,400);metrics['recovery']=q;check('recovery actual output',q['rms']>.025 and q['peak']<.92)
 pg.locator('#soundMode').tap();pg.wait_for_timeout(250);check('mute cancels preview',pg.evaluate('qa.inspect().sound.previewVoices')==0 and pg.evaluate('qa.inspect().ux.muted'))
 pg.locator('#soundPreview').tap();check('preview respects mute',pg.evaluate('qa.inspect().sound.previewCount')==1)
 pg.locator('#soundMode').tap();pg.locator('#menuClose').tap();pg.wait_for_timeout(1200);check('unmute actual output',signal(pg)['rms']>.015)
 check('no page errors',not errors);b.close()
print(checks,metrics)
