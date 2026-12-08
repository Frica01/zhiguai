from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path(__file__).resolve().parent.parent/'evidence';checks=[]
def check(name,v):checks.append({'test':name,'pass':bool(v)});assert v,name
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()');pg.locator('#modalGo').click();pg.locator('#introSkip').click()
 state=lambda:pg.evaluate('qa.inspect()')
 def step(n):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 def run(key,n):pg.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[key,n])
 check('clean HUD and core actions',pg.locator('#menuOpen').is_visible() and pg.locator('#viewReset').is_visible() and pg.locator('#jump').is_visible() and not any(pg.locator('#'+x).is_visible() for x in ['reset','pause','full','joyMode','screenToggle','stats']))
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'ux-hud.png'))
 run('a',12);step(1)
 if state()['near']=='coffin':pg.locator('#interact').click()
 pg.mouse.move(430,160);pg.mouse.down();pg.mouse.move(480,180,steps=5);pg.mouse.up()
 pg.mouse.move(440,160);pg.mouse.wheel(0,-300)
 before=state();pg.locator('#menuOpen').click();check('menu pauses without scene change',state()['mode']=='menu' and state()['ux']['panel']=='menu' and not pg.locator('#advancedSettings').is_visible())
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'ux-menu.png'))
 run('w',30);check('menu stops world and input',state()['player']==before['player'] and state()['elapsed']==before['elapsed'] and state()['ecology']==before['ecology'])
 pg.locator('#advancedToggle').click();check('advanced expands',pg.locator('#reset').is_visible() and pg.locator('#stats').is_visible())
 pg.locator('#reset').click();check('restart requires explicit confirmation',state()['ux']['panel']=='restart' and state()['mode']=='menu' and pg.locator('#resetCancel').is_visible())
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'ux-restart.png'));step(30)
 pg.locator('#resetCancel').click();after=state()
 fields=['player','camera','chapter','stage','elapsed','total','collected','items','lore','npc','ward','ecology','room','memories','meshes','triangles']
 check('cancel exact gameplay state',after['mode']=='playing' and all(before[k]==after[k] for k in fields))
 step(3);check('no stale movement',state()['player']==before['player'])
 pg.locator('#menuOpen').click();check('advanced closed by default',not pg.locator('#advancedSettings').is_visible())
 pg.locator('#soundMode').click();check('mute setting',state()['ux']['muted'] and state()['ux']['gain']==0)
 pg.locator('#masterVolume').fill('37');pg.locator('#soundMode').click();check('master volume setting',state()['ux']['volume']==37 and abs(state()['ux']['gain']-.37)<1e-8)
 pg.locator('#joyMode').click();check('switch fixed controls',state()['input']['mode']=='fixed')
 pg.locator('#menuClose').click();run('w',3);check('new movement resumes',state()['player']!=before['player'])
 pg.locator('#menuOpen').click();pg.locator('#advancedToggle').click();pg.locator('#reset').click();pg.locator('#resetConfirm').click();check('confirmed restart uses original intro',state()['mode']=='intro' and state()['total']==0 and not state()['lore'] and state()['ux']['panel']=='closed')
 pg.locator('#introSkip').click();check('settings survive restart',state()['ux']['volume']==37 and state()['input']['mode']=='fixed')
 pg.reload();pg.wait_for_function('window.qa');check('settings persist locally',state()['ux']['volume']==37 and not state()['ux']['muted'] and state()['input']['mode']=='fixed')
 # Independent physical portrait -> logical landscape. CDP touch gestures, not forced scroll.
 pg2=b.new_page(viewport={'width':390,'height':844},has_touch=True);pg2.on('pageerror',lambda e:errors.append(str(e)));load_game(pg2);pg2.evaluate('qa.stop()');pg2.locator('#startManual').tap();pg2.locator('#modalGo').tap();pg2.locator('#introSkip').tap();pg2.locator('#menuOpen').tap()
 cdp=pg2.context.new_cdp_session(pg2);scroll=pg2.locator('#settingsScroll')
 def swipe():
  r=scroll.bounding_box();y=r['y']+r['height']*.45;x=r['x']+r['width']*.20
  cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]})
  for i in range(1,9):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+r['width']*.66*i/8,'y':y,'id':1}]})
  cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 swipe();check('rotated touch scroll',scroll.evaluate('(e)=>e.scrollTop')>0)
 pg2.locator('#advancedToggle').tap();check('rotated advanced tap after swipe',pg2.locator('#advancedSettings').is_visible())
 swipe();swipe();check('rotated scroll reaches bottom',scroll.evaluate('(e)=>e.scrollTop+e.clientHeight>=e.scrollHeight-3'))
 pg2.evaluate('qa.draw()');pg2.screenshot(path=str(out/'ux-rotated-menu.png'))
 pg2.locator('#reset').tap();check('rotated restart confirmation',pg2.locator('#resetCancel').is_visible())
 pg2.locator('#resetCancel').tap();check('rotated cancel returns to game',pg2.evaluate('qa.inspect().mode')=='playing')
 check('no page errors',not errors);b.close()
(out/'experience-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print(checks)
