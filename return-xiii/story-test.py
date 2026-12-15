"""Test the actual browser/controller, not a synthetic story implementation.
Test-only positioning exercises real collision-allowed spots; no GPU benchmarks."""
from pathlib import Path
import json,hashlib,math
from playwright.sync_api import sync_playwright
root=Path('_site/preview/return-xiii/index.html').resolve()
out=Path('preview-evidence'); checks={}; errors=[]; external=[]; histories={}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':844,'height':390},device_scale_factor=1)
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
 p.goto(root.as_uri()+'?genesisTest',wait_until='domcontentloaded',timeout=60000)
 p.wait_for_function('window.startupMs>0 && !!window.hallEvidence.xiiiVisit',timeout=120000)
 assert p.evaluate('THREE.REVISION')=='180'
 sites=p.evaluate('hallEvidence.xiiiSites()')
 def state():return p.evaluate('hallEvidence.report().rebirth')
 def visit(x,z):return p.evaluate('a=>hallEvidence.xiiiVisit(a[0],a[1])',[x,z])
 def road(z,offset=0):return visit(p.evaluate('z=>hallEvidence.roadCenter(z)',z)+offset,z)
 def near(kind,dist):
  pos=sites[kind]
  if kind=='altar':cx,cz=pos
  else:cx,cz=pos[0],pos[2]
  return p.evaluate("""a=>{for(let r=.15;r<a.d;r+=.1)for(let i=0;i<64;i++){let t=i*Math.PI/32,x=a.x+r*Math.cos(t),z=a.z+r*Math.sin(t);if(!hallEvidence.xiiiAllowed(x,z))continue;const v=hallEvidence.xiiiVisit(x,z);if(v.target?.kind===a.k)return [x,z];}throw Error('no reachable interaction '+a.k)}""",dict(x=cx,z=cz,d=dist,k=kind))
 def coffin(open_,bound):
  return p.evaluate("""a=>{for(const o of a.objects.filter(o=>!!o.open===a.open&&!!o.bound===a.bound))for(let r=.25;r<1.85;r+=.08)for(let i=0;i<64;i++){let t=i*Math.PI/32,x=o.x+r*Math.cos(t),z=o.z+r*Math.sin(t);if(!hallEvidence.xiiiAllowed(x,z))continue;let v=hallEvidence.xiiiVisit(x,z);if(v.target?.kind==='coffin'&&!!v.target.open===a.open&&!!v.target.bound===a.bound)return [x,z];}throw Error('no reachable coffin '+JSON.stringify(a))}""",dict(objects=sites['coffins'],open=open_,bound=bound))
 def click():
  assert p.locator('#interact').is_enabled()
  p.locator('#interact').click();return state()
 def tick(seconds):p.evaluate('s=>{for(let i=0;i<Math.ceil(s/.1);i++)hallEvidence.storyTick(.1)}',seconds);return state()
 def reset():p.locator('#restart').click();return state()
 def ids(v):return [a['id'] for a in v['story']]
 reset();road(-52)
 near('lamp',2.65);v=click();assert 'lamp' in v['storyXIII']['findings'];assert v['storyXIII']['active']=='inspect-lamp'
 near('shrine',2.65);v=click();assert set(v['storyXIII']['findings'])=={'lamp','shrine'};assert v['storyXIII']['active']=='inspect-shrine'
 # Repeated manual observation must never duplicate journal entries.
 n=len(v['story']);v=click();assert len(v['story'])==n
 checks['road_interactions_and_dedup']=True
 road(-25);road(-16);visit(0,-7.1);visit(0,-4.8);v=visit(0,-2.9);v=visit(0,-2.6)
 assert v['road']['entered']
 assert 'road-entered' in ids(v) and 'home' in ids(v)
 assert len(v['storyXIII']['queued'])>=3
 assert len(ids(v))==len(set(ids(v)))
 checks['rapid_events_queue']=True
 # Verify journal renders real discovered text, pauses movement and story clock, and closes.
 p.locator('#journalToggle').click();assert p.locator('#journal').is_visible()
 v=state();clock=v['storyXIII']['clock'];pos=v['position'];assert p.locator('#journalEntries p').count()==len(v['story'])
 p.keyboard.down('w');tick(2);p.keyboard.up('w');v2=state()
 assert v2['position']==pos and v2['storyXIII']['clock']==clock
 p.locator('#journalClose').click();assert not p.locator('#journal').is_visible()
 checks['journal_and_pause']=True
 v=tick(80);assert not v['storyXIII']['queued'] and v['storyXIII']['active'] is None
 assert set(ids(v))==set(v['storyXIII']['displayed'])
 checks['all_queued_lines_displayed']=True
 # Both original clue orders, repeated observations, exactly one completion.
 for order in [('altar','seal'),('seal','altar')]:
  reset()
  # Optional roadside inspection is never required.
  visit(0,-7.1)
  for kind in order:
   if kind=='altar':near('altar',1.75)
   else:coffin(False,True)
   click()
  v=state();assert v['journey']['order']==list(order),v['journey']
  near('altar',1.75);v=click();assert v['journey']['record']
  n=len(v['story']);click();assert len(state()['story'])==n
  coffin(True,False);v=click();assert 'coffin-open' in ids(v)
  v=visit(0,-5.1);assert v['journey']['finished'] and v['journey']['completionCount']==1
  tick(1);visit(0,-5.2);assert state()['journey']['completionCount']==1
  histories['-'.join(order)]=state()['journey']
  checks['clue_order_'+'-'.join(order)]=True
 v=reset();assert not v['journey']['finished'] and v['journey']['order']==[] and not v['storyXIII']['findings'] and not v['storyXIII']['queued'] and not v['story']
 checks['restart_clean']=True
 # Check actual forward movement with normal keyboard and existing collision/gait.
 a=state()['position'];p.keyboard.down('w');v=tick(.8);p.keyboard.up('w')
 assert math.dist(a,v['position'])>.1 and v['collisionFree']
 checks['original_movement']=True
 checks['offline_no_page_errors']=not errors and not external
 b.close()
report={'pass':all(checks.values()) and len(checks)==9,'checks':checks,'histories':histories,'candidate_sha256':hashlib.sha256(root.read_bytes()).hexdigest(),'method':'actual Chromium UI interaction and collision-valid test positions; software WebGL startup only, no GPU benchmark; no physical handset test','errors':errors,'external':external}
(out/'XIII-story.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False),flush=True)
assert report['pass']
