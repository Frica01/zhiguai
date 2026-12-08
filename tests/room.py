from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path(__file__).resolve().parent.parent/'evidence';checks=[]
def check(name,v):checks.append({'test':name,'pass':bool(v)});assert v,name
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()');pg.locator('#modalGo').click();pg.locator('#introSkip').click()
 state=lambda:pg.evaluate('qa.inspect()')
 def advance(n):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 def run(k,n):pg.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[k,n])
 def move(x,z):
  for _ in range(5):
   s=state();px,_,pz=s['player'];speed=2.8 if s['room']['inside'] or s['stage']==0 else 3.35
   if abs(px-x)>.085:run('d' if x>px else 'a',round(abs(px-x)/speed/.05))
   px,_,pz=state()['player']
   if abs(pz-z)>.085:run('s' if z>pz else 'w',round(abs(pz-z)/speed/.05))
   if state()['mode']!='playing':break
 for item in state()['items']:move(item['x'],item['z'])
 for _ in range(5):
  earth=state()['npc']['actors'][0];move(1.61,earth['position'][2]);advance(1)
  if state()['near']=='npc:earth':break
 check('land guardian reachable',state()['near']=='npc:earth');pg.locator('#interact').click()
 for _ in range(3):pg.locator('#npcNext').click()
 check('land permit granted',state()['ward']['permit'] and 'earth-guardian' in state()['lore'])
 move(.35,-8.2);check('first exit',state()['mode']=='evolve');pg.locator('#modalGo').click();check('village entered',state()['chapter']==2)
 move(-1.60,-4.78);advance(1);check('entrance within reach',state()['near']=='home:enter')
 before=state();pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'home-exterior.png'));check('outdoor budget',before['meshes']<=700 and before['triangles']<=50000)
 pg.locator('#interact').click();advance(6);check('real exterior door animates',state()['room']['door']['angle']<before['room']['door']['angle']-.3);pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'home-door-opening.png'))
 advance(8);s=state();check('independent room active',s['room']['inside'] and s['room']['sceneCount']==2 and s['chapter']==2);check('indoor budget',s['meshes']<=700 and s['triangles']<=50000 and s['room']['retainedExterior']['meshes']==before['meshes'])
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'home-interior.png'))
 move(0,-1.9);move(-1.05,-1.9);advance(1);check('lamp reachable',state()['near']=='room:lamp');pg.locator('#interact').click();check('lamp lore optional','room-lamp' in state()['lore'] and state()['memories']==before['memories'])
 pg.locator('#menuOpen').click();pg.locator('#lorePeek').click();check('lamp source',pg.locator('#loreTitle').inner_text()=='一盏油灯' and pg.locator('#loreSource a').count()==1);pg.locator('#loreClose').click()
 move(0,-2.8);advance(1);check('window reachable',state()['near']=='room:window');pg.locator('#interact').click();advance(30);check('window opens',state()['room']['windowAngle']>1.05);pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'home-window-open.png'))
 move(0,1.52);move(1.4,1.52);advance(1);check('cat reachable',state()['near']=='room:cat');pg.locator('#interact').click();check('cat encounter',state()['room']['catSeen']);pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'home-cat.png'))
 check('outside progression paused',state()['elapsed']==before['elapsed'] and state()['ecology']['clock']==before['ecology']['clock'] and state()['npc']['actors']==before['npc']['actors'] and state()['total']==before['total'])
 # Preserve all actual indoor/outdoor state when cancelling restart.
 pre=state();pg.locator('#menuOpen').click();pg.locator('#advancedToggle').click();pg.locator('#reset').click();advance(20);pg.locator('#resetCancel').click();post=state()
 check('indoor cancel preserves both scenes',all(pre[k]==post[k] for k in ['player','camera','room','ecology','npc','ward','lore','elapsed','total','stage','chapter','memories']))
 pg.locator('#roomReturn').click();s=state();check('exact exterior restored',not s['room']['inside'] and s['room']['sceneCount']==1 and s['player']==before['player'] and s['meshes']==before['meshes'] and s['ecology']['clock']==before['ecology']['clock'])
 advance(1);pg.locator('#interact').click();advance(14);check('reentry retains discoveries',state()['room']['inside'] and state()['room']['visits']==2 and state()['room']['catSeen'] and state()['room']['windowOpen'])
 pg.locator('#roomReturn').click();check('second disposal',state()['room']['sceneCount']==1);check('no page errors',not errors);b.close()
(out/'room-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print(checks)
