from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence';out.mkdir(exist_ok=True);checks=[];captures={};observations=[]
def check(n,v):
 checks.append({'test':n,'pass':bool(v)})
 (out/'sound-final-results.json').write_text(json.dumps({'checks':checks,'observations':observations},ensure_ascii=False,indent=2))
 assert v,n
def rms(a):return math.sqrt(sum(x*x for x in a)/len(a))
with sync_playwright() as p:
 b=launch_browser(p);pg=b.new_page(viewport={'width':844,'height':390},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));load_game(pg);pg.evaluate('qa.stop()')
 state=lambda:pg.evaluate('qa.inspect()')
 def advance(n=1):pg.evaluate('(n)=>{for(let i=0;i<n;i++)qa.step(.05)}',n)
 def run(k,n):pg.evaluate('([k,n])=>{qa.keys(k,true);for(let i=0;i<n;i++)qa.step(.05);qa.keys(k,false)}',[k,n])
 def move(x,z):
  for _ in range(5):
   s=state();px,_,pz=s['player'];speed=2.8 if s['room']['inside'] or s['stage']==0 else 3.35 if s['stage']==1 else 3.9 if s['stage']==2 else 4.25
   if abs(px-x)>.085:run('d' if x>px else 'a',round(abs(px-x)/speed/.05))
   px,_,pz=state()['player']
   if abs(pz-z)>.085:run('s' if z>pz else 'w',round(abs(pz-z)/speed/.05))
   if state()['mode']!='playing':break
 def capture(name,ms=600):
  q=pg.evaluate('(ms)=>qa.soundCapture(ms)',ms);captures[name]=q
  m=[x for w in q['windows'] for x in w['master']];s=[x for w in q['windows'] for x in w['background']]
  obs={'name':name,'rate':q['rate'],'rms':rms(m),'backgroundRms':rms(s),'peak':max(map(abs,m)),'gate':q['windows'][-1]['gate'],'sound':state()['sound']}
  observations.append(obs);(out/'sound-final-capture.json').write_text(json.dumps(captures));return obs
 def scene(k,fade=True):
  advance();s=state()['sound'];check('actual scene '+str(k),s['scene']==k and s['voices'] in (2,4))
  if fade:check('bounded transition '+str(k),s['voices']==4 and s['fade'])
  pg.wait_for_timeout(1100);advance();s=state()['sound'];check('settled scene '+str(k),s['scene']==k and s['voices']==2 and s['cached']<=2 and not s['fade'])
  o=capture('scene-'+str(k)+'-'+str(s['starts']));check('audible output '+str(k),o['rms']>.002 and o['peak']<.95)
 pg.locator('#modalGo').tap();pg.locator('#introSkip').tap();pg.wait_for_function("qa.inspect().sound.context==='running'");scene(1,False)
 # Simulated document visibility events exercise the production handler and real AudioContext.
 pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));}")
 pg.wait_for_function("qa.inspect().sound.context==='suspended'");old=state()['sound'];check('background suspends actual context',old['voices']==2)
 pg.evaluate("()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'));}")
 pg.wait_for_function("qa.inspect().sound.context==='running'");advance();check('foreground resumes same loops',state()['sound']['starts']==old['starts'] and state()['sound']['voices']==2)
 check('foreground retains original pause',state()['mode']=='paused');pg.locator('#modalGo').tap();advance();check('explicit resume restores play',state()['mode']=='playing' and state()['sound']['starts']==old['starts'])
 for item in state()['items']:move(item['x'],item['z'])
 move(.35,-8.2);print('first exit state',json.dumps({k:state()[k] for k in ['mode','player','collected','needed','gateReady']}));check('first exit',state()['mode']=='evolve');pg.locator('#modalGo').tap();scene(2)
 move(-1.60,-4.78);advance();check('guarded entrance',state()['near']=='home:enter' and not state()['ward']['allowed'])
 before=capture('village-before-ward');pg.locator('#interact').tap();advance(12)
 check('actual ward sound scheduled',state()['ward']['active'] and state()['ward']['sounds']==1)
 pg.wait_for_function("qa.inspect().speech.id==='guardian' && qa.inspect().speech.active",timeout=5000)
 check('actual guardian voice starts once',state()['speech']['starts'].get('guardian')==1)
 ward=capture('ward-mix',800)
 check('ward mix audible and unclipped',ward['rms']>.005 and ward['peak']<.95)
 check('ward background ducking',ward['gate']<.40)
 advance(40);advance();pg.wait_for_timeout(650)
 # The approved 2.96-second voice may outlast the visual apparition. Real audio time is
 # independent of deterministic game steps. Keep the same gate and PCM requirements.
 check('ward visual handoff complete',not state()['ward']['active'])
 if state()['speech']['active']:
  check('voice continues ducking after visual handoff',state()['speech']['id']=='guardian' and state()['sound']['gate']<.40)
 pg.wait_for_function("!qa.inspect().speech.active && !qa.inspect().speech.pending",timeout=6000)
 check('guardian natural end without replay',state()['speech']['starts'].get('guardian')==1)
 advance()
 pg.wait_for_function("qa.inspect().sound.gate>.95",timeout=2000)
 restored=capture('ward-restored')
 check('ward recovery',not state()['ward']['active'] and restored['gate']>.95 and restored['rms']>.002)
 # Real jade route, then enter and leave home twice.
 for _ in range(6):
  watch=next(v for v in state()['npc']['actors'] if v['id']=='watch');move(1.61,watch['position'][2]);advance()
  if state()['near']=='npc:watch':break
 check('watch reachable',state()['near']=='npc:watch');pg.locator('#interact').tap()
 for _ in range(3):pg.locator('#npcNext').tap()
 move(-1.61,-6.45);advance();check('chest reachable',state()['near']=='npc:chest');pg.locator('#interact').tap();pg.locator('#npcNext').tap();pg.locator('#npcNext').tap();advance(30)
 for _ in range(2):
  move(-1.60,-4.78);advance();pg.locator('#interact').tap();advance(14);check('actual room entered',state()['room']['inside']);scene(5)
  pg.locator('#roomReturn').tap();check('actual room left',not state()['room']['inside'] and state()['room']['sceneCount']==1);scene(2)
 for item in state()['items']:move(item['x'],item['z'])
 move(.35,-8.2);check('second exit',state()['mode']=='evolve');pg.locator('#modalGo').tap();scene(3)
 for i,(x,z) in enumerate([(0.65,3.5),(-0.65,-0.8),(0.55,-5.7)]):
  move(x,z);advance(120);check('forest real encounter '+str(i),state()['near']=='mountain-spirit-'+str(i));pg.locator('#interact').tap()
 move(.35,-8.2);check('forest exit',state()['mode']=='evolve');pg.locator('#modalGo').tap();scene(4)
 pg.locator('#menuOpen').tap();advance();pg.wait_for_timeout(650);quiet=capture('menu-quiet');check('menu output fades',quiet['rms']<.0005)
 pg.locator('#advancedToggle').tap();pg.locator('#reset').tap();pg.locator('#resetConfirm').tap();pg.locator('#introSkip').tap();scene(1,False)
 check('cache and voices bounded',state()['sound']['cached']<=2 and state()['sound']['voices']==2)
 # Simulate lifecycle event in headless browser; context closure is real, not a claimed physical handset test.
 pg.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))");pg.wait_for_function("qa.inspect().sound.voices===0 && qa.inspect().sound.cached===0 && qa.inspect().sound.context===null")
 check('pagehide releases loops and context',not state()['sound']['unlocked'])
 pg.locator('#menuOpen').tap();pg.locator('#menuClose').tap();pg.wait_for_function("qa.inspect().sound.context==='running'");scene(1,False)
 check('no errors',not errors);b.close()
print(json.dumps({'checks':checks,'observations':observations},ensure_ascii=False))
