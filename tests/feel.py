from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence';out.mkdir(exist_ok=True);checks=[];metrics={}
def check(n,v):
 checks.append({'test':n,'pass':bool(v)});(out/'experience-final-results.json').write_text(json.dumps({'checks':checks,'metrics':metrics},ensure_ascii=False,indent=2));assert v,n
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()')
 state=lambda:pg.evaluate('qa.inspect()')
 def advance(n=1):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 def run(k,n):pg.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[k,n])
 def move(x,z):
  for _ in range(5):
   s=state();px,_,pz=s['player'];speed=2.8 if s['room']['inside'] or s['stage']==0 else 3.35 if s['stage']==1 else 3.9
   if abs(px-x)>.085:run('d' if x>px else 'a',round(abs(px-x)/speed/.05))
   px,_,pz=state()['player']
   if abs(pz-z)>.085:run('s' if z>pz else 'w',round(abs(pz-z)/speed/.05))
   if state()['mode']!='playing':break
 def npc(id,x):
  for _ in range(6):
   v=next(v for v in state()['npc']['actors'] if v['id']==id);move(x,v['position'][2]);advance()
   if state()['near']=='npc:'+id:break
  check(id+' reachable and highlighted',state()['near']=='npc:'+id and state()['feel']['target']=='npc:'+id and pg.locator('#interactionCue').is_visible())
  pg.evaluate('qa.draw()');pg.screenshot(path=str(out/('feel-near-'+id+'.png')))
  pg.locator('#interact').tap();advance();check(id+' dialogue cue hidden',not pg.locator('#interactionCue').is_visible())
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();advance();pg.wait_for_function("qa.inspect().sound.context==='running'")
 for item in state()['items']:move(item['x'],item['z'])
 npc('earth',1.61);pre=state();advance(7);post=state()
 check('dialogue real head and hand reaction',abs(pre['feel']['dialogue']['head']-post['feel']['dialogue']['head'])>.06 and abs(pre['feel']['dialogue']['arm']-post['feel']['dialogue']['arm'])>.06)
 check('dialogue does not advance gameplay',all(pre[k]==post[k] for k in ['elapsed','player','items','total','ecology','ward','room','memories','meshes','triangles']))
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'feel-earth-response.png'));pg.locator('#npcNext').tap();advance(4);check('next dialogue line responds',state()['feel']['dialogue']['index']==1)
 pg.locator('#npcClose').tap();check('temporary pose restored',state()['feel']['dialogue'] is None)
 pg.locator('#menuOpen').tap();advance();check('menu suppresses interaction cue',not pg.locator('#interactionCue').is_visible());pg.locator('#voiceMode').tap();check('independent subtitle mode',not state()['ux']['voice'] and not state()['ux']['muted'] and state()['ux']['volume']==100);pg.locator('#menuClose').tap();advance()
 move(.35,-8.2);check('first exit unchanged',state()['mode']=='evolve');pg.locator('#modalGo').tap();advance();pg.wait_for_timeout(300);check('silent narration keeps subtitle',state()['speech']['subtitle']!='' and not state()['speech']['active'])
 pg.wait_for_timeout(1200);advance();q=pg.evaluate('qa.soundProbe()');metrics['subtitle_mode_background']=q;check('music remains audible with voice off',q['rms']>.003)
 npc('granny',-1.61);pg.wait_for_timeout(400);check('NPC subtitle mode actual dialogue',pg.locator('#npcWords').is_visible() and not state()['speech']['active']);pg.locator('#npcClose').tap()
 for item in state()['items']:move(item['x'],item['z'])
 move(.35,-8.2);check('second exit unchanged',state()['mode']=='evolve');pg.locator('#modalGo').tap();advance()
 move(.65,3.5);advance(5);s=state();check('forest waiting feedback',s['feel']['target']=='spirit-wait' and 0<=s['feel']['progress']<1)
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'feel-spirit-wait.png'));advance(120);check('forest actual trust ready',state()['feel']['target']=='mountain-spirit-0' and state()['feel']['progress']==1)
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'feel-spirit-ready.png'));pg.locator('#interact').tap();check('forest story progresses once',state()['forest']['index']==1)
 pg.reload();pg.wait_for_function('window.qa');check('voice preference persists',not state()['ux']['voice'] and not state()['ux']['muted'])
 check('no page errors',not errors);b.close()
print(checks,metrics)
