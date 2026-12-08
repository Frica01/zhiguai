from harness import load_game, browser_args, launch_browser
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math
root=Path(__file__).resolve().parent.parent/'evidence'
results=[]
def check(name,x):
 results.append({'test':name,'pass':bool(x)});assert x,name
with sync_playwright() as p:
 browser=launch_browser(p)
 page=browser.new_page(viewport={'width':960,'height':540}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 load_game(page);page.wait_for_function('window.qa');page.evaluate('qa.stop()'); page.evaluate('qa.draw()'); page.screenshot(path=str(root/'01-title.png'))
 state=lambda:page.evaluate('qa.inspect()')
 def run(k,n):
  page.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[k,n])
 def move(x,z):
  for i in range(4):
   px,_,pz=state()['player']; speed=3.35 if state()['stage'] else 2.8
   if abs(px-x)>.12:run('d' if x>px else 'a',round(abs(px-x)/speed/.05))
   px,_,pz=state()['player'];
   if abs(pz-z)>.12:run('w' if z<pz else 's',round(abs(pz-z)/speed/.05))
   if state()['mode']!='playing':break
 check('title',state()['mode']=='title');page.locator('#modalGo').click();check('start',state()['chapter']==1 and state()['mode']=='playing')
 move(-1.42,5.7);page.evaluate('qa.step(.05)');check('coffin observation range',state()['near']=='coffin');page.locator('#interact').click();check('coffin memory recorded',state()['memories']==['coffin']);page.locator('#interact').click();check('memory idempotent',len(state()['memories'])==1)
 old=state()['living'];page.evaluate('for(let i=0;i<20;i++)qa.step(.05)');check('spirit movement',old!=state()['living']);page.evaluate('qa.draw()');page.screenshot(path=str(root/'08-coffin.png'))
 move(1.55,-8.2);move(.3,-8.2);check('gate locked without all essences',state()['chapter']==1 and state()['mode']=='playing' and not state()['gateReady'])
 for item in state()['items']:
  if not item['taken']:move(item['x'],item['z'])
 check('three essence',state()['collected']==3);page.evaluate('qa.draw()');page.screenshot(path=str(root/'02-graveyard.png'))
 page.evaluate('qa.jump(); for(let i=0;i<7;i++)qa.step(.05)'); check('jump airborne',state()['height']>.7);page.evaluate('for(let i=0;i<15;i++)qa.step(.05)')
 move(.35,-8.2);check('evolve modal',state()['mode']=='evolve' and state()['stage']==1);page.evaluate('qa.draw()');page.screenshot(path=str(root/'03-evolution.png'))
 page.locator('#modalGo').click();check('village start',state()['chapter']==2 and state()['stage']==1 and state()['total']==3 and state()['collected']==0)
 move(-1.42,5.5);page.evaluate('qa.step(.05)');check('well observation range',state()['near']=='well');page.locator('#interact').click();check('memory across chapters',len(state()['memories'])==2);move(1.42,.34);page.evaluate('qa.step(.05)');check('lamp range',state()['near']=='lamp');page.locator('#interact').click();check('all memories',len(state()['memories'])==3)
 page.evaluate('qa.draw()');page.screenshot(path=str(root/'04-village.png'))
 page.locator('#pause').click();before=state()['player'];run('w',20);check('pause freezes movement',state()['player']==before);page.locator('#modalGo').click();check('resume',state()['mode']=='playing')
 for item in state()['items']:move(item['x'],item['z'])
 check('village collect',state()['collected']==2 and state()['total']==5);move(.35,-8.2);check('ending',state()['mode']=='complete');page.evaluate('qa.draw()');page.screenshot(path=str(root/'05-ending.png'));final=state();page.locator('#modalGo').click();check('replay reset',state()['chapter']==1 and state()['stage']==0 and state()['total']==0 and not state()['memories'])
 check('no page errors',not errors)
 for w,h in [(667,375),(844,390)]:
  page.set_viewport_size({'width':w,'height':h}); page.evaluate('qa.draw()'); page.screenshot(path=str(root/f'06-mobile-{w}.png'));boxes=[page.locator(x).bounding_box() for x in ['.pad','.actions','.mission','.top > div:first-child']];check(f'{w} controls inside viewport',all(b['x']>=0 and b['y']>=0 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1 for b in boxes));check(f'{w} controls not overlapping',boxes[0]['x']+boxes[0]['width']<boxes[1]['x'] and boxes[3]['x']+boxes[3]['width']<boxes[2]['x'])
 browser.close()
(root/'test-results.json').write_text(json.dumps({'checks':results,'end':final,'errors':errors,'note':'Deterministic direct step input; backend recorded in end. HTTP/injection mode recorded by harness.'},ensure_ascii=False,indent=2));print(json.dumps({'checks':results,'end':final},ensure_ascii=False,indent=2))
