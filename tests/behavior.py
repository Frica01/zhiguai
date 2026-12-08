from harness import load_game, browser_args, launch_browser
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent.parent/'evidence'
with sync_playwright() as w:
 b=launch_browser(w);pg=b.new_page(viewport={'width':844,'height':390});load_game(pg);pg.wait_for_function('window.qa');pg.evaluate('qa.stop()');pg.locator('#modalGo').click();pg.locator('#introSkip').click()
 trace=pg.evaluate('''()=>{let rows=[];for(let i=0;i<250;i++){let s=qa.inspect(),a=s.actors[0],x=s.player[0],z=s.player[2];qa.keys('w',z>a.z+.15);qa.keys('s',z<a.z-.15);qa.keys('d',x<1.4);qa.step(.05);let q=qa.inspect();rows.push({time:i*.05,actors:q.actors,fright:q.fright,player:q.player});}return rows}''');states=sorted({r['actors'][0]['state'] for r in trace});result={'states':states,'leg_motion':len({tuple(r['actors'][0]['legs']) for r in trace})>1,'fright_triggered':any(r['fright']>0 for r in trace),'trace':trace};(p/'behavior-results.json').write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k!='trace'});assert set(states)=={'wander','alert','retreat'} and result['leg_motion'];b.close()
