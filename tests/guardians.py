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
 move(.35,-8.2);check('first exit',state()['mode']=='evolve');pg.locator('#modalGo').click()
 move(-1.60,-4.78);advance(1);before=state();check('guarded entrance',before['near']=='home:enter' and not before['ward']['allowed'] and before['ward']['posters']==2)
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'guardian-prints.png'));pg.locator('#interact').click();advance(12)
 s=state();check('two real guardian figures',s['ward']['active'] and len(s['ward']['figures'])==2 and all(f['enabled'] and f['scale']>.9 for f in s['ward']['figures']))
 check('guard peak budget',s['meshes']<=700 and s['triangles']<=50000)
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'guardian-apparition.png'))
 advance(40);s=state();check('non-damaging push',s['player'][0]-before['player'][0]>.9 and s['total']==before['total'] and s['hits']==before['hits'] and not s['room']['inside'])
 check('guard vanishes and lore discovered',not s['ward']['active'] and all(not f['enabled'] for f in s['ward']['figures']) and 'door-gods' in s['lore'])
 check('original sound scheduled',s['ward']['sounds']==1)
 for _ in range(6):
  watch=next(v for v in state()['npc']['actors'] if v['id']=='watch');move(1.61,watch['position'][2]);advance(1)
  if state()['near']=='npc:watch':break
 check('watch reachable',state()['near']=='npc:watch');pg.locator('#interact').click()
 for _ in range(3):pg.locator('#npcNext').click()
 check('key obtained',state()['npc']['key'])
 move(-1.61,-6.45);advance(1);check('chest reachable',state()['near']=='npc:chest');pg.locator('#interact').click();pg.locator('#npcNext').click();pg.locator('#npcNext').click();advance(30)
 check('jade grants permission',state()['ward']['allowed'] and state()['npc']['opened'] and not state()['ward']['permit'])
 move(-1.60,-4.78);advance(1);pg.locator('#interact').click();advance(14);check('jade allows room',state()['room']['inside'] and state()['ward']['blocks']==1 and state()['npc']['opened'])
 pg.locator('#roomReturn').click();check('return retains jade',state()['ward']['allowed'] and state()['room']['sceneCount']==1)
 pg.locator('#menuOpen').click();pg.locator('#advancedToggle').click();pg.locator('#reset').click();pg.locator('#resetConfirm').click();pg.locator('#introSkip').click();check('replay clears permission',not state()['ward']['allowed'] and not state()['ward']['permit'] and state()['ward']['blocks']==0)
 check('no page errors',not errors);b.close()
(out/'guardian-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print(checks)
