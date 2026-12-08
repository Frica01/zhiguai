from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence'
checks=[]
def check(name,v):
 checks.append({'test':name,'pass':bool(v)});assert v,name
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True,device_scale_factor=2)
 errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 load_game(pg);pg.evaluate('qa.stop()');pg.locator('#modalGo').tap()
 state=lambda:pg.evaluate('qa.inspect()')
 check('intro starts',state()['mode']=='intro' and not state()['intro']['complete'])
 start=state();pg.keyboard.down('w');pg.evaluate('qa.step(.05)');pg.keyboard.up('w')
 check('intro input isolated',state()['elapsed']==0 and state()['total']==0 and state()['stage']==0)
 frames=[];saved=set()
 for i in range(130):
  pg.evaluate('qa.step(.05)');s=state();q=s['intro'];frames.append({'time':q['time'],'phase':q['phase'],'lid':q['lid'],'player':s['player'],'bodyPitch':q['bodyPitch'],'scale':q['scale'],'camera':s['camera']})
  if q['phase'] not in saved and not q['complete']:
   saved.add(q['phase']);pg.evaluate('qa.draw()');pg.screenshot(path=str(out/('intro-'+q['phase']+'.png')))
 check('all seven phases',saved=={'rattle','opening','peek','climb','cross','drop','handoff'})
 check('lid opens',frames[-1]['lid']>1.4 and frames[0]['lid']<.1)
 check('real pose progression',max(x['player'][1] for x in frames)>1.1 and min(x['bodyPitch'] for x in frames)<-1.4)
 check('normal handoff',state()['mode']=='playing' and state()['intro']['complete'] and not state()['intro']['skipped'] and state()['player']==[.2,0,5.6])
 check('camera handoff',abs(state()['camera']['alpha']-math.pi/2)<1e-7 and state()['camera']['radius']==12.5)
 check('no progression during intro',state()['elapsed']<.2 and state()['total']==0 and state()['lore']==[])
 check('controls restored',pg.locator('.pad').is_visible() and not pg.locator('#introSkip').is_visible())
 pg.evaluate("qa.keys('a',true);for(let i=0;i<12;i++)qa.step(.05);qa.keys('a',false);qa.step(.05)")
 check('coffin reachable',state()['near']=='coffin');pg.locator('#interact').click()
 check('optional lore unlocked',state()['lore']==['coffin-custom'] and state()['memories']==['coffin'] and state()['mode']=='playing')
 pg.locator('#menuOpen').click();pg.locator('#lorePeek').click();check('lore panel available',pg.locator('#loreCard').is_visible() and '原创' in pg.locator('#loreBody').inner_text());pg.locator('#loreClose').click();check('lore panel closes',not pg.locator('#loreCard').is_visible())
 pg.locator('#menuOpen').click();pg.locator('#advancedToggle').click();pg.locator('#reset').click();pg.locator('#resetConfirm').click();check('replay reopens intro',state()['mode']=='intro' and state()['lore']==[])
 pg.locator('#introSkip').click();check('skip same handoff',state()['mode']=='playing' and state()['intro']['skipped'] and state()['player']==[.2,0,5.6])
 check('no page errors',not errors);b.close()
(out/'intro-results.json').write_text(json.dumps({'checks':checks,'trace':frames,'errors':errors},indent=2));print(checks)
