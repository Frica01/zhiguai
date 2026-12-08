from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence'
checks=[]
def check(name,v):
 checks.append({'test':name,'pass':bool(v)});assert v,name
def sample(pg):
 pg.evaluate('qa.step(.05)');return pg.evaluate('qa.inspect()')
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 load_game(pg);pg.evaluate('qa.stop()');pg.locator('#modalGo').click();pg.locator('#introSkip').click()
 start=pg.evaluate('qa.inspect()');check('star budget exact',start['ecology']['stars']==480);check('initial scene budget',start['triangles']<=50000 and start['meshes']<=700)
 trace=[];shots=set()
 for i in range(1000):
  s=sample(pg);e=s['ecology']
  if i%4==0:trace.append({'t':e['clock'],'hen':e['hen'],'eggs':e['eggs'],'chicks':e['chicks'],'wisps':e['wisps'],'counts':e['counts'],'triangles':s['triangles'],'meshes':s['meshes']})
  kinds=[]
  if any(q['state']=='egg' and q['type']=='white' for q in e['eggs']):kinds.append('white')
  if any(q['state']=='egg' and q['type']=='black' for q in e['eggs']):kinds.append('black')
  if any(c['active'] for c in e['chicks']):kinds.append('chick')
  if any(q['state']=='crack' and q['type']=='black' for q in e['eggs']):kinds.append('crack')
  for kind in kinds:
   if kind not in shots:
    shots.add(kind);pg.evaluate('qa.draw()');pg.screenshot(path=str(out/('ecology-'+kind+'.png')))
 check('hen autonomous motion',len({tuple(q['hen']['position']) for q in trace})>30 and {'forage','rest','lay'}.issubset({q['hen']['state'] for q in trace}))
 check('both egg colors hatch and crack',e['counts']['white']>0 and e['counts']['black']>0 and e['counts']['hatched']>0 and e['counts']['cracked']>0)
 check('bounded object pools',e['peakEggs']<=2 and e['peakChicks']<=2 and all(q['meshes']==start['meshes'] and q['triangles']==start['triangles'] for q in trace))
 check('white chick follows',any(c['active'] and c['age']>1 and math.dist(c['position'],q['hen']['position'])<1.1 for q in trace for c in q['chicks']))
 check('black shell disappears',any(q['counts']['cracked']>0 and any(s['state']=='empty' and not s['visible'] for s in q['eggs']) for q in trace))
 check('wisps drift and fade',len({tuple(q['wisps'][0]['position']) for q in trace})>20 and max(q['wisps'][0]['visibility'] for q in trace)-min(q['wisps'][0]['visibility'] for q in trace)>.6)
 check('optional idle no progression',s['total']==0 and s['collected']==0 and s['memories']==[] and s['npc']['talks']=={})
 # Natural keyboard steps near the original chicken; existing actor states remain intact.
 flights=[]
 for i in range(250):
  pg.evaluate("""()=>{let s=qa.inspect(),a=s.actors[0],x=s.player[0],z=s.player[2];qa.keys('w',z>a.z+.15);qa.keys('s',z<a.z-.15);qa.keys('d',x<1.4);}""")
  s=sample(pg);q=s['ecology']['roosters'][0];flights.append(q)
  if q['y']>.4 and 'flight' not in shots:
   shots.add('flight');pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'ecology-flight.png'))
 check('rooster lift and flap',max(q['y'] for q in flights)>.4 and max(abs(q['wing']) for q in flights)>.7 and s['ecology']['counts']['flights']>0)
 pg.evaluate("qa.keys('w',false);qa.keys('s',false);qa.keys('d',false)")
 pg.locator('#menuOpen').click();pg.locator('#advancedToggle').click();pg.locator('#reset').click();pg.locator('#resetConfirm').click();pg.locator('#introSkip').click();q=pg.evaluate('qa.inspect()')
 check('replay clears ecology',q['ecology']['counts']=={'white':0,'black':0,'hatched':0,'cracked':0,'expired':0,'flights':0} and q['ecology']['seed']==start['ecology']['seed'])
 check('no errors',not errors);b.close()
(out/'ecology-results.json').write_text(json.dumps({'checks':checks,'trace':trace,'flights':flights,'shots':sorted(shots),'errors':errors},indent=2));print(checks)
