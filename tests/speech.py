from harness import load_game,launch_browser
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out=Path(__file__).resolve().parent.parent/'evidence';out.mkdir(exist_ok=True);checks=[];metrics={};lines=json.loads((out.parent/'living'/'voice-lines.json').read_text());selected=json.loads((out.parent/'living'/'selected-voices.json').read_text())['roles']
def check(name,v):
 checks.append({'test':name,'pass':bool(v)});(out/'speech-results.json').write_text(json.dumps({'checks':checks,'metrics':metrics},ensure_ascii=False,indent=2));assert v,name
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
 def hear(id):
  pg.wait_for_function("(id)=>qa.inspect().speech.id===id&&qa.inspect().speech.active",arg=id,timeout=5000)
  q=pg.evaluate('qa.speechProbe(650)');metrics[id]=q;check(id+' actual PCM',q['rms']>.003 and q['peak']<.8)
  if id in selected:check(id+' exact accepted runtime source',state()['speech']['sourceSha']==selected[id]['listen'] and state()['speech']['activeNodes']==1)
 def npc(id,x):
  for _ in range(6):
   v=next(v for v in state()['npc']['actors'] if v['id']==id);move(x,v['position'][2]);advance()
   if state()['near']=='npc:'+id:break
  check(id+' reachable',state()['near']=='npc:'+id);pg.locator('#interact').tap();hear(id)
  check(id+' subtitle matches',pg.locator('#npcWords').inner_text().replace('、','，')==lines[id].replace('、','，') and state()['speech']['kind']=='npc')
  s=state();v=next(v for v in s['npc']['actors'] if v['id']==id);x=v['position'][0]-s['player'][0];z=v['position'][2]-s['player'][2];alpha=s['camera']['alpha']
  pan=max(-.85,min(.85,(x*math.sin(alpha)-z*math.cos(alpha))/4));gain=.48*max(.65,max(0,1-math.hypot(x,z)/9)**1.6)
  metrics[id]['pan']=s['speech']['pan'];metrics[id]['gain']=s['speech']['gain']
  check(id+' actual WebAudio spatial parameters',abs(s['speech']['pan']-pan)<.001 and abs(s['speech']['gain']-gain)<.001)
  pg.evaluate('qa.draw()');pg.screenshot(path=str(out/('speech-'+id+'.png')))
 check('speech suite uses original full chapter prompt contract',state()['ux']['chapterPrompts'] is True)
 check('no voice before gesture',not state()['speech']['active'])
 pg.locator('#modalGo').tap();pg.wait_for_function("qa.inspect().sound.context==='running'");advance();hear('narration1')
 check('intro subtitle',state()['speech']['subtitle']=='荒山无主，孤坟无名。月冷风寒，棺中却有一声轻响。')
 check('VOICE-006 exact selected runtime source',state()['speech']['sourceSha']=='966e9fe78454019c15b4127c77a9490174bf704e0a45b735c8f894cfe4df74bc' and state()['speech']['activeNodes']==1)
 pg.locator('#introSkip').tap();check('skip cancels narration',not state()['speech']['active'] and not state()['speech']['pending'])
 for item in state()['items']:move(item['x'],item['z'])
 npc('earth',1.61);pg.locator('#npcNext').tap();check('next line cancels old voice',not state()['speech']['active'] and not state()['speech']['pending']);pg.locator('#npcClose').tap()
 move(.35,-8.2);metrics['firstExitState']={k:state()[k] for k in ['chapter','mode','player','ux']};check('first exit',state()['mode']=='evolve');pg.locator('#modalGo').tap();advance();hear('narration2')
 move(-1.60,-4.78);advance();check('guarded entrance',state()['near']=='home:enter' and not state()['ward']['allowed'])
 pg.locator('#interact').tap();advance(12);hear('guardian');check('guardian subtitle',state()['speech']['subtitle']=='吾等镇守此门，邪祟退散！')
 check('guardian single visible dialogue',pg.locator('#speechCaption').is_visible() and pg.locator('#wardCaption strong').is_visible() and not pg.locator('#wardCaption span').is_visible() and not pg.locator('#toast').is_visible())
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'speech-guardian.png'))
 mix=pg.evaluate('qa.soundCapture(500)');a=[x for w in mix['windows'] for x in w['master']];metrics['guardianMix']={'peak':max(map(abs,a)),'rms':math.sqrt(sum(x*x for x in a)/len(a)),'gate':mix['windows'][-1]['gate']}
 check('guardian actual mixed PCM unclipped and background ducked',metrics['guardianMix']['peak']<.95 and metrics['guardianMix']['rms']>.003 and metrics['guardianMix']['gate']<.4)
 (out/'guardian-voice-mix.json').write_text(json.dumps(mix))
 advance(40);check('voice subtitle survives visual handoff',not state()['ward']['active'] and pg.locator('#speechCaption').is_visible())
 pg.wait_for_function("!qa.inspect().speech.active && !qa.inspect().speech.pending",timeout=6000);check('natural voice end clears subtitle',not pg.locator('#speechCaption').is_visible())
 npc('granny',-1.61);pg.locator('#npcClose').tap();check('close cancels dialogue',not state()['speech']['active'])
 npc('watch',1.61);pg.locator('#npcClose').tap();check('only one speech node',not state()['speech']['active'] and state()['speech']['cached']<=3)
 for item in state()['items']:move(item['x'],item['z'])
 move(.35,-8.2);check('second exit',state()['mode']=='evolve');pg.locator('#modalGo').tap();advance();hear('narration3')
 for i,(x,z) in enumerate([(0.65,3.5),(-0.65,-0.8),(0.55,-5.7)]):
  move(x,z);advance(120);check('forest encounter '+str(i),state()['near']=='mountain-spirit-'+str(i));pg.locator('#interact').tap()
 move(.35,-8.2);check('third exit',state()['mode']=='evolve');pg.locator('#modalGo').tap();advance();hear('narration4')
 # Natural temple path: no injection or teleport. Pass all three seals during safe windows.
 for i in range(3):
  z=state()['temple']['walls'][i]['z'];move(.30,z+.32)
  for _ in range(180):
   if state()['temple']['walls'][i]['phase']=='safe':break
   pg.evaluate('qa.step(.025)')
  check('temple safe phase '+str(i),state()['temple']['walls'][i]['phase']=='safe')
  pg.evaluate("qa.keys('w',true);for(let i=0;i<8;i++)qa.step(.025);qa.keys('w',false)")
  check('temple seal passed '+str(i),state()['temple']['passed']==i+1)
 move(.35,-5.55);advance()
 check('priest greeting at real proximity',state()['near']=='priest' and state()['speech']['subtitle']==lines['priest'])
 hear('priest')
 advance(1)
 mix=pg.evaluate('qa.soundCapture(450)');a=[x for w in mix['windows'] for x in w['master']]
 metrics['priestMix']={'peak':max(map(abs,a)),'rms':math.sqrt(sum(x*x for x in a)/len(a)),'gate':mix['windows'][-1]['gate']}
 check('priest actual mixed PCM unclipped and ducked',metrics['priestMix']['peak']<.95 and metrics['priestMix']['rms']>.003 and metrics['priestMix']['gate']<.4)
 (out/'priest-voice-mix.json').write_text(json.dumps(mix))
 pg.evaluate('qa.draw()');pg.screenshot(path=str(out/'speech-priest.png'))
 advance(10);check('priest single start',state()['speech']['starts'].get('priest')==1 and state()['speech']['activeNodes']<=1)
 pg.locator('#interact').tap();check('priest original evolution and gate',state()['stage']==3 and state()['temple']['encounter'] and state()['gateReady'])
 pg.locator('#menuOpen').tap();check('menu cancels voice',not state()['speech']['active']);pg.locator('#soundMode').tap();pg.locator('#advancedToggle').tap();pg.locator('#reset').tap();pg.locator('#resetConfirm').tap();advance();pg.wait_for_timeout(300)
 check('mute and restart prevent stale speech',not state()['speech']['active'] and not state()['speech']['starts']);pg.locator('#introSkip').tap()
 pg.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))");check('pagehide clears speech cache',state()['speech']['cached']==0 and not state()['speech']['active'])
 check('no speech runtime errors',not errors and state()['speech']['errors']==0);b.close()
print(checks,metrics)
