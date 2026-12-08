from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence';checks=[]
def check(name,v):checks.append({'test':name,'pass':bool(v)});assert v,name
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':390,'height':844},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()')
 state=lambda:pg.evaluate('qa.inspect()')
 check('startup visible before play',state()['input']['startup'] and state()['mode']=='title')
 pg.screenshot(path=str(out/'mobile-startup.png'))
 pg.evaluate("()=>{document.documentElement.requestFullscreen=()=>Promise.reject(new Error('test denial'));}")
 pg.locator('#startImmersive').tap();pg.wait_for_function("qa.inspect().display.rotation===90 && !!document.getElementById('displayNote').textContent")
 check('immersive fallback landscape',not state()['input']['startup'] and not state()['display']['fullscreen'])
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();check('floating default',state()['input']['mode']=='floating')
 cdp=pg.context.new_cdp_session(pg)
 def pt(x,y,i=1):return {'x':390-y,'y':x,'id':i}
 def touch(kind,points):cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':points})
 def step(n=1):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 a=state()['player'];touch('touchStart',[pt(120,270)]);check('origin follows touch',state()['input']['active'] and abs(state()['input']['origin']['x']-120)<2)
 touch('touchMove',[pt(120,224)]);step(5);check('rotated floating forward',state()['player'][2]<a[2]-.45 and abs(state()['player'][0]-a[0])<.05)
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'mobile-floating.png'))
 touch('touchEnd',[]);a=state()['player'];step(5);check('release stops movement',not state()['input']['active'] and state()['player']==a)
 touch('touchStart',[pt(215,310)]);touch('touchMove',[pt(175,310)]);step(3);check('different touch origin and left movement',abs(state()['input']['origin']['x']-215)<2 and state()['player'][0]<a[0]-.25)
 touch('touchCancel',[]);check('cancel clears stick',not state()['input']['active'])
 # Right-half two-finger gesture remains independent; close zoom cap is 250%.
 touch('touchStart',[pt(480,155,1),pt(520,155,2)]);touch('touchMove',[pt(370,155,1),pt(740,155,2)]);touch('touchEnd',[])
 pg.evaluate('qa.draw()');check('pinch zoom capped',abs(state()['camera']['radius']-5)<1e-6 and abs(state()['input']['zoom']-2.5)<1e-6)
 pg.screenshot(path=str(out/'mobile-zoom250.png'));pg.locator('#viewReset').tap();check('reset original zoom',state()['camera']['radius']==12.5)
 touch('touchStart',[pt(140,270)]);touch('touchMove',[pt(140,225)]);pg.set_viewport_size({'width':844,'height':390});pg.wait_for_function('qa.inspect().display.rotation===0');check('resize clears floating stick',not state()['input']['active']);touch('touchEnd',[])
 check('no page errors',not errors);b.close()
(out/'mobile-immersion-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print(checks)
